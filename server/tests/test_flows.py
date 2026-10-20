
from app.services.flow_manager import flow_manager


def test_canonical_flow_key():
    """Reverse packets should map to the same bidirectional flow."""
    key1 = flow_manager.get_canonical_key(
        "192.168.1.10", "10.0.0.1", 1234, 80, "TCP"
    )
    key2 = flow_manager.get_canonical_key(
        "10.0.0.1", "192.168.1.10", 80, 1234, "TCP"
    )

    assert key1 == key2


def test_canonical_key_preserves_ip_port_pairings():
    """Distinct endpoint pairings must not collide."""
    key1 = flow_manager.get_canonical_key(
        "10.0.0.1", "10.0.0.2", 50000, 443, "TCP"
    )
    key2 = flow_manager.get_canonical_key(
        "10.0.0.1", "10.0.0.2", 443, 50000, "TCP"
    )

    assert key1 != key2


def test_canonical_key_separates_protocols():
    key_tcp = flow_manager.get_canonical_key(
        "10.0.0.1", "10.0.0.2", 50000, 443, "TCP"
    )
    key_udp = flow_manager.get_canonical_key(
        "10.0.0.1", "10.0.0.2", 50000, 443, "UDP"
    )

    assert key_tcp != key_udp


def test_direction_classification():
    """Forward and reverse packets should share one flow state."""
    from scapy.all import IP, TCP

    pkt1 = (
        IP(src="192.168.1.10", dst="10.0.0.1")
        / TCP(sport=1234, dport=80)
    )
    flow_manager.add_packet(pkt1, "loopback")

    key = flow_manager.get_canonical_key(
        "192.168.1.10", "10.0.0.1", 1234, 80, "TCP"
    )
    assert key in flow_manager.active_flows

    flow_state = flow_manager.active_flows[key]
    assert flow_state.original_source_ip == "192.168.1.10"
    assert flow_state.original_source_port == 1234

    pkt2 = (
        IP(src="10.0.0.1", dst="192.168.1.10")
        / TCP(sport=80, dport=1234)
    )
    flow_manager.add_packet(pkt2, "loopback")

    assert len(flow_state.fwd_timestamps) == 1
    assert len(flow_state.bwd_timestamps) == 1

    flow_manager.finalize_all()
    assert len(flow_manager.active_flows) == 0
