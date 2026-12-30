import logging
import os
import re
import time
import uuid

from fastapi import FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from app.logging_config import request_id_var, setup_logging

setup_logging()
log = logging.getLogger("pulseops")
REQUEST_ID_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,64}")

VERSION = os.getenv("APP_VERSION", "0.1.0")

REQUESTS = Counter("http_requests_total", "HTTP requests", ["method", "path", "status"])
LATENCY = Histogram(
    "http_request_duration_seconds", "Request latency", ["method", "path"]
)

app = FastAPI(title="PulseOps", version=VERSION)


@app.middleware("http")
async def record_metrics(request: Request, call_next):
    incoming = request.headers.get("x-request-id", "")
    # Reuse a caller's ID only if it is short and safe to log
    request_id = (
        incoming if REQUEST_ID_PATTERN.fullmatch(incoming) else uuid.uuid4().hex
    )
    token = request_id_var.set(request_id)
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception:
        log.exception("unhandled error")
        raise
    finally:
        # Route template, not raw URL, keeps label cardinality bounded
        route = request.scope.get("route")
        path = getattr(route, "path", "unmatched")
        REQUESTS.labels(request.method, path, str(status)).inc()
        duration = time.perf_counter() - start
        LATENCY.labels(request.method, path).observe(duration)
        log.info(
            "request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": status,
                "duration_ms": round(duration * 1000, 2),
            },
        )
        request_id_var.reset(token)


@app.get("/")
def root():
    return {"service": "pulseops", "version": VERSION}


@app.get("/health")
def health():
    return {"status": "ok", "version": VERSION}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
