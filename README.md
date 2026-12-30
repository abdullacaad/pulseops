# PulseOps

A small cloud-native DevOps platform: a FastAPI service with structured logging, container packaging, CI/CD, infrastructure as code and monitoring.

## Architecture

```mermaid
flowchart LR
    dev[Developer] -->|push to main| repo[GitHub repository]
    repo --> ci["CI: lint, test, Docker smoke test"]
    ci -->|passes| cd[CD]
    cd --> ghcr[("GHCR image")]

    subgraph compose[Docker Compose]
        api["FastAPI API :8000"]
        prom["Prometheus :9090"]
        graf["Grafana :3000"]
        prom -->|scrapes /metrics| api
        graf -->|queries| prom
    end

    client[Client] -->|HTTP| api
    api -->|JSON logs| out[stdout]

    tf[Terraform] --> target["LocalStack or AWS: S3, CloudWatch Logs, SSM, IAM"]
```

Terraform provisions supporting AWS resources. It does not deploy the API.

## Stack

| Area | Tools |
|---|---|
| Application | Python 3.12, FastAPI, Uvicorn |
| Observability | prometheus-client, Prometheus, Grafana, JSON logs |
| Quality | pytest (6 tests), Ruff |
| Containers | Docker (non-root), Docker Compose |
| CI/CD | GitHub Actions, GitHub Container Registry |
| Infrastructure | Terraform, LocalStack, AWS |

## Repository structure

```
pulseops/
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── logging_config.py
├── tests/
│   ├── test_app.py
│   └── test_logging.py
├── .github/workflows/
│   ├── ci.yml
│   └── cd.yml
├── monitoring/
│   ├── prometheus/{prometheus.yml,alerts.yml}
│   └── grafana/{provisioning,dashboards}/
├── terraform/
│   ├── {main,variables,outputs,providers}.tf
│   ├── envs/{local,aws}.tfvars
│   └── localstack.compose.yml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Run locally

### Tests

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
python -m pytest
```

### Full stack

```bash
docker compose up --build -d
curl -i http://localhost:8000/health
curl http://localhost:8000/metrics
docker compose logs api
```

| Service | Address |
|---|---|
| API | http://localhost:8000 |
| Prometheus | http://127.0.0.1:9090 |
| Grafana | http://127.0.0.1:3000 |

Grafana login is `admin` / `pulseops-dev`. To use another password, set `GRAFANA_ADMIN_PASSWORD` before the first start. The dashboard is in the `PulseOps` folder.

Stop the stack with `docker compose down`.

## API and observability

- `GET /health` returns status and version.
- `GET /metrics` exposes request counts and latency in Prometheus format.
- Logs are JSON lines. Each response carries `X-Request-ID`; a safe incoming value is reused.
- The `PulseOpsApiDown` alert fires when the API cannot be scraped for 1 minute. It is visible in Prometheus; no notification channel is configured.

To test the alert, run `docker compose stop api`, check http://127.0.0.1:9090/alerts after about 2 minutes, then run `docker compose start api`.

## CI/CD

- **CI** runs on pull requests and pushes to `main`: Ruff lint and format check, pytest, Docker build and a `/health` smoke test.
- **CD** runs only after CI passes on a push to `main`. It publishes to GHCR with a `sha-<7 characters>` tag, plus `latest` if the commit is still the tip of `main`.
- CD uses the built-in `GITHUB_TOKEN`. New GHCR packages are private by default.

```bash
docker pull ghcr.io/abdullacaad/pulseops:latest   # lowercase names
```

## Terraform

Creates a versioned S3 bucket with public access blocked, a CloudWatch log group, an SSM parameter and a least-privilege IAM policy.

### LocalStack demo

LocalStack requires an account and an auth token. Its free Hobby plan is for non-commercial use.

```bash
cd terraform
export LOCALSTACK_AUTH_TOKEN=<your-token>
docker compose -f localstack.compose.yml up -d
terraform init
terraform apply -var-file=envs/local.tfvars
terraform destroy -var-file=envs/local.tfvars
docker compose -f localstack.compose.yml down
```

### AWS

Set a globally unique `bucket_suffix` in `envs/aws.tfvars` and configure AWS credentials. Real resources can incur charges.

```bash
terraform init
terraform workspace new aws
terraform plan -var-file=envs/aws.tfvars
terraform apply -var-file=envs/aws.tfvars
```

## Project status

| Step | Scope | Status |
|---|---|---|
| 1 | FastAPI app, Docker, Compose, tests | Complete |
| 2 | JSON logging, request IDs, CI | Complete |
| 3 | CD to GHCR | Complete |
| 4 | Terraform for LocalStack and AWS | Complete |
| 5 | Prometheus, Grafana, alert rule | Complete |
| 6 | Documentation | Complete |

## Verification checklist

- [ ] Ruff checks pass and all 6 tests pass
- [ ] `docker compose ps` shows the API as healthy
- [ ] `/health` returns `ok` and `/metrics` returns data
- [ ] Prometheus target `pulseops-api` is UP
- [ ] Grafana dashboard shows data
- [ ] Alert fires when the API is stopped
- [ ] CI and CD workflows are green on GitHub
- [ ] Image can be pulled from GHCR
- [ ] Terraform apply and destroy succeed on LocalStack
