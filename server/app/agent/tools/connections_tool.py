"""
Connection inspection diagnostic tool — inspects active network connections.
Read-only using psutil.net_connections. No system state modification.
"""
import logging
from typing import Any, Dict, List, Optional
from langchain_core.tools import tool
from pydantic import BaseModel, field_validator
import psutil

logger = logging.getLogger(__name__)


class ConnectionInspectionInput(BaseModel):
    status_filter: Optional[str] = None  # e.g., "ESTABLISHED", "LISTEN", "ALL"
    limit: int = 25

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        return max(1, min(v, 100))

    @field_validator("status_filter")
    @classmethod
    def validate_status_filter(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip().upper()
            allowed = {"ESTABLISHED", "LISTEN", "TIME_WAIT", "CLOSE_WAIT", "SYN_SENT", "SYN_RECV", "ALL"}
            if v not in allowed:
                return "ALL"
        return v


@tool("inspect_connections", args_schema=ConnectionInspectionInput)
def connections_tool(status_filter: Optional[str] = None, limit: int = 25) -> Dict[str, Any]:
    """Inspect current active network connections on the host (read-only).
    Optionally filter by status (e.g. 'ESTABLISHED', 'LISTEN') and limit results."""
    try:
        params = ConnectionInspectionInput(status_filter=status_filter, limit=limit)
    except Exception as e:
        return {"success": False, "error": f"Invalid input: {e}"}

    connections: List[Dict[str, Any]] = []
    try:
        raw_conns = psutil.net_connections(kind="inet")
        target_status = params.status_filter if params.status_filter and params.status_filter != "ALL" else None

        for c in raw_conns:
            if target_status and c.status != target_status:
                continue

            local_addr = f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else ""
            remote_addr = f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else ""

            conn_entry = {
                "local_address": local_addr,
                "remote_address": remote_addr,
                "status": c.status,
                "pid": c.pid,
            }
            connections.append(conn_entry)
            if len(connections) >= params.limit:
                break

        return {
            "success": True,
            "total_found": len(connections),
            "connections": connections
        }
    except psutil.AccessDenied:
        # Limited privileges fallback
        return {
            "success": False,
            "error": "Access denied while querying system network connections.",
            "connections": []
        }
    except Exception as e:
        logger.error(f"Connections inspection error: {e}")
        return {"success": False, "error": str(e), "connections": []}
