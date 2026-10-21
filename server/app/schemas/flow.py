from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class FlowBase(BaseModel):
    timestamp: str
    interface: str
    source_ip: str
    destination_ip: str
    source_port: int
    destination_port: int
    protocol: str
    
    # The 24 ML Features:
    flow_duration: float
    total_forward_packets: int
    total_backward_packets: int
    total_length_forward_packets: float
    total_length_backward_packets: float
    forward_packet_length_mean: float
    backward_packet_length_mean: float
    flow_bytes_per_second: float
    flow_packets_per_second: float
    flow_iat_mean: float
    forward_iat_mean: float
    backward_iat_mean: float
    forward_psh_flags: int
    backward_psh_flags: int
    forward_urg_flags: int
    syn_flag_count: int
    ack_flag_count: int
    rst_flag_count: int
    fin_flag_count: int
    average_packet_size: float
    active_mean: float
    idle_mean: float
    ids_prediction: str = "UNAVAILABLE"
    ids_attack_probability: Optional[float] = None
    ids_threshold: float = 0.25
    ids_model_version: str = "v3_grouped"

class FlowResponse(FlowBase):
    id: str

class FlowListResponse(BaseModel):
    logs: List[FlowResponse]
    total: int
    limit: int
    skip: int
