import fakeredis
import pytest
from fastapi.testclient import TestClient

from app.main import app, get_redis


@pytest.fixture
def client():
    # On remplace le vrai Redis par un Redis en mémoire : les tests ne dépendent d'aucun service.
    fake = fakeredis.FakeRedis(decode_responses=True)
    app.dependency_overrides[get_redis] = lambda: fake
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").json() == {"status": "KO"}


def test_ready_when_redis_up(client):
    assert client.get("/ready").status_code == 200


def test_ready_returns_503_when_redis_down():
    server = fakeredis.FakeServer()
    server.connected = False  # simule un Redis injoignable
    app.dependency_overrides[get_redis] = lambda: fakeredis.FakeRedis(server=server)
    try:
        assert TestClient(app).get("/ready").status_code == 503
    finally:
        app.dependency_overrides.clear()


def test_create_list_and_get_task(client):
    created = client.post("/tasks", json={"title": "Préparer l'entretien"})
    assert created.status_code == 201
    task_id = created.json()["id"]

    assert len(client.get("/tasks").json()) == 1
    assert client.get(f"/tasks/{task_id}").json()["title"] == "Préparer l'entretien"


def test_complete_and_delete_task(client):
    task_id = client.post("/tasks", json={"title": "Pousser sur GitHub"}).json()["id"]

    assert client.patch(f"/tasks/{task_id}/done").json()["done"] is True
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_empty_title_is_rejected(client):
    assert client.post("/tasks", json={"title": ""}).status_code == 422


def test_metrics_endpoint_exposes_prometheus_format(client):
    client.post("/tasks", json={"title": "Mesurer"})
    body = client.get("/metrics").text
    assert "taskflow_tasks_created_total" in body
    assert "http_requests_total" in body
