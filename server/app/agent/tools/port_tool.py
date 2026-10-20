"""
Port connectivity tool — tests if a specific host:port is reachable.
NOT a port scanner. Tests only one specific port at a time.
Input validated. No arbitrary commands.
"""
import re
import socket
import time
import logging
from typing import Any, Dict
from langchain_core.tools import tool
from pydantic import BaseModel, field_validator

logger = logging.getLogger(__name__)

_ALLOWED_HOST_RE = re.compile(r'^[a-zA-Z0-9\.\-\_]+$')


class PortConnectivityInput(BaseModel):
    host: str
    port: int
    timeout: int = 3

    @field_validator("host")
    @classmethod
    def validate_host(cls, v: str) -> str:
        v = v.strip()
        if not _ALLOWED_HOST_RE.match(v) or len(v) > 253:
            raise ValueError(f"Invalid host: '{v}'")
        return v

    @field_validator("port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        if not (1 <= v <= 65535):
            raise ValueError("port must be 1–65535")
        return v

    @field_validator("timeout")
    @classmethod
    def validate_timeout(cls, v: int) -> int:
        if not (1 <= v <= 10):
            raise ValueError("timeout must be 1–10 seconds")
        return v


PortInput = PortConnectivityInput


@tool("check_port_connectivity", args_schema=PortConnectivityInput)
def port_tool(host: str, port: int, timeout: int = 3) -> Dict[str, Any]:
    """Check whether a specific host and port is reachable (TCP connection test).
    Use this to verify service availability, NOT for port scanning."""
    try:
        params = PortConnectivityInput(host=host, port=port, timeout=timeout)
    except Exception as e:
        return {"reachable": False, "host": host, "port": port, "error": f"Invalid input: {e}"}

    try:
        start = time.monotonic()
        with socket.create_connection((params.host, params.port), timeout=params.timeout):
            latency_ms = (time.monotonic() - start) * 1000
        return {
            "reachable": True,
            "host": params.host,
            "port": params.port,
            "latency_ms": round(latency_ms, 2)
        }
    except socket.timeout:
        return {"reachable": False, "host": params.host, "port": params.port, "error": "Connection timed out"}
    except ConnectionRefusedError:
        return {"reachable": False, "host": params.host, "port": params.port, "error": "Connection refused"}
    except OSError as e:
        return {"reachable": False, "host": params.host, "port": params.port, "error": str(e)}
    except Exception as e:
        logger.error(f"Port check error: {e}")
        return {"reachable": False, "host": params.host, "port": params.port, "error": str(e)}
