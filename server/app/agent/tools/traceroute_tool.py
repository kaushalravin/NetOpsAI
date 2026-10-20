"""
Traceroute diagnostic tool — inspects network path to a destination.
All inputs validated. No arbitrary shell execution. Output size limited.
"""
import re
import subprocess
import platform
import logging
from typing import Any, Dict, List
from langchain_core.tools import tool
from pydantic import BaseModel, field_validator

logger = logging.getLogger(__name__)

_ALLOWED_HOST_RE = re.compile(r'^(?:[a-zA-Z0-9\-\.]+)$')


class TracerouteInput(BaseModel):
    host: str
    max_hops: int = 15
    timeout: int = 2

    @field_validator("host")
    @classmethod
    def validate_host(cls, v: str) -> str:
        v = v.strip()
        if not _ALLOWED_HOST_RE.match(v):
            raise ValueError(f"Invalid host format: '{v}'")
        if len(v) > 253:
            raise ValueError("Host too long")
        return v

    @field_validator("max_hops")
    @classmethod
    def validate_max_hops(cls, v: int) -> int:
        if not (1 <= v <= 30):
            raise ValueError("max_hops must be between 1 and 30")
        return v

    @field_validator("timeout")
    @classmethod
    def validate_timeout(cls, v: int) -> int:
        if not (1 <= v <= 10):
            raise ValueError("timeout must be 1-10 seconds")
        return v


def _parse_traceroute_output(output: str) -> List[Dict[str, Any]]:
    hops = []
    # Match lines like: "  1   1 ms   1 ms   2 ms  192.168.1.1"
    # or Linux: " 1  192.168.1.1  1.234 ms  1.345 ms"
    pattern_win = re.compile(r'^\s*(\d+)\s+(?:(\d+)\s*ms|<1\s*ms|\*)\s+.*?(\d+\.\d+\.\d+\.\d+|[a-zA-Z0-9\-\.]+)?\s*$')
    pattern_lin = re.compile(r'^\s*(\d+)\s+([^\s]+)\s+(\d+\.\d+)\s*ms')

    for line in output.splitlines():
        m_win = re.match(r'^\s*(\d+)\s+(<1|\d+)\s*ms.*?([\d\.]+)\s*$', line)
        m_lin = re.match(r'^\s*(\d+)\s+([\d\.]+|[a-zA-Z0-9\.\-]+)\s+([\d\.]+)\s*ms', line)
        if m_win:
            hops.append({
                "hop": int(m_win.group(1)),
                "address": m_win.group(3),
                "latency_ms": float(m_win.group(2)) if m_win.group(2) != '<1' else 0.5
            })
        elif m_lin:
            hops.append({
                "hop": int(m_lin.group(1)),
                "address": m_lin.group(2),
                "latency_ms": float(m_lin.group(3))
            })
    return hops[:30]  # Limit output size


@tool("traceroute_to_host", args_schema=TracerouteInput)
def traceroute_tool(host: str, max_hops: int = 15, timeout: int = 2) -> Dict[str, Any]:
    """Perform a traceroute to inspect the network path to a destination host.
    Returns structured hop information including latency per hop."""
    try:
        params = TracerouteInput(host=host, max_hops=max_hops, timeout=timeout)
    except Exception as e:
        return {"success": False, "host": host, "error": f"Invalid input: {e}", "hops": []}

    try:
        system = platform.system().lower()
        total_timeout = params.max_hops * (params.timeout + 1) + 5

        if system == "windows":
            cmd = ["tracert", "-h", str(params.max_hops), "-w", str(params.timeout * 1000), params.host]
        else:
            cmd = ["traceroute", "-m", str(params.max_hops), "-w", str(params.timeout), params.host]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=total_timeout,
            shell=False
        )
        output = result.stdout + result.stderr
        hops = _parse_traceroute_output(output)

        return {
            "success": True,
            "host": params.host,
            "hops": hops,
            "total_hops": len(hops)
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "host": host, "error": "Traceroute timed out", "hops": []}
    except FileNotFoundError:
        return {"success": False, "host": host, "error": "Traceroute command not available", "hops": []}
    except Exception as e:
        logger.error(f"Traceroute tool error: {e}")
        return {"success": False, "host": host, "error": str(e), "hops": []}
