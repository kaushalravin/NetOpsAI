"""
Service status diagnostic tool — inspects system/network services in a strictly read-only manner.
Never starts, stops, or modifies any service.
"""
import re
import platform
import subprocess
import logging
from typing import Any, Dict, List, Optional
from langchain_core.tools import tool
from pydantic import BaseModel, field_validator
import psutil

logger = logging.getLogger(__name__)

_SAFE_NAME_RE = re.compile(r'^[a-zA-Z0-9_\-\.]+$')


class ServiceStatusInput(BaseModel):
    service_name: Optional[str] = None
    limit: int = 15

    @field_validator("service_name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if not _SAFE_NAME_RE.match(v):
                raise ValueError("Invalid service name format (alphanumeric, -, _, . only)")
            if len(v) > 100:
                raise ValueError("Service name too long")
        return v

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        return max(1, min(v, 50))


@tool("inspect_service_status", args_schema=ServiceStatusInput)
def service_tool(service_name: Optional[str] = None, limit: int = 15) -> Dict[str, Any]:
    """Inspect whether a system or network service is running (read-only).
    Optionally query a specific service by name. Never modifies or restarts services."""
    try:
        params = ServiceStatusInput(service_name=service_name, limit=limit)
    except Exception as e:
        return {"success": False, "error": f"Invalid input: {e}"}

    system = platform.system().lower()
    services: List[Dict[str, Any]] = []

    try:
        if system == "windows" and hasattr(psutil, "win_service_iter"):
            target = params.service_name.lower() if params.service_name else None
            for s in psutil.win_service_iter():
                try:
                    s_name = s.name()
                    s_display = s.display_name()
                    s_status = s.status()

                    if target:
                        if target in s_name.lower() or target in s_display.lower():
                            services.append({
                                "name": s_name,
                                "display_name": s_display,
                                "status": s_status
                            })
                    else:
                        # Include network-related services by default if no filter
                        if any(kw in s_name.lower() or kw in s_display.lower() for kw in ["net", "dhcp", "dns", "lan", "tcp", "ip", "wlan"]):
                            services.append({
                                "name": s_name,
                                "display_name": s_display,
                                "status": s_status
                            })
                    if len(services) >= params.limit:
                        break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            return {"success": True, "count": len(services), "services": services}
        elif system == "linux":
            if params.service_name:
                cmd = ["systemctl", "is-active", params.service_name]
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=5, shell=False)
                status_str = res.stdout.strip() or "inactive"
                return {
                    "success": True,
                    "services": [{"name": params.service_name, "status": status_str}]
                }
            else:
                return {
                    "success": True,
                    "services": [],
                    "message": "Specify service_name (e.g. 'networking', 'systemd-resolved') to query status."
                }
        else:
            return {
                "success": True,
                "services": [],
                "message": f"Service inspection not fully implemented for platform: {system}"
            }
    except Exception as e:
        logger.error(f"Service status tool error: {e}")
        return {"success": False, "error": str(e), "services": []}
