from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_metrics():
    client.get("/health")
    r = client.get("/metrics")
    assert r.status_code == 200
    assert 'http_requests_total{method="GET",path="/health",status="200"}' in r.text


def test_unknown_paths_share_one_label():
    client.get("/nope/123")
    body = client.get("/metrics").text
    assert 'path="unmatched"' in body
    assert "/nope/123" not in body
