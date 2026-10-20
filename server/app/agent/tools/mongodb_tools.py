"""
Controlled MongoDB tools for the NetOpsAI diagnosis agent.
All database access is through flow_repository.
Read-only queries, limits strictly enforced, no raw database handles exposed.
"""
import logging
from typing import Any, Dict, List, Optional
from langchain_core.tools import tool
from pydantic import BaseModel, field_validator
from app.database.repositories.flow_repository import flow_repository

logger = logging.getLogger(__name__)


# -------------------------------------------------------------
# 1. get_flow_by_id
# -------------------------------------------------------------
class FlowByIdInput(BaseModel):
    flow_id: str

    @field_validator("flow_id")
    @classmethod
    def validate_flow_id(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("flow_id cannot be empty")
        return v


@tool("get_flow_by_id", args_schema=FlowByIdInput)
def get_flow_by_id_tool(flow_id: str) -> Dict[str, Any]:
    """Retrieve details and ML feature vector for a specific network flow by its ID."""
    try:
        flow = flow_repository.get_by_id(flow_id)
        if not flow:
            return {"success": False, "error": f"Flow {flow_id} not found", "flow": None}
        return {"success": True, "flow": flow}
    except Exception as e:
        logger.error(f"Error in get_flow_by_id tool: {e}")
        return {"success": False, "error": str(e), "flow": None}


# -------------------------------------------------------------
# 2. get_recent_flows
# -------------------------------------------------------------
class RecentFlowsInput(BaseModel):
    limit: int = 10
    protocol: Optional[str] = None
    source_ip: Optional[str] = None
    destination_ip: Optional[str] = None

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        return max(1, min(v, 50))


@tool("get_recent_flows", args_schema=RecentFlowsInput)
def get_recent_flows_tool(
    limit: int = 10,
    protocol: Optional[str] = None,
    source_ip: Optional[str] = None,
    destination_ip: Optional[str] = None
) -> Dict[str, Any]:
    """Retrieve recent network flow logs with optional filters (protocol, source_ip, destination_ip)."""
    try:
        flows = flow_repository.get_recent(
            limit=limit,
            protocol=protocol,
            source_ip=source_ip,
            destination_ip=destination_ip
        )
        return {"success": True, "count": len(flows), "flows": flows}
    except Exception as e:
        logger.error(f"Error in get_recent_flows tool: {e}")
        return {"success": False, "error": str(e), "flows": []}


# -------------------------------------------------------------
# 3. get_flows_by_source
# -------------------------------------------------------------
class FlowsBySourceInput(BaseModel):
    source_ip: str
    limit: int = 10

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        return max(1, min(v, 50))


@tool("get_flows_by_source", args_schema=FlowsBySourceInput)
def get_flows_by_source_tool(source_ip: str, limit: int = 10) -> Dict[str, Any]:
    """Retrieve recent network flows originating from a specific source IP address."""
    try:
        flows = flow_repository.get_recent(limit=limit, source_ip=source_ip)
        return {"success": True, "source_ip": source_ip, "count": len(flows), "flows": flows}
    except Exception as e:
        logger.error(f"Error in get_flows_by_source tool: {e}")
        return {"success": False, "error": str(e), "flows": []}


# -------------------------------------------------------------
# 4. get_flows_by_destination
# -------------------------------------------------------------
class FlowsByDestinationInput(BaseModel):
    destination_ip: str
    limit: int = 10

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        return max(1, min(v, 50))


@tool("get_flows_by_destination", args_schema=FlowsByDestinationInput)
def get_flows_by_destination_tool(destination_ip: str, limit: int = 10) -> Dict[str, Any]:
    """Retrieve recent network flows destined for a specific destination IP address."""
    try:
        flows = flow_repository.get_recent(limit=limit, destination_ip=destination_ip)
        return {"success": True, "destination_ip": destination_ip, "count": len(flows), "flows": flows}
    except Exception as e:
        logger.error(f"Error in get_flows_by_destination tool: {e}")
        return {"success": False, "error": str(e), "flows": []}


# -------------------------------------------------------------
# 5. get_flows_by_protocol
# -------------------------------------------------------------
class FlowsByProtocolInput(BaseModel):
    protocol: str
    limit: int = 10

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        return max(1, min(v, 50))


@tool("get_flows_by_protocol", args_schema=FlowsByProtocolInput)
def get_flows_by_protocol_tool(protocol: str, limit: int = 10) -> Dict[str, Any]:
    """Retrieve recent network flows using a specific protocol (TCP, UDP, ICMP)."""
    try:
        flows = flow_repository.get_recent(limit=limit, protocol=protocol)
        return {"success": True, "protocol": protocol, "count": len(flows), "flows": flows}
    except Exception as e:
        logger.error(f"Error in get_flows_by_protocol tool: {e}")
        return {"success": False, "error": str(e), "flows": []}


# -------------------------------------------------------------
# 6. get_network_statistics
# -------------------------------------------------------------
class EmptyInput(BaseModel):
    pass


@tool("get_network_statistics", args_schema=EmptyInput)
def get_network_statistics_tool() -> Dict[str, Any]:
    """Retrieve current dashboard-level network statistics (packet rate, bandwidth, active flows, IP counts)."""
    try:
        stats = flow_repository.get_current_stats()
        return {"success": True, "statistics": stats}
    except Exception as e:
        logger.error(f"Error in get_network_statistics tool: {e}")
        return {"success": False, "error": str(e), "statistics": {}}


# -------------------------------------------------------------
# 7. get_protocol_statistics
# -------------------------------------------------------------
@tool("get_protocol_statistics", args_schema=EmptyInput)
def get_protocol_statistics_tool() -> Dict[str, Any]:
    """Retrieve protocol distribution percentages (TCP, UDP, ICMP) across observed traffic."""
    try:
        dist = flow_repository.get_protocol_distribution()
        return {"success": True, "protocol_distribution": dist}
    except Exception as e:
        logger.error(f"Error in get_protocol_statistics tool: {e}")
        return {"success": False, "error": str(e), "protocol_distribution": {}}


# -------------------------------------------------------------
# 8. get_top_sources
# -------------------------------------------------------------
class TopSourcesInput(BaseModel):
    limit: int = 10

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        return max(1, min(v, 50))


@tool("get_top_sources", args_schema=TopSourcesInput)
def get_top_sources_tool(limit: int = 10) -> Dict[str, Any]:
    """Retrieve top source IPs sorted by packet and byte volumes."""
    try:
        sources = flow_repository.get_top_sources(limit=limit)
        return {"success": True, "sources": sources}
    except Exception as e:
        logger.error(f"Error in get_top_sources tool: {e}")
        return {"success": False, "error": str(e), "sources": []}
