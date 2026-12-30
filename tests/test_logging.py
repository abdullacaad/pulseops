import json
import logging

from fastapi.testclient import TestClient

from app.logging_config import JsonFormatter
from app.main import app

client = TestClient(app)


def test_request_id_is_reused():
    r = client.get("/health", headers={"X-Request-ID": "abc-123"})
    assert r.headers["X-Request-ID"] == "abc-123"


def test_unsafe_request_id_is_replaced():
    r = client.get("/health", headers={"X-Request-ID": "bad id!"})
    assert len(r.headers["X-Request-ID"]) == 32


def test_formatter_outputs_json():
    record = logging.LogRecord("t", logging.INFO, __file__, 1, "hello", None, None)
    record.status = 200
    entry = json.loads(JsonFormatter().format(record))
    assert entry["message"] == "hello"
    assert entry["status"] == 200
    assert entry["request_id"] == "-"
