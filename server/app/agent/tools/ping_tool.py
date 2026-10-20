"""
Ping diagnostic tool — tests basic reachability and latency.
All inputs are validated with Pydantic. No arbitrary shell execution.
"""
import re
import subprocess
import platform
import logging
from typing import Any, Dict
from langchain_core.tools import tool
from pydantic import BaseModel, field_validator

logger = logging.getLogger(__name__)

_ALLOWED_HOST_RE = re.compile(
    r'^(?:[a-zA-Z0-9\-\.]+)$'
)

class PingInput(BaseModel):
    host: str
    count: int = 4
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

    @field_validator("count")
    @classmethod
    def validate_count(cls, v: int) -> int:
        if not (1 <= v <= 10):
            raise ValueError("count must be between 1 and 10")
        return v

    @field_validator("timeout")
    @classmethod
    def validate_timeout(cls, v: int) -> int:
        if not (1 <= v <= 10):
            raise ValueError("timeout must be between 1 and 10 seconds")
        return v


@tool("ping_host", args_schema=PingInput)
def ping_tool(host: str, count: int = 4, timeout: int = 2) -> Dict[str, Any]:
    """Test basic reachability and measure round-trip latency to a host using ICMP ping.
    Returns packet loss percentage and latency statistics."""
    try:
        params = PingInput(host=host, count=count, timeout=timeout)
    except Exception as e:
        return {"success": False, "host": host, "error": f"Invalid input: {e}"}

    try:
        system = platform.system().lower()
        if system == "windows":
            cmd = ["ping", "-n", str(params.count), "-w", str(params.timeout * 1000), params.host]
        else:
            cmd = ["ping", "-c", str(params.count), "-W", str(params.timeout), params.host]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=params.timeout * params.count + 5,
            shell=False
        )
        output = result.stdout + result.stderr

        # Parse results
        packets_sent = params.count
        packets_received = 0
        packet_loss = 100.0
        min_lat = max_lat = avg_lat = 0.0

        if system == "windows":
            # Windows: "Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)"
            sent_m = re.search(r'Sent\s*=\s*(\d+)', output)
            recv_m = re.search(r'Received\s*=\s*(\d+)', output)
            loss_m = re.search(r'\((\d+)%\s*loss\)', output)
            if sent_m:
                packets_sent = int(sent_m.group(1))
            if recv_m:
                packets_received = int(recv_m.group(1))
            if loss_m:
                packet_loss = float(loss_m.group(1))

            # Latency: "Minimum = 1ms, Maximum = 3ms, Average = 2ms"
            lat_m = re.search(r'Minimum\s*=\s*(\d+)ms.*Maximum\s*=\s*(\d+)ms.*Average\s*=\s*(\d+)ms', output)
            if lat_m:
                min_lat = float(lat_m.group(1))
                max_lat = float(lat_m.group(2))
                avg_lat = float(lat_m.group(3))
        else:
            # Linux/Mac: "4 packets transmitted, 4 received, 0% packet loss"
            trans_m = re.search(r'(\d+) packets transmitted', output)
            recv_m = re.search(r'(\d+) received', output)
            loss_m = re.search(r'(\d+(?:\.\d+)?)% packet loss', output)
            if trans_m:
                packets_sent = int(trans_m.group(1))
            if recv_m:
                packets_received = int(recv_m.group(1))
            if loss_m:
                packet_loss = float(loss_m.group(1))
            # rtt min/avg/max/mdev: "1.234/2.345/3.456/0.123 ms"
            rtt_m = re.search(r'rtt.*?=\s*([\d.]+)/([\d.]+)/([\d.]+)', output)
            if rtt_m:
                min_lat = float(rtt_m.group(1))
                avg_lat = float(rtt_m.group(2))
                max_lat = float(rtt_m.group(3))

        success = packets_received > 0
        return {
            "success": success,
            "host": params.host,
            "packets_sent": packets_sent,
            "packets_received": packets_received,
            "packet_loss_percent": packet_loss,
            "min_latency_ms": min_lat,
            "avg_latency_ms": avg_lat,
            "max_latency_ms": max_lat,
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "host": host, "error": "Ping timed out"}
    except Exception as e:
        logger.error(f"Ping tool error: {e}")
        return {"success": False, "host": host, "error": str(e)}
