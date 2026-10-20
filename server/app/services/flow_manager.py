import time
import logging
import threading
from typing import Dict, Tuple, Optional, Any
from app.core.config import settings
from app.database.repositories.flow_repository import flow_repository
from app.services.feature_extractor import feature_extractor
from scapy.all import IP, IPv6, TCP, UDP, ICMP, ARP

logger = logging.getLogger(__name__)

class FlowState:
    def __init__(self, source_ip: str, destination_ip: str, source_port: int, destination_port: int, protocol: str, interface: str):
        self.original_source_ip = source_ip
        self.original_destination_ip = destination_ip
        self.original_source_port = source_port
        self.original_destination_port = destination_port
        self.protocol = protocol
        self.interface = interface

        self.fwd_timestamps = []
        self.bwd_timestamps = []
        self.fwd_lengths = []
        self.bwd_lengths = []

        self.fwd_psh_flags = 0
        self.bwd_psh_flags = 0
        self.fwd_urg_flags = 0

        self.syn_flag_count = 0
        self.ack_flag_count = 0
        self.rst_flag_count = 0
        self.fin_flag_count = 0

        self.destination_port = destination_port
        self.last_seen = time.time()

    def add_packet(self, packet, direction: str, length: int) -> bool:
        """Adds a packet to flow state. Returns True if flow should terminate (FIN/RST)."""
        self.last_seen = time.time()
        pkt_time = float(packet.time) if hasattr(packet, 'time') else time.time()

        if direction == "FORWARD":
            self.fwd_timestamps.append(pkt_time)
            self.fwd_lengths.append(length)
        else:
            self.bwd_timestamps.append(pkt_time)
            self.bwd_lengths.append(length)

        # Handle TCP Flags
        should_terminate = False
        if packet.haslayer(TCP):
            flags = packet[TCP].flags
            
            # Count individual flags
            if flags & 0x02: # SYN
                self.syn_flag_count += 1
            if flags & 0x10: # ACK
                self.ack_flag_count += 1
            if flags & 0x04: # RST
                self.rst_flag_count += 1
                should_terminate = True
            if flags & 0x01: # FIN
                self.fin_flag_count += 1
                should_terminate = True

            # Direction-specific flags
            if flags & 0x08: # PSH
                if direction == "FORWARD":
                    self.fwd_psh_flags += 1
                else:
                    self.bwd_psh_flags += 1
            if flags & 0x20: # URG
                if direction == "FORWARD":
                    self.fwd_urg_flags += 1

        return should_terminate


class FlowManager:
    def __init__(self):
        self.active_flows: Dict[Tuple[Tuple[str, int], Tuple[str, int], str], FlowState] = {}
        self.lock = threading.Lock()
        self.interface: str = "loopback"

    

    def get_canonical_key(self,src_ip: str,dst_ip: str,src_port: int,dst_port: int,protocol: str,) -> Tuple[Tuple[str, int], Tuple[str, int], str]:
        """Create a bidirectional key while preserving IP-port pairings."""
        source = (src_ip, src_port)
        destination = (dst_ip, dst_port)
        first, second = sorted((source, destination))
        return (first, second, protocol)



    def add_packet(self, packet, interface: str) -> None:
        """Processes a single captured Scapy packet."""
        try:
            self.interface = interface
            
            # Extract basic network headers
            src_ip = None
            dst_ip = None
            src_port = 0
            dst_port = 0
            protocol = "OTHER"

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

            # Skip packets without source or destination IPs
            if not src_ip or not dst_ip:
                return

            length = len(packet)
            flow_key = self.get_canonical_key(src_ip, dst_ip, src_port, dst_port, protocol)

            with self.lock:
                if flow_key not in self.active_flows:
                    # New flow
                    flow_state = FlowState(src_ip, dst_ip, src_port, dst_port, protocol, interface)
                    self.active_flows[flow_key] = flow_state
                    direction = "FORWARD"
                else:
                    flow_state = self.active_flows[flow_key]
                    # Check direction against the original source
                    if src_ip == flow_state.original_source_ip and src_port == flow_state.original_source_port:
                        direction = "FORWARD"
                    else:
                        direction = "BACKWARD"

                # Update the state and check for immediate TCP termination
                should_terminate = flow_state.add_packet(packet, direction, length)

            if should_terminate:
                self.finalize_flow(flow_key)

        except Exception as e:
            logger.error(f"Error processing packet in FlowManager: {e}")

    def finalize_flow(self,flow_key: Tuple[Tuple[str, int], Tuple[str, int], str],) -> None:
        """Calculates features, inserts document into MongoDB, and cleans up active state."""
        with self.lock:
            flow_state = self.active_flows.pop(flow_key, None)

        if not flow_state:
            return

        try:
            # Extract ML features
            features = feature_extractor.extract_features(flow_state)
            
            # Form final MongoDB network log document
            log_doc = {
                "timestamp": datetime_iso_now(),
                "interface": flow_state.interface,
                "source_ip": flow_state.original_source_ip,
                "destination_ip": flow_state.original_destination_ip,
                "source_port": int(flow_state.original_source_port),
                "destination_port": int(flow_state.original_destination_port),
                "protocol": flow_state.protocol,
                **features
            }

            # Persist to database
            flow_repository.insert(log_doc)
            logger.info(f"Persisted aggregated flow to MongoDB: {flow_state.original_source_ip} -> {flow_state.original_destination_ip}")
        except Exception as e:
            logger.error(f"Failed to persist finalized flow: {e}")

    def check_expired_flows(self) -> None:
        """Scan active flows and finalize any that have exceeded the timeout limit."""
        expired_keys = []
        now = time.time()
        timeout = settings.FLOW_TIMEOUT_SECONDS

        with self.lock:
            for key, flow in self.active_flows.items():
                if now - flow.last_seen > timeout:
                    expired_keys.append(key)

        for key in expired_keys:
            logger.info(f"Finalizing timed-out flow: {key}")
            self.finalize_flow(key)

    def finalize_all(self) -> None:
        """Force finalize all remaining active flows (e.g. when monitoring stops)."""
        keys = []
        with self.lock:
            keys = list(self.active_flows.keys())

        for key in keys:
            self.finalize_flow(key)


def datetime_iso_now() -> str:
    from datetime import datetime
    return datetime.utcnow().isoformat() + "Z"

flow_manager = FlowManager()
