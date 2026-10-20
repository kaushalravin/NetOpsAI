"""
End-to-End Test for Agentic AI Diagnosis Workflow.
"""
import pytest
from bson import ObjectId
from app.schemas.diagnosis import DiagnosisRequest
from app.services.diagnosis_service import diagnosis_service
from app.database.mongodb import db_client


def test_diagnosis_end_to_end_flow(mock_mongodb):
    """Full round-trip: flow context → agent → structured result."""
    fake_flow_id = "66b8a12366b8a12366b8a123"
    flow_record = {
        "_id": ObjectId(fake_flow_id),
        "timestamp": "2026-10-08T14:32:25Z",
        "interface": "Wi-Fi",
        "source_ip": "192.168.1.10",
        "destination_ip": "127.0.0.1",
        "source_port": 54321,
        "destination_port": 80,
        "protocol": "TCP",
        "flow_duration": 4.5,
        "total_forward_packets": 20,
        "total_backward_packets": 15,
        "total_length_forward_packets": 2500,
        "total_length_backward_packets": 1800,
        "flow_bytes_per_second": 955.5,
        "flow_packets_per_second": 7.7,
        "flow_iat_mean": 0.12,
        "forward_iat_mean": 0.15,
        "backward_iat_mean": 0.18,
        "syn_flag_count": 2,
        "ack_flag_count": 30,
        "rst_flag_count": 0,
        "fin_flag_count": 1
    }
    mock_mongodb.find_one.return_value = flow_record

    req = DiagnosisRequest(flow_id=fake_flow_id)
    response = diagnosis_service.run_diagnosis(req)

    # Core assertions
    assert response.diagnosis_id.startswith("diag_")
    assert response.status == "COMPLETED"
    assert response.flow_id == fake_flow_id
    assert response.severity in ["LOW", "MEDIUM", "HIGH", "CRITICAL", "UNKNOWN"]
    assert response.confidence >= 0.0
    assert len(response.evidence) > 0
    assert len(response.recommendations) > 0
    assert len(response.execution_steps) > 0


def test_diagnosis_general_query(mock_mongodb):
    """General-query diagnosis (no flow_id) completes cleanly."""
    req = DiagnosisRequest(query="Is the network healthy? 127.0.0.1")
    response = diagnosis_service.run_diagnosis(req)

    assert response.diagnosis_id.startswith("diag_")
    assert response.status == "COMPLETED"
    assert response.severity in ["LOW", "MEDIUM", "HIGH", "CRITICAL", "UNKNOWN"]
    assert len(response.recommendations) > 0


def test_diagnosis_security_guardrails():
    """Verify command injection payloads in tool inputs are rejected."""
    from app.agent.tools.ping_tool import ping_tool, PingInput

    malicious_target = "127.0.0.1; whoami"

    # Validation should raise at the Pydantic model level
    with pytest.raises(Exception):
        PingInput(host=malicious_target, count=1, timeout=1)
