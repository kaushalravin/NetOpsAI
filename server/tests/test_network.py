import pytest
from app.services.monitoring_service import monitoring_service

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_get_interfaces(client):
    response = client.get("/api/network/interfaces")
    assert response.status_code == 200
    data = response.json()
    assert "interfaces" in data
    assert len(data["interfaces"]) > 0
    assert "name" in data["interfaces"][0]

def test_monitoring_lifecycle(client):
    # Ensure starting in stopped state
    monitoring_service.status = "stopped"
    monitoring_service.interface = None
    monitoring_service.started_at = None

    # Get status
    response = client.get("/api/network/status")
    assert response.status_code == 200
    assert response.json()["status"] == "stopped"

    # Start monitoring on an interface (use first available, or fallback 'loopback')
    interfaces_resp = client.get("/api/network/interfaces")
    interface_name = interfaces_resp.json()["interfaces"][0]["name"]

    response = client.post("/api/network/start", json={"interface": interface_name})
    assert response.status_code == 200
    assert response.json()["status"] == "running"
    assert response.json()["interface"] == interface_name

    # Check status again
    response = client.get("/api/network/status")
    assert response.json()["status"] == "running"
    assert response.json()["interface"] == interface_name

    # Try starting again (should conflict)
    response = client.post("/api/network/start", json={"interface": interface_name})
    assert response.status_code == 409

    # Stop monitoring
    response = client.post("/api/network/stop")
    assert response.status_code == 200
    assert response.json()["status"] == "stopped"

    # Check status again
    response = client.get("/api/network/status")
    assert response.json()["status"] == "stopped"
