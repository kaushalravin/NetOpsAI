def test_get_current_stats(client, mock_mongodb):
    # Mock aggregate and distinct returns
    mock_mongodb.count_documents.return_value = 1
    mock_mongodb.distinct.side_effect = [["192.168.1.25"], ["142.250.195.14"]]
    mock_mongodb.aggregate.return_value = [
        {
            "_id": "TCP",
            "count": 1,
            "total_forward_packets": 125,
            "total_backward_packets": 98,
            "total_length_forward_packets": 18450,
            "total_length_backward_packets": 12320
        }
    ]

    response = client.get("/api/stats/current")
    assert response.status_code == 200
    data = response.json()
    assert data["packets_per_second"] > 0
    assert data["tcp_packets"] == 223
    assert data["unique_source_ips"] == 1

def test_get_traffic_history(client, mock_mongodb):
    mock_mongodb.aggregate.return_value = [
        {
            "timestamp": "2026-08-11T14:32:25Z",
            "total_pkts": 223,
            "total_bytes": 30770
        }
    ]

    response = client.get("/api/stats/traffic?duration=1h")
    assert response.status_code == 200
    data = response.json()
    assert data["duration"] == "1h"
    assert len(data["data"]) > 0

def test_get_protocol_distribution(client, mock_mongodb):
    mock_mongodb.count_documents.return_value = 2
    mock_mongodb.aggregate.return_value = [
        {"_id": "TCP", "count": 1},
        {"_id": "UDP", "count": 1}
    ]

    response = client.get("/api/stats/protocols")
    assert response.status_code == 200
    data = response.json()
    assert data["TCP"] == 50.0
    assert data["UDP"] == 50.0
    assert data["ICMP"] == 0.0

def test_get_top_sources(client, mock_mongodb):
    mock_mongodb.aggregate.return_value = [
        {"ip": "192.168.1.25", "packet_count": 223, "bytes": 30770}
    ]

    response = client.get("/api/stats/top-sources?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data["sources"]) == 1
    assert data["sources"][0]["ip"] == "192.168.1.25"
