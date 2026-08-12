from bson import ObjectId

def test_get_logs_empty(client, mock_mongodb):
    mock_mongodb.find.return_value.sort.return_value.skip.return_value.limit.return_value = []
    mock_mongodb.count_documents.return_value = 0

    response = client.get("/api/logs")
    assert response.status_code == 200
    data = response.json()
    assert data["logs"] == []
    assert data["total"] == 0

def test_get_logs_filtered(client, mock_mongodb):
    mock_doc = {
        "_id": ObjectId("66b8a12366b8a12366b8a123"),
        "timestamp": "2026-08-11T14:32:25Z",
        "interface": "wlp2s0",
        "source_ip": "192.168.1.25",
        "destination_ip": "142.250.195.14",
        "source_port": 52134,
        "destination_port": 443,
        "protocol": "TCP",
        "flow_duration": 10.42,
        "total_forward_packets": 125,
        "total_backward_packets": 98,
        "total_length_forward_packets": 18450,
        "total_length_backward_packets": 12320,
        "forward_packet_length_mean": 147.6,
        "backward_packet_length_mean": 125.7,
        "flow_bytes_per_second": 2950.3,
        "flow_packets_per_second": 21.4,
        "flow_iat_mean": 0.048,
        "forward_iat_mean": 0.052,
        "backward_iat_mean": 0.061,
        "forward_psh_flags": 12,
        "backward_psh_flags": 7,
        "forward_urg_flags": 0,
        "syn_flag_count": 20,
        "ack_flag_count": 95,
        "rst_flag_count": 5,
        "fin_flag_count": 5,
        "average_packet_size": 139.2,
        "active_mean": 8.2,
        "idle_mean": 2.2
    }
    
    # Mock find chain
    mock_mongodb.find.return_value.sort.return_value.skip.return_value.limit.return_value = [mock_doc]
    mock_mongodb.count_documents.return_value = 1

    response = client.get("/api/logs?protocol=TCP")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["logs"][0]["id"] == "66b8a12366b8a12366b8a123"
    assert data["logs"][0]["protocol"] == "TCP"

def test_get_log_by_id(client, mock_mongodb):
    mock_doc = {
        "_id": ObjectId("66b8a12366b8a12366b8a123"),
        "timestamp": "2026-08-11T14:32:25Z",
        "interface": "wlp2s0",
        "source_ip": "192.168.1.25",
        "destination_ip": "142.250.195.14",
        "source_port": 52134,
        "destination_port": 443,
        "protocol": "TCP",
        "flow_duration": 10.42,
        "total_forward_packets": 125,
        "total_backward_packets": 98,
        "total_length_forward_packets": 18450,
        "total_length_backward_packets": 12320,
        "forward_packet_length_mean": 147.6,
        "backward_packet_length_mean": 125.7,
        "flow_bytes_per_second": 2950.3,
        "flow_packets_per_second": 21.4,
        "flow_iat_mean": 0.048,
        "forward_iat_mean": 0.052,
        "backward_iat_mean": 0.061,
        "forward_psh_flags": 12,
        "backward_psh_flags": 7,
        "forward_urg_flags": 0,
        "syn_flag_count": 20,
        "ack_flag_count": 95,
        "rst_flag_count": 5,
        "fin_flag_count": 5,
        "average_packet_size": 139.2,
        "active_mean": 8.2,
        "idle_mean": 2.2
    }
    
    mock_mongodb.find_one.return_value = mock_doc

    # Fetch existing
    response = client.get("/api/logs/66b8a12366b8a12366b8a123")
    assert response.status_code == 200
    assert response.json()["id"] == "66b8a12366b8a12366b8a123"

    # Fetch non-existent
    mock_mongodb.find_one.return_value = None
    response = client.get("/api/logs/66b8a12366b8a12366b8a124")
    assert response.status_code == 404
