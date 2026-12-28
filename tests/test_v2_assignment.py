from fastapi.testclient import TestClient

from main_fastapi import app

client = TestClient(app)


def test_assignment_balances_items_and_package_volume():
    response = client.post("/api/v1/optimization/solve", json={
        "problem_type": "assignment", "problem_version": "1.0",
        "data": {
            "items": [{"id": "o1", "quantity": 3}, {"id": "o2", "quantity": 1}, {"id": "o3", "quantity": 2}],
            "resources": [{"id": "r1", "capacity": 3}, {"id": "r2", "capacity": 3}],
        },
        "objectives": {"primary": {"type": "weighted_sum", "weights": {"items": 0.5, "packages": 0.5}}},
    })
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] in {"OPTIMAL", "FEASIBLE"}
    assert body["metrics"]["assigned_items"] == 3
    assert body["metrics"]["assigned_packages"] == 6


def test_assignment_keeps_item_indivisible_and_respects_capacity():
    response = client.post("/api/v1/optimization/solve", json={
        "problem_type": "assignment", "problem_version": "1.0",
        "data": {
            "items": [{"id": "large", "quantity": 5}],
            "resources": [{"id": "small-a", "capacity": 3}, {"id": "small-b", "capacity": 3}],
        },
    })
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["solution"]["assignments"] == []
    assert body["solution"]["unassigned_items"] == ["large"]


def test_assignment_rejects_unknown_data_fields():
    response = client.post("/api/v1/optimization/solve", json={
        "problem_type": "assignment", "problem_version": "1.0",
        "data": {"items": [], "resources": [], "mystery": True},
    })
    assert response.status_code == 422


def test_unknown_problem_is_rejected():
    response = client.post("/api/v1/optimization/solve", json={
        "problem_type": "unknown", "problem_version": "1.0", "data": {},
    })
    assert response.status_code == 422


def test_v2_api_rejects_missing_key_in_production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("FLOTMAX_API_KEY", raising=False)
    response = client.post("/api/v1/optimization/solve", json={
        "problem_type": "assignment", "problem_version": "1.0",
        "data": {"items": [], "resources": []},
    })
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "AUTH_NOT_CONFIGURED"


def test_v2_api_requires_configured_service_key(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("FLOTMAX_API_KEY", "test-secret-key")
    payload = {
        "problem_type": "assignment", "problem_version": "1.0",
        "data": {"items": [], "resources": []},
    }
    assert client.post("/api/v1/optimization/solve", json=payload).status_code == 401
    response = client.post("/api/v1/optimization/solve", json=payload, headers={"X-API-Key": "test-secret-key"})
    assert response.status_code == 200, response.text
