"""
Routing table inspection tool — read-only inspection of local routing table.
Uses psutil. No modifications.
"""
import logging
from typing import Any, Dict, List
from langchain_core.tools import tool
import psutil

logger = logging.getLogger(__name__)


@tool("get_routing_table")
def routing_tool() -> Dict[str, Any]:
    """Inspect the local network routing table. Returns structured route information.
    This is read-only and does not modify any routes."""
    try:
        routes: List[Dict[str, Any]] = []
        stats = psutil.net_if_stats()

        # Try to get route info via psutil net_connections or platform-specific
        # psutil doesn't expose routing table directly, use subprocess with allowlisted command
        import platform
        import subprocess

        system = platform.system().lower()
        if system == "windows":
            cmd = ["route", "print", "-4"]
        else:
            cmd = ["ip", "route"]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=5,
            shell=False
        )
        output = result.stdout

        # Parse routes based on OS
        import re
        if system == "windows":
            # Match: "      0.0.0.0          0.0.0.0      192.168.1.1   192.168.1.100"
            for line in output.splitlines():
                m = re.match(
                    r'\s*([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)\s+([\d\.]+)',
                    line
                )
                if m and m.group(1) != "Network":
                    routes.append({
                        "destination": m.group(1),
                        "netmask": m.group(2),
                        "gateway": m.group(3),
                        "interface": m.group(4)
                    })
        else:
            # "default via 192.168.1.1 dev eth0"
            for line in output.splitlines():
                m = re.match(r'(\S+)\s+via\s+([\d\.]+)\s+dev\s+(\S+)', line)
                if m:
                    routes.append({
                        "destination": m.group(1),
                        "gateway": m.group(2),
                        "interface": m.group(3)
                    })
                else:
                    m2 = re.match(r'(\S+)\s+dev\s+(\S+)', line)
                    if m2:
                        routes.append({
                            "destination": m2.group(1),
                            "gateway": "direct",
                            "interface": m2.group(2)
                        })

        return {
            "success": True,
            "routes": routes[:50]  # Limit output
        }
    except FileNotFoundError as e:
        return {"success": False, "error": f"Route command not available: {e}", "routes": []}
    except Exception as e:
        logger.error(f"Routing tool error: {e}")
        return {"success": False, "error": str(e), "routes": []}
