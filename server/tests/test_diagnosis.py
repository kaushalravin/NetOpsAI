"""
Unit tests for Diagnosis Agent workflow, state transitions, and validation.
"""
import pytest
from app.schemas.diagnosis import DiagnosisRequest, DiagnosisResponse
from app.agent.graph import diagnosis_graph
from app.agent.state import DiagnosisState


def test_diagnosis_request_validation():
    # Valid with flow_id
    req1 = DiagnosisRequest(flow_id="66b8a123")
    assert req1.flow_id == "66b8a123"
    assert req1.query is None

    # Valid with query
    req2 = DiagnosisRequest(query="Diagnose network latency")
    assert req2.query == "Diagnose network latency"
    assert req2.flow_id is None

    # Valid with both
    req3 = DiagnosisRequest(flow_id="66b8a123", query="High packet loss")
    assert req3.flow_id == "66b8a123"
    assert req3.query == "High packet loss"

    # Invalid: neither provided
    with pytest.raises(Exception):
        DiagnosisRequest()

    # Invalid: empty strings
    with pytest.raises(Exception):
        DiagnosisRequest(flow_id="", query="")


def test_diagnosis_graph_execution_localhost(mock_db):
    """Verify that LangGraph executes multi-step workflow for a target host."""
    initial_state = {
        "diagnosis_id": "test_diag_001",
        "user_query": "Check connectivity to 127.0.0.1",
        "flow_id": None,
        "tools_used": [],
        "tool_results": [],
        "findings": [],
        "evidence": [],
        "execution_steps": [],
        "iteration_count": 0,
        "status": "RUNNING",
        "severity": "UNKNOWN",
        "confidence": 0.0,
        "recommendations": []
    }

    result = diagnosis_graph.invoke(initial_state)

    assert result["status"] == "COMPLETED"
    assert result["severity"] in ["LOW", "MEDIUM", "HIGH", "CRITICAL", "UNKNOWN"]
    assert len(result["execution_steps"]) > 0
    # At least one tool should have run (ping or interface inspection)
    assert len(result["tools_used"]) > 0 or len(result["evidence"]) > 0


def test_diagnosis_insufficient_evidence(mock_db):
    """When all steps already used, graph should finalize cleanly."""
    initial_state = {
        "diagnosis_id": "test_diag_insufficient",
        "user_query": "generic query without any IP or domain",
        "flow_id": None,
        "tools_used": ["inspect_network_interfaces", "inspect_routing_table"],
        "tool_results": [],
        "findings": [],
        "evidence": [],
        "execution_steps": [],
        "iteration_count": 5,
        "status": "RUNNING",
        "severity": "UNKNOWN",
        "confidence": 0.0,
        "recommendations": []
    }

    result = diagnosis_graph.invoke(initial_state)
    assert result["status"] == "COMPLETED"
    assert result["severity"] in ["LOW", "UNKNOWN"]


def test_diagnosis_max_iteration_enforcement(mock_db):
    """Ensure the agent respects MAX_DIAGNOSIS_STEPS and stops without looping indefinitely."""
    initial_state = {
        "diagnosis_id": "test_diag_max_steps",
        "user_query": "ping 127.0.0.1",
        "flow_id": None,
        "tools_used": ["ping_host"],
        "tool_results": [],
        "findings": [],
        "evidence": [],
        "execution_steps": [],
        "iteration_count": 6,  # Already at/past max steps
        "status": "RUNNING",
        "severity": "UNKNOWN",
        "confidence": 0.0,
        "recommendations": []
    }

    result = diagnosis_graph.invoke(initial_state)
    assert result["status"] == "COMPLETED"
