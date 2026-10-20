"""
DNS lookup tool — checks DNS resolution for a hostname.
Read-only. Input validated.
"""
import socket
import logging
from typing import Any, Dict, List
from langchain_core.tools import tool
from pydantic import BaseModel, field_validator

logger = logging.getLogger(__name__)


class DNSInput(BaseModel):
    hostname: str

    @field_validator("hostname")
    @classmethod
    def validate_hostname(cls, v: str) -> str:
        v = v.strip()
        if len(v) > 253 or len(v) == 0:
            raise ValueError("Invalid hostname length")
        # Only allow printable non-whitespace characters
        import re
        if not re.match(r'^[a-zA-Z0-9\.\-\_]+$', v):
            raise ValueError(f"Invalid hostname characters: '{v}'")
        return v


@tool("dns_lookup", args_schema=DNSInput)
def dns_tool(hostname: str) -> Dict[str, Any]:
    """Perform a DNS lookup to check if a hostname can be resolved to IP addresses.
    Returns the resolved addresses or an error if resolution fails."""
    try:
        params = DNSInput(hostname=hostname)
    except Exception as e:
        return {"hostname": hostname, "resolved": False, "error": f"Invalid input: {e}", "addresses": []}

    try:
        results = socket.getaddrinfo(params.hostname, None)
        addresses: List[str] = list({r[4][0] for r in results})
        return {
            "hostname": params.hostname,
            "resolved": True,
            "addresses": addresses[:10]  # Limit output
        }
    except socket.gaierror as e:
        return {
            "hostname": params.hostname,
            "resolved": False,
            "addresses": [],
            "error": str(e)
        }
    except Exception as e:
        logger.error(f"DNS tool error: {e}")
        return {
            "hostname": params.hostname,
            "resolved": False,
            "addresses": [],
            "error": str(e)
        }
