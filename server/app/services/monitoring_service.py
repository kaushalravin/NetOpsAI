import logging
from datetime import datetime
from typing import Optional, Dict, Any
from app.services.scapy_service import scapy_service
from scapy.all import IP, IPv6, TCP, UDP, ICMP, ARP

logger = logging.getLogger(__name__)

class MonitoringService:
    def __init__(self):
        self.status: str = "stopped"
        self.interface: Optional[str] = None
        self.started_at: Optional[str] = None

    def start_monitoring(self, interface: str) -> Dict[str, Any]:
        if self.status == "running":
            logger.warning("Attempted to start monitoring while already running.")
            raise ValueError("Monitoring is already running")

        self.status = "running"
        self.interface = interface
        self.started_at = datetime.utcnow().isoformat() + "Z"
        
        # Start background Scapy sniffing
        scapy_service.start(interface=interface, callback=self.packet_callback)
        logger.info(f"Monitoring started successfully on interface: {interface}")
        
        return {
            "status": self.status,
            "interface": self.interface,
            "message": "Network monitoring started successfully"
        }

    def stop_monitoring(self) -> Dict[str, Any]:
        scapy_service.stop()
        self.status = "stopped"
        self.interface = None
        self.started_at = None
        
        logger.info("Monitoring stopped successfully.")
        
        return {
            "status": self.status,
            "message": "Network monitoring stopped successfully"
        }

    def get_status(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "interface": self.interface,
            "started_at": self.started_at
        }

    def packet_callback(self, packet) -> None:
        """Lightweight packet callback for Phase 2 verification and Phase 3 flow aggregation."""
        try:
            try:
                # Get epoch packet time and convert to ISO format
                ts = datetime.fromtimestamp(float(packet.time)).isoformat() + "Z"
            except Exception:
                ts = datetime.utcnow().isoformat() + "Z"

            length = len(packet)
            protocol = "OTHER"
            src_ip = None
            dst_ip = None
            src_port = None
            dst_port = None

            if packet.haslayer(IP):
                src_ip = packet[IP].src
                dst_ip = packet[IP].dst
                if packet.haslayer(TCP):
                    protocol = "TCP"
                    src_port = int(packet[TCP].sport)
                    dst_port = int(packet[TCP].dport)
                elif packet.haslayer(UDP):
                    protocol = "UDP"
                    src_port = int(packet[UDP].sport)
                    dst_port = int(packet[UDP].dport)
                elif packet.haslayer(ICMP):
                    protocol = "ICMP"
                else:
                    protocol = "IP"
            elif packet.haslayer(IPv6):
                src_ip = packet[IPv6].src
                dst_ip = packet[IPv6].dst
                if packet.haslayer(TCP):
                    protocol = "TCP"
                    src_port = int(packet[TCP].sport)
                    dst_port = int(packet[TCP].dport)
                elif packet.haslayer(UDP):
                    protocol = "UDP"
                    src_port = int(packet[UDP].sport)
                    dst_port = int(packet[UDP].dport)
                else:
                    protocol = "IPv6"
            elif packet.haslayer(ARP):
                protocol = "ARP"
                src_ip = packet[ARP].psrc
                dst_ip = packet[ARP].pdst

            logger.info(
                f"[CAPTURE] Timestamp: {ts} | Proto: {protocol} | "
                f"Source: {src_ip}:{src_port} | Dest: {dst_ip}:{dst_port} | Size: {length} bytes"
            )

            # Pass the packet to flow_manager for aggregation and feature extraction
            from app.services.flow_manager import flow_manager
            flow_manager.add_packet(packet, self.interface or "loopback")

        except Exception as e:
            # Safely handle any parsing errors so monitoring doesn't crash
            logger.error(f"Error parsing captured packet: {e}")

monitoring_service = MonitoringService()
