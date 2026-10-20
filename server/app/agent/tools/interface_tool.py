"""
Network interface information tool — read-only inspection of local interfaces.
Uses psutil. No modifications.
"""
import logging
from typing import Any, Dict, List
from langchain_core.tools import tool
import psutil

logger = logging.getLogger(__name__)


@tool("get_interface_info")
def interface_tool() -> Dict[str, Any]:
    """Inspect local network interfaces. Returns interface names, addresses, status, MTU.
    This is read-only and does not modify any interfaces."""
    try:
        interfaces = []
        stats = psutil.net_if_stats()
        addrs = psutil.net_if_addrs()
        io_counters = psutil.net_io_counters(pernic=True)

        import socket
        for iface_name, iface_stats in stats.items():
            iface_info: Dict[str, Any] = {
                "interface": iface_name,
                "status": "up" if iface_stats.isup else "down",
                "mtu": iface_stats.mtu,
                "speed_mbps": iface_stats.speed,
                "addresses": []
            }

            # Collect addresses
            for addr in addrs.get(iface_name, []):
                addr_entry: Dict[str, Any] = {
                    "family": str(addr.family),
                    "address": addr.address,
                }
                if addr.netmask:
                    addr_entry["netmask"] = addr.netmask
                if addr.family == socket.AF_INET:
                    addr_entry["type"] = "IPv4"
                elif addr.family == socket.AF_INET6:
                    addr_entry["type"] = "IPv6"
                else:
                    addr_entry["type"] = "MAC"
                iface_info["addresses"].append(addr_entry)

            # IO stats
            if iface_name in io_counters:
                counters = io_counters[iface_name]
                iface_info["bytes_sent"] = counters.bytes_sent
                iface_info["bytes_recv"] = counters.bytes_recv
                iface_info["packets_sent"] = counters.packets_sent
                iface_info["packets_recv"] = counters.packets_recv

            interfaces.append(iface_info)

        return {
            "success": True,
            "interfaces": interfaces[:20]  # Limit output
        }
    except Exception as e:
        logger.error(f"Interface tool error: {e}")
        return {"success": False, "error": str(e), "interfaces": []}
