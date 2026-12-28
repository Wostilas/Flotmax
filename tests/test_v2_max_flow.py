from fastapi.testclient import TestClient

from main_fastapi import app

client = TestClient(app)


def test_versioned_max_flow_uses_legacy_algorithm_contract():
    response = client.post("/api/v1/optimization/solve", json={
        "problem_type": "max_flow", "problem_version": "1.0",
        "data": {"graph": [[0, 7], [0, 0]], "nodes": ["s", "t"], "source": "s", "sink": "t"},
    })
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "OPTIMAL"
    assert body["solution"]["max_flow"] == 7
    assert body["solver"]["name"] == "edmonds_karp"
