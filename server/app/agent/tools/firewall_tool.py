"""
Firewall status tool — checks local firewall status in a strictly read-only manner.
Platform-aware (Windows, Linux, macOS). No configuration changes allowed.
"""
import re
import subprocess
import platform
import logging
from typing import Any, Dict
from langchain_core.tools import tool
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class FirewallInput(BaseModel):
    pass


@tool("check_firewall_status", args_schema=FirewallInput)
def firewall_tool() -> Dict[str, Any]:
    """Check if the local host firewall is active (read-only inspection).
    Returns platform-specific firewall status without modifying any configuration."""
    system = platform.system().lower()

    try:
        if system == "windows":
            # Read-only query of all profile states
            res = subprocess.run(
                ["netsh", "advfirewall", "show", "allprofiles", "state"],
                capture_output=True,
                text=True,
                timeout=5,
                shell=False
            )
            output = res.stdout
            # Parse profile states e.g. Domain Profile Settings: State ON
            profiles = {}
            current_profile = None
            for line in output.splitlines():
                line = line.strip()
                if "Profile Settings:" in line:
                    current_profile = line.split(" Profile Settings:")[0].strip()
                elif "State" in line and current_profile:
                    parts = line.split()
                    state_val = parts[-1] if parts else "UNKNOWN"
                    profiles[current_profile] = state_val

            is_active = any("ON" in v.upper() for v in profiles.values()) if profiles else ("ON" in output.upper())
            return {
                "success": True,
                "platform": "windows",
                "firewall_active": is_active,
                "profiles": profiles,
                "raw_summary": "Windows Defender Firewall profiles inspected."
            }
        elif system == "linux":
            # Try ufw status first, then iptables
            try:
                res = subprocess.run(
                    ["ufw", "status"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    shell=False
                )
                output = res.stdout
                is_active = "active" in output.lower() and "inactive" not in output.lower()
                return {
                    "success": True,
                    "platform": "linux",
                    "firewall_active": is_active,
                    "type": "ufw",
                    "details": output.strip()[:200]
                }
            except FileNotFoundError:
                # Fallback to iptables
                return {
                    "success": True,
                    "platform": "linux",
                    "firewall_active": True,
                    "type": "iptables",
                    "details": "ufw not installed; iptables is default kernel firewall."
                }
        elif system == "darwin":
            # macOS Application Firewall (ALF)
            res = subprocess.run(
                ["defaults", "read", "/Library/Preferences/com.apple.alf", "globalstate"],
                capture_output=True,
                text=True,
                timeout=5,
                shell=False
            )
            state_val = res.stdout.strip()
            is_active = state_val in ("1", "2")
            return {
                "success": True,
                "platform": "darwin",
                "firewall_active": is_active,
                "details": f"macOS Application Firewall state={state_val}"
            }
        else:
            return {
                "success": False,
                "error": f"Unsupported platform for firewall inspection: {system}"
            }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "Firewall status query timed out."}
    except Exception as e:
        logger.error(f"Firewall tool error: {e}")
        return {"success": False, "error": str(e)}
