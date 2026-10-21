import time
import httpx
from fastapi.testclient import TestClient
from app.main import app
from app.services.monitoring_service import monitoring_service
from app.services.flow_manager import flow_manager
from unittest.mock import patch
from app.services.flow_manager import flow_manager

def test_e2e_flow_persistence(mock_mongodb):
    # Mock insert behavior to verify call
    mock_mongodb.insert_one.return_value.inserted_id = "mocked_flow_id"
    
    # We will simulate a full request cycle using TestClient
    with TestClient(app) as client:
        # 1. Start monitoring
        start_resp = client.post("/api/network/start", json={"interface": "Loopback Pseudo-Interface 1"})
        assert start_resp.status_code == 200

        # 2. Simulate sending packets
        # We can trigger the packet callback directly with a synthetic packet to guarantee it gets processed
        from scapy.all import IP, TCP
        pkt = IP(src="192.168.1.50", dst="142.250.195.14")/TCP(sport=50000, dport=80, flags="FA") # FIN-ACK
        pkt.time = time.time()
        
        monitoring_service.packet_callback(pkt)

        # Stopping monitoring forces finalization of any pending active flows
        stop_resp = client.post("/api/network/stop")
        assert stop_resp.status_code == 200

        # Verify flow_repository.insert was called
        assert mock_mongodb.insert_one.called
        
        # Search the list of inserted documents for the one matching dport=80
        inserted_docs = [call[0][0] for call in mock_mongodb.insert_one.call_args_list]
        synthetic_doc = None
        for doc in inserted_docs:
            if doc.get("destination_port") == 80:
                synthetic_doc = doc
                break
        
        assert synthetic_doc is not None, f"Expected synthetic flow with dport 80 not found in: {inserted_docs}"
        assert "flow_duration" in synthetic_doc
        assert "total_forward_packets" in synthetic_doc
        assert "total_backward_packets" in synthetic_doc
        assert "syn_flag_count" in synthetic_doc
        assert synthetic_doc["protocol"] == "TCP"


def test_e2e_flow_persists_unavailable_when_ids_fails(mock_mongodb):
    mock_mongodb.insert_one.return_value.inserted_id = "mocked_flow_id"

    with patch(
        "app.services.flow_manager.ids_inference.predict",
        side_effect=RuntimeError("Simulated IDS failure"),
    ):
        from scapy.all import IP, TCP

        pkt = (
            IP(src="192.168.1.60", dst="142.250.195.14")
            / TCP(sport=50123, dport=443, flags="FA")
        )
        pkt.time = time.time()

        key = flow_manager.get_canonical_key(
            "192.168.1.60", "142.250.195.14", 50123, 443, "TCP"
        )

        flow_manager.add_packet(pkt, "test-interface")

        # FIN marks the flow as closing, but doesn't finalize it immediately.
        assert key in flow_manager.active_flows
        assert flow_manager.active_flows[key].close_seen_at is not None

        # Explicitly finalize to test persistence and IDS failure handling.
        flow_manager.finalize_flow(key)

        assert key not in flow_manager.active_flows
        mock_mongodb.insert_one.assert_called_once()

        persisted = mock_mongodb.insert_one.call_args.args[0]
        assert persisted["ids_prediction"] == "UNAVAILABLE"
        assert persisted["ids_attack_probability"] is None
