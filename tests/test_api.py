from fastapi.testclient import TestClient

from main_fastapi import app, ford_fulkerson

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["name"] == "Flotmax API"


def test_simple_max_flow():
    payload = {
        "graph": [[0, 5], [0, 0]],
        "nodes": ["s", "t"],
        "source": "s",
        "sink": "t",
    }
    response = client.post("/process_data/", json=payload)
    assert response.status_code == 200
    assert response.json()["max_flow"] == 5
    assert response.json()["flows"] == [[0, 5], [0, 0]]


def test_classic_edmonds_karp_graph():
    capacity = [
        [0, 16, 13, 0, 0, 0],
        [0, 0, 10, 12, 0, 0],
        [0, 4, 0, 0, 14, 0],
        [0, 0, 9, 0, 0, 20],
        [0, 0, 0, 7, 0, 4],
        [0, 0, 0, 0, 0, 0],
    ]
    max_flow, steps, _, flows = ford_fulkerson(capacity, 0, 5)
    assert max_flow == 23
    assert len(steps) >= 1
    assert all(value >= 0 for row in flows for value in row)


def test_reverse_residual_edge_can_reroute_flow():
    capacity = [
        [0, 1, 1, 0],
        [0, 0, 1, 1],
        [0, 0, 0, 1],
        [0, 0, 0, 0],
    ]
    max_flow, _, _, _ = ford_fulkerson(capacity, 0, 3)
    assert max_flow == 2


def test_opposite_original_arcs_return_non_negative_flow():
    capacity = [
        [0, 5],
        [3, 0],
    ]
    max_flow, _, _, flows = ford_fulkerson(capacity, 0, 1)
    assert max_flow == 5
    assert all(value >= 0 for row in flows for value in row)


def test_rejects_non_square_matrix():
    payload = {
        "graph": [[0, 1], [0]],
        "nodes": ["s", "t"],
        "source": "s",
        "sink": "t",
    }
    response = client.post("/process_data/", json=payload)
    assert response.status_code == 422


def test_rejects_negative_capacity():
    payload = {
        "graph": [[0, -1], [0, 0]],
        "nodes": ["s", "t"],
        "source": "s",
        "sink": "t",
    }
    response = client.post("/process_data/", json=payload)
    assert response.status_code == 422


def test_rejects_same_source_and_sink():
    payload = {
        "graph": [[0, 1], [0, 0]],
        "nodes": ["s", "t"],
        "source": "s",
        "sink": "s",
    }
    response = client.post("/process_data/", json=payload)
    assert response.status_code == 422


def test_rejects_duplicate_node_names():
    payload = {
        "graph": [[0, 1], [0, 0]],
        "nodes": ["s", "s"],
        "source": "s",
        "sink": "s",
    }
    response = client.post("/process_data/", json=payload)
    assert response.status_code == 422
