# Appointy URL Shortener (Phase 1: Modular Monolith)

## Setup

1. Create venv and install deps:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Run the app:
```bash
uvicorn app.main:app --reload
```

- Database: set `DATABASE_URL` (e.g., Neon Postgres) or defaults to local SQLite `app.db`.

## Modules
- auth: registration, login, JWT
- link_manager: CRUD for links
- redirector: fast redirect + background analytics
- analytics: record clicks and expose metrics

## Observability
- Metrics are exposed at `/metrics` using `prometheus-fastapi-instrumentator`.
- To run Prometheus and Grafana locally:

1) Create `prometheus.yml` (already provided) with target `host.docker.internal:8000`.
2) Start services:
```bash
docker-compose up -d
```
3) Access:
- FastAPI: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (login `admin` / `admin`)

In Grafana, add Prometheus as a data source at `http://prometheus:9090` and create dashboards using the `http_requests_total` and related metrics.
