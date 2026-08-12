import pytest
from app.services.feature_extractor import feature_extractor
from app.services.flow_manager import FlowState
from scapy.all import IP, TCP

def test_feature_extractor_calculations():
    # Construct a FlowState using dynamic constructor parameters
    flow = FlowState(
        source_ip="192.168.1.1",
        destination_ip="192.168.1.2",
        source_port=12345,
        destination_port=80,
        protocol="TCP",
        interface="loopback"
    )

    # Let's create dummy Scapy packets
    pkt1 = IP(src="192.168.1.1", dst="192.168.1.2")/TCP(sport=12345, dport=80, flags="S")
    pkt1.time = 1.0
    
    pkt2 = IP(src="192.168.1.1", dst="192.168.1.2")/TCP(sport=12345, dport=80, flags="A")
    pkt2.time = 2.0

    pkt3 = IP(src="192.168.1.2", dst="192.168.1.1")/TCP(sport=80, dport=12345, flags="PA")
    pkt3.time = 3.0

    # Add packets
    flow.add_packet(pkt1, "FORWARD", 100)
    flow.add_packet(pkt2, "FORWARD", 200)
    flow.add_packet(pkt3, "BACKWARD", 300)

    # Extract features
    feats = feature_extractor.extract_features(flow)

    # Verify features mathematically
    assert feats["flow_duration"] == 2.0
    assert feats["total_forward_packets"] == 2
    assert feats["total_backward_packets"] == 1
    assert feats["total_length_forward_packets"] == 300.0
    assert feats["total_length_backward_packets"] == 300.0
    assert feats["forward_packet_length_mean"] == 150.0
    assert feats["backward_packet_length_mean"] == 300.0
    
    # flow_bytes_per_second = total bytes (600) / flow_duration (2.0) = 300
    assert feats["flow_bytes_per_second"] == 300.0
    # flow_packets_per_second = total pkts (3) / flow_duration (2.0) = 1.5
    assert feats["flow_packets_per_second"] == 1.5

    # Flow IATs: [1.0, 2.0, 3.0] -> diffs: [1.0, 1.0] -> mean: 1.0
    assert feats["flow_iat_mean"] == 1.0
    # Forward IATs: [1.0, 2.0] -> diffs: [1.0] -> mean: 1.0
    assert feats["forward_iat_mean"] == 1.0
    # Backward IATs: [3.0] -> diffs: [] -> mean: 0.0
    assert feats["backward_iat_mean"] == 0.0

    # TCP Flag counts
    assert feats["syn_flag_count"] == 1
    assert feats["ack_flag_count"] == 2 # Packet 2 and Packet 3 both have ACK
    assert feats["rst_flag_count"] == 0
    assert feats["fin_flag_count"] == 0
    assert feats["forward_psh_flags"] == 0
    assert feats["backward_psh_flags"] == 1 # Packet 3 has PSH

    # Average packet size: 600 / 3 = 200.0
    assert feats["average_packet_size"] == 200.0
