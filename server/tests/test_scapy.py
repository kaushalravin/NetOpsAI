import pytest
import time
from unittest.mock import MagicMock, patch
from scapy.all import IP, IPv6, TCP, UDP, ICMP, ARP
from app.services.scapy_service import scapy_service
from app.services.monitoring_service import monitoring_service

def test_packet_callback_parsing():
    # Setup mock logger to verify log calls
    with patch("app.services.monitoring_service.logger") as mock_logger:
        # Test TCP over IP
        pkt_tcp = IP(src="1.1.1.1", dst="2.2.2.2")/TCP(sport=80, dport=54321)
        pkt_tcp.time = 1700000000.0
        monitoring_service.packet_callback(pkt_tcp)
        
        # Verify log output message contents
        log_msgs = [call.args[0] for call in mock_logger.info.call_args_list]
        assert any("Proto: TCP" in msg for msg in log_msgs)
        assert any("Source: 1.1.1.1:80" in msg for msg in log_msgs)
        assert any("Dest: 2.2.2.2:54321" in msg for msg in log_msgs)

        # Test UDP over IPv6
        pkt_udp = IPv6(src="2001:db8::1", dst="2001:db8::2")/UDP(sport=53, dport=12345)
        pkt_udp.time = 1700000001.0
        monitoring_service.packet_callback(pkt_udp)
        log_msgs = [call.args[0] for call in mock_logger.info.call_args_list]
        assert any("Proto: UDP" in msg for msg in log_msgs)
        assert any("Source: 2001:db8::1:53" in msg for msg in log_msgs)

        # Test ARP
        pkt_arp = ARP(psrc="192.168.1.1", pdst="192.168.1.254")
        monitoring_service.packet_callback(pkt_arp)
        log_msgs = [call.args[0] for call in mock_logger.info.call_args_list]
        assert any("Proto: ARP" in msg for msg in log_msgs)

def test_scapy_service_lifecycle():
    # Mock sniff to return immediately without blocking
    with patch("app.services.scapy_service.sniff") as mock_sniff:
        mock_callback = MagicMock()
        
        # Start
        scapy_service.start(interface="loopback", callback=mock_callback)
        assert scapy_service._thread is not None
        assert scapy_service._thread.is_alive()
        assert scapy_service.interface == "loopback"
        
        # Wait briefly for thread execution
        time.sleep(0.5)
        assert mock_sniff.called
        
        # Stop
        scapy_service.stop()
        assert scapy_service._thread is None
        assert scapy_service.interface is None
