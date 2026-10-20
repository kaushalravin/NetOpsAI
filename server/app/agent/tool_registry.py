"""
Centralized Tool Registry for NetOpsAI Diagnosis Agent.
Registers diagnostic system tools and MongoDB data access tools.
"""
from typing import List, Dict, Any
from langchain_core.tools import BaseTool

from app.agent.tools.ping_tool import ping_tool
from app.agent.tools.traceroute_tool import traceroute_tool
from app.agent.tools.dns_tool import dns_tool
from app.agent.tools.port_tool import port_tool
from app.agent.tools.routing_tool import routing_tool
from app.agent.tools.interface_tool import interface_tool
from app.agent.tools.connections_tool import connections_tool
from app.agent.tools.firewall_tool import firewall_tool
from app.agent.tools.process_tool import process_tool
from app.agent.tools.service_tool import service_tool
from app.agent.tools.mongodb_tools import (
    get_flow_by_id_tool,
    get_recent_flows_tool,
    get_flows_by_source_tool,
    get_flows_by_destination_tool,
    get_flows_by_protocol_tool,
    get_network_statistics_tool,
    get_protocol_statistics_tool,
    get_top_sources_tool,
)

# 10 diagnostic system tools
diagnostic_tools: List[BaseTool] = [
    ping_tool,
    traceroute_tool,
    dns_tool,
    port_tool,
    routing_tool,
    interface_tool,
    connections_tool,
    firewall_tool,
    process_tool,
    service_tool,
]

# MongoDB tools
mongodb_tools: List[BaseTool] = [
    get_flow_by_id_tool,
    get_recent_flows_tool,
    get_flows_by_source_tool,
    get_flows_by_destination_tool,
    get_flows_by_protocol_tool,
    get_network_statistics_tool,
    get_protocol_statistics_tool,
    get_top_sources_tool,
]

# Combined all registered tools
all_tools: List[BaseTool] = diagnostic_tools + mongodb_tools

# Lookup map by tool name
tool_map: Dict[str, BaseTool] = {tool.name: tool for tool in all_tools}


def get_tool(name: str) -> BaseTool:
    """Retrieve tool by name, raising KeyError if not registered."""
    if name not in tool_map:
        raise KeyError(f"Tool '{name}' is not registered in NetOpsAI tool registry.")
    return tool_map[name]


def get_all_registered_tools() -> List[BaseTool]:
    """Return all tools registered for the agent."""
    return list(all_tools)
