"""
API Tests for /api/diagnosis endpoints.
"""
import pytest
from bson import ObjectId


def test_post_diagnosis_missing_params(client, mock_mongodb):
    """Empty body must fail with 422."""
    res = client.post("/api/diagnosis", json={})
    assert res.status_code == 422


def test_post_diagnosis_with_query(client, mock_mongodb):
    """Query-only diagnosis must complete and return structured result."""
    res = client.post("/api/diagnosis", json={"query": "Test localhost reachability 127.0.0.1"})
    assert res.status_code == 200
    data = res.json()
    assert "diagnosis_id" in data
    assert data["status"] in ["COMPLETED", "RUNNING", "FAILED"]
    assert "severity" in data
    assert "confidence" in data
    assert "evidence" in data
    assert "tools_used" in data
    assert "recommendations" in data
    assert "execution_steps" in data


def test_post_diagnosis_with_flow_id(client, mock_mongodb):
    """Flow-specific diagnosis should retrieve flow and run agent."""
    flow_id_str = "66b8a12366b8a12366b8a123"
    mock_mongodb.find_one.return_value = {
        "_id": ObjectId(flow_id_str),
        "source_ip": "192.168.1.50",
        "destination_ip": "127.0.0.1",
        "destination_port": 80,
        "protocol": "TCP",
        "flow_duration": 5.2,
        "total_forward_packets": 10,
        "total_backward_packets": 8,
        "flow_bytes_per_second": 1200.0,
        "flow_iat_mean": 0.05
    }

    res = client.post("/api/diagnosis", json={"flow_id": flow_id_str})
    assert res.status_code == 200
    data = res.json()
    assert data["flow_id"] == flow_id_str
    assert data["status"] in ["COMPLETED", "FAILED"]
    assert "diagnosis_id" in data


def test_get_diagnosis_by_id_not_found(client, mock_mongodb):
    """Missing diagnosis should return 404."""
    from app.database.mongodb import db_client
    db_client.diagnosis_collection.find_one.return_value = None

    res = client.get("/api/diagnosis/diag_nonexistent_id")
    assert res.status_code == 404


def test_get_diagnosis_by_id_found(client, mock_mongodb):
    """Existing diagnosis should be returned correctly."""
    from app.database.mongodb import db_client
    diag_id = "diag_test123"
    db_client.diagnosis_collection.find_one.return_value = {
        "_id": ObjectId("66b8a12366b8a12366b8a123"),
        "diagnosis_id": diag_id,
        "status": "COMPLETED",
        "summary": "Localhost healthy",
        "severity": "LOW",
        "confidence": 0.95,
        "evidence": ["Ping succeeded"],
        "tools_used": ["ping_host"],
        "findings": [{"tool": "ping_host", "result": "Latency 1ms"}],
        "recommendations": ["No issues detected"],
        "execution_steps": [{"step": 1, "action": "Ping", "target": "127.0.0.1"}]
    }

    res = client.get(f"/api/diagnosis/{diag_id}")
    assert res.status_code == 200
    data = res.json()
    assert data["diagnosis_id"] == diag_id
    assert data["severity"] == "LOW"
    assert data["confidence"] == 0.95


def test_get_diagnosis_history(client, mock_mongodb):
    """Recent diagnosis list should be returned."""
    from app.database.mongodb import db_client
    db_client.diagnosis_collection.find.return_value.sort.return_value.limit.return_value = [
        {
            "_id": ObjectId("66b8a12366b8a12366b8a123"),
            "diagnosis_id": "diag_001",
            "status": "COMPLETED",
            "summary": "Report 1",
            "severity": "LOW",
            "confidence": 0.9,
            "evidence": [],
            "tools_used": [],
            "findings": [],
            "recommendations": [],
            "execution_steps": []
        }
    ]

    res = client.get("/api/diagnosis?limit=10")
    assert res.status_code == 200
    data = res.json()
    assert "diagnoses" in data
    assert data["total"] == 1
    assert data["diagnoses"][0]["diagnosis_id"] == "diag_001"
