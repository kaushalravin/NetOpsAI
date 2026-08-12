import pytest
from app.services.flow_manager import flow_manager, FlowState
from scapy.all import IP, TCP

def test_canonical_flow_key():
    # Test that reverse connections maps to the same canonical key
    key1 = flow_manager.get_canonical_key("192.168.1.10", "10.0.0.1", 1234, 80, "TCP")
    key2 = flow_manager.get_canonical_key("10.0.0.1", "192.168.1.10", 80, 1234, "TCP")
    
    assert key1 == key2
    assert key1[0] == "10.0.0.1" # sorted IPs
    assert key1[2] == 80 # sorted ports

def test_direction_classification():
    # Initialize a new flow via flow manager
    pkt1 = IP(src="192.168.1.10", dst="10.0.0.1")/TCP(sport=1234, dport=80)
    flow_manager.add_packet(pkt1, "loopback")

    key = flow_manager.get_canonical_key("192.168.1.10", "10.0.0.1", 1234, 80, "TCP")
    assert key in flow_manager.active_flows
    
    flow_state = flow_manager.active_flows[key]
    assert flow_state.original_source_ip == "192.168.1.10"
    assert flow_state.original_source_port == 1234

    # Reverse direction packet
    pkt2 = IP(src="10.0.0.1", dst="192.168.1.10")/TCP(sport=80, dport=1234)
    flow_manager.add_packet(pkt2, "loopback")
    
    # Verify forward and backward counts
    assert len(flow_state.fwd_timestamps) == 1
    assert len(flow_state.bwd_timestamps) == 1

    # Cleanup
    flow_manager.finalize_all()
    assert len(flow_manager.active_flows) == 0
