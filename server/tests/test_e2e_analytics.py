import time
import httpx
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.monitoring_service import monitoring_service
from app.services.flow_manager import flow_manager
from app.database.mongodb import db_client

def test_e2e_analytics_pipeline():
    with TestClient(app) as client:
        # Setup cleanup block in try/finally
        try:
            # 1. Start network monitoring
            start_resp = client.post("/api/network/start", json={"interface": "Loopback Pseudo-Interface 1"})
            assert start_resp.status_code == 200

            # 2. Generate harmless network traffic
            # Trigger packet callback with a synthetic packet to guarantee a completed flow document in MongoDB
            from scapy.all import IP, TCP
            pkt = IP(src="192.168.1.99", dst="142.250.195.14")/TCP(sport=54321, dport=80, flags="FA")
            pkt.time = time.time()
            monitoring_service.packet_callback(pkt)

            # 3. Stop monitoring to force finalize and persist all active flows
            stop_resp = client.post("/api/network/stop")
            assert stop_resp.status_code == 200

            # 4. Verify MongoDB contains flow documents
            if db_client.logs_collection is not None:
                # Query the database directly to confirm
                stored_flow = db_client.logs_collection.find_one({"source_ip": "192.168.1.99"})
                assert stored_flow is not None
                assert stored_flow["destination_port"] == 80
                assert stored_flow["protocol"] == "TCP"
                flow_id = str(stored_flow["_id"])

                # 5. Call GET /api/logs
                logs_resp = client.get("/api/logs?limit=10&skip=0")
                assert logs_resp.status_code == 200
                logs_data = logs_resp.json()
                assert "logs" in logs_data
                assert logs_data["total"] >= 1
                assert logs_data["limit"] == 10
                assert logs_data["skip"] == 0

                # 6. Call GET /api/logs/{id}
                detail_resp = client.get(f"/api/logs/{flow_id}")
                assert detail_resp.status_code == 200
                detail_data = detail_resp.json()
                assert detail_data["id"] == flow_id
                assert "flow_duration" in detail_data
                assert "syn_flag_count" in detail_data

                # 7. Call GET /api/stats/current
                curr_resp = client.get("/api/stats/current")
                assert curr_resp.status_code == 200
                curr_data = curr_resp.json()
                assert "packets_per_second" in curr_data
                assert "tcp_packets" in curr_data or "tcp_flows" in curr_data

                # 8. Call GET /api/stats/traffic
                traffic_resp = client.get("/api/stats/traffic?duration=1h")
                assert traffic_resp.status_code == 200
                assert "data" in traffic_resp.json()

                # 9. Call GET /api/stats/protocols
                proto_resp = client.get("/api/stats/protocols")
                assert proto_resp.status_code == 200
                assert "TCP" in proto_resp.json()

                # 10. Call GET /api/stats/top-sources
                top_resp = client.get("/api/stats/top-sources?limit=5")
                assert top_resp.status_code == 200
                assert "sources" in top_resp.json()

                # 11. Test Parameter validations (HTTP 400 Bad Request)
                assert client.get("/api/logs?limit=-1").status_code == 400
                assert client.get("/api/logs?skip=-1").status_code == 400
                assert client.get("/api/stats/top-sources?limit=0").status_code == 400
                assert client.get("/api/stats/top-sources?limit=-5").status_code == 400

        finally:
            # 12. Teardown / Cleanup
            monitoring_service.stop_monitoring()
