"""
Unit tests for all NetOpsAI diagnostic tools and input validation guardrails.
"""
import pytest
from app.agent.tools.ping_tool import ping_tool, PingInput
from app.agent.tools.dns_tool import dns_tool, DNSInput
from app.agent.tools.port_tool import port_tool, PortInput
from app.agent.tools.routing_tool import routing_tool
from app.agent.tools.interface_tool import interface_tool
from app.agent.tools.connections_tool import connections_tool, ConnectionInspectionInput
from app.agent.tools.firewall_tool import firewall_tool
from app.agent.tools.process_tool import process_tool, ProcessInspectionInput
from app.agent.tools.service_tool import service_tool, ServiceStatusInput
from app.agent.tools.mongodb_tools import (
    get_flow_by_id_tool,
    get_recent_flows_tool,
    get_network_statistics_tool,
    get_protocol_statistics_tool,
    get_top_sources_tool,
)


def test_ping_input_validation():
    # Valid host
    valid = PingInput(host="8.8.8.8", count=2, timeout=1)
    assert valid.host == "8.8.8.8"

    # Malicious command injection attempt must fail
    with pytest.raises(Exception):
        PingInput(host="8.8.8.8; rm -rf /")

    with pytest.raises(Exception):
        PingInput(host="8.8.8.8 && dir")

    # Invalid count
    with pytest.raises(Exception):
        PingInput(host="8.8.8.8", count=50)

    # Invalid timeout
    with pytest.raises(Exception):
        PingInput(host="8.8.8.8", timeout=20)


def test_ping_tool_safe_execution():
    # Ping localhost or safe public IP (127.0.0.1)
    res = ping_tool.invoke({"host": "127.0.0.1", "count": 1, "timeout": 1})
    assert isinstance(res, dict)
    assert "success" in res
    assert res["host"] == "127.0.0.1"


def test_dns_input_validation():
    # Valid domain
    valid = DNSInput(hostname="google.com")
    assert valid.hostname == "google.com"

    # Injection attempt rejected
    with pytest.raises(Exception):
        DNSInput(hostname="google.com; cat /etc/passwd")


def test_dns_tool_execution():
    res = dns_tool.invoke({"hostname": "localhost"})
    assert isinstance(res, dict)
    assert "resolved" in res
    assert res["hostname"] == "localhost"


def test_port_input_validation():
    # Valid port
    valid = PortInput(host="127.0.0.1", port=80, timeout=1)
    assert valid.port == 80

    # Invalid port range
    with pytest.raises(Exception):
        PortInput(host="127.0.0.1", port=99999)

    with pytest.raises(Exception):
        PortInput(host="127.0.0.1", port=-5)


def test_port_tool_execution():
    # Testing an unused local high port should return cleanly without raising
    res = port_tool.invoke({"host": "127.0.0.1", "port": 59999, "timeout": 1})
    assert isinstance(res, dict)
    assert "reachable" in res
    assert res["host"] == "127.0.0.1"
    assert res["port"] == 59999


def test_routing_tool_read_only():
    res = routing_tool.invoke({})
    assert isinstance(res, dict)
    assert "success" in res
    assert "routes" in res
    assert isinstance(res["routes"], list)


def test_interface_tool_read_only():
    res = interface_tool.invoke({})
    assert isinstance(res, dict)
    assert "success" in res
    assert "interfaces" in res
    assert isinstance(res["interfaces"], list)
    assert len(res["interfaces"]) > 0


def test_connections_tool_read_only():
    res = connections_tool.invoke({"limit": 5})
    assert isinstance(res, dict)
    assert "success" in res
    assert "connections" in res
    assert isinstance(res["connections"], list)


def test_firewall_tool_read_only():
    res = firewall_tool.invoke({})
    assert isinstance(res, dict)
    assert "success" in res
    assert "firewall_active" in res


def test_process_tool_read_only():
    # Process inspection by PID
    res = process_tool.invoke({"limit": 5})
    assert isinstance(res, dict)
    assert "success" in res
    assert "processes" in res

    # Bad PID validation
    with pytest.raises(Exception):
        ProcessInspectionInput(pid=-10)


def test_service_tool_read_only():
    res = service_tool.invoke({"limit": 5})
    assert isinstance(res, dict)
    assert "success" in res
    assert "services" in res

    # Bad name validation
    with pytest.raises(Exception):
        ServiceStatusInput(service_name="bad service name with spaces and ; chars")


def test_mongodb_tools(mock_db):
    stats_res = get_network_statistics_tool.invoke({})
    assert isinstance(stats_res, dict)
    assert stats_res["success"] is True

    proto_res = get_protocol_statistics_tool.invoke({})
    assert isinstance(proto_res, dict)
    assert proto_res["success"] is True

    sources_res = get_top_sources_tool.invoke({"limit": 5})
    assert isinstance(sources_res, dict)
    assert sources_res["success"] is True

    flows_res = get_recent_flows_tool.invoke({"limit": 5})
    assert isinstance(flows_res, dict)
    assert flows_res["success"] is True
