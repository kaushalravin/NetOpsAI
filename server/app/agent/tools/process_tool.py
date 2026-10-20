"""
Process inspection diagnostic tool — inspects processes associated with network connections.
Read-only using psutil. Never terminates or alters any process.
"""
import logging
from typing import Any, Dict, List, Optional
from langchain_core.tools import tool
from pydantic import BaseModel, field_validator
import psutil

logger = logging.getLogger(__name__)


class ProcessInspectionInput(BaseModel):
    pid: Optional[int] = None
    name_filter: Optional[str] = None
    limit: int = 15

    @field_validator("pid")
    @classmethod
    def validate_pid(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v < 0:
            raise ValueError("PID must be non-negative")
        return v

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        return max(1, min(v, 50))


@tool("inspect_process", args_schema=ProcessInspectionInput)
def process_tool(
    pid: Optional[int] = None,
    name_filter: Optional[str] = None,
    limit: int = 15
) -> Dict[str, Any]:
    """Inspect local processes (read-only) by PID or name filter.
    Useful for checking network services or process resource usage.
    Never terminates or modifies any process."""
    try:
        params = ProcessInspectionInput(pid=pid, name_filter=name_filter, limit=limit)
    except Exception as e:
        return {"success": False, "error": f"Invalid input: {e}"}

    results: List[Dict[str, Any]] = []

    try:
        if params.pid is not None:
            # Query specific process
            if not psutil.pid_exists(params.pid):
                return {"success": False, "error": f"Process with PID {params.pid} does not exist"}
            try:
                proc = psutil.Process(params.pid)
                pinfo = proc.as_dict(attrs=["pid", "name", "status", "num_threads"])
                results.append(pinfo)
            except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
                return {"success": False, "error": f"Could not inspect PID {params.pid}: {e}"}
        else:
            # List processes with optional filter
            filter_lower = params.name_filter.lower() if params.name_filter else None
            for proc in psutil.process_iter(attrs=["pid", "name", "status", "num_threads"]):
                try:
                    info = proc.info
                    name = info.get("name") or ""
                    if filter_lower and filter_lower not in name.lower():
                        continue
                    results.append(info)
                    if len(results) >= params.limit:
                        break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

        return {
            "success": True,
            "count": len(results),
            "processes": results
        }
    except Exception as e:
        logger.error(f"Process inspection tool error: {e}")
        return {"success": False, "error": str(e), "processes": []}
