# PulseOps

A cloud-native DevOps platform, built day by day with AI assistance.

## Stack

- **App:** Python FastAPI with `/health` and `/metrics` endpoints and structured JSON logs
- **Container:** slim, non-root Docker image, Docker Compose for the local stack
- **CI/CD:** GitHub Actions — lint, tests, build, scan, push to GHCR
- **Infrastructure:** Terraform against LocalStack for the local demo, AWS-ready through variables
- **Observability:** Prometheus scraping the API, Grafana provisioned dashboards and alerts

## Progress

- [x] Day 1 — FastAPI app, Dockerfile, Compose, tests (3 passing)
- [x] Step 2 — Structured JSON logging with request IDs, GitHub Actions CI (6 tests passing)
- [x] Step 3 — CD pipeline to GHCR
- [x] Step 4 — Terraform with LocalStack
- [x] Step 5 — Prometheus + Grafana monitoring
- [ ] Step 6 — Docs, architecture diagram, final verification

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest

docker compose up --build -d
curl localhost:8000/health
curl localhost:8000/metrics
```
