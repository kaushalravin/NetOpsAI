from pydantic import BaseModel
from typing import List, Dict

class CurrentStatsResponse(BaseModel):
    timestamp: str
    packets_per_second: float
    bytes_per_second: float
    active_flows: int
    tcp_packets: int
    udp_packets: int
    icmp_packets: int
    unique_source_ips: int
    unique_destination_ips: int

class TrafficDataItem(BaseModel):
    timestamp: str
    packets_per_second: float
    bytes_per_second: float

class TrafficHistoryResponse(BaseModel):
    duration: str
    data: List[TrafficDataItem]

# Protocols response is Dict[str, float] representing Protocol -> percentage
ProtocolDistributionResponse = Dict[str, float]

class TopSourceItem(BaseModel):
    ip: str
    packet_count: int
    bytes: int

class TopSourcesResponse(BaseModel):
    sources: List[TopSourceItem]
