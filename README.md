# RailDNA — AI-Powered Behavioral Railway Mobility Intelligence Engine

RailDNA is a production-grade, privacy-first mobility intelligence platform that models railway behavior at both individual and national scale. It builds personal travel genomes, predicts economic class mobility, and analyzes migration network evolution.

## Core Capabilities
- Personal Travel Genome Engine (clustering + explainability)
- Economic Mobility Trend Analyzer (time-series trend detection)
- Migration Graph Intelligence (network hubs, corridors, communities)
- National Mobility Dashboard (Next.js analytics command center)

## Backend Infrastructure Upgrades (v2)
- **PostgreSQL + SQLAlchemy + Alembic** with indexed domain schema (`users`, `travel_profiles`, `mobility_scores`, `feature_vectors`, `model_metadata`, `migration_graphs`, `api_request_logs`).
- **Async FastAPI architecture** with async DB sessions and fully async endpoints.
- **Celery + Redis job system** for genome computation, graph analytics, and model retraining with retry policies.
- **JWT auth + RBAC** (admin/user) with bcrypt password hashing and protected retrain/export endpoints.
- **Model Registry** (`models_registry/`) with versioned artifacts, metadata, and rollback targeting.
- **Explainability API** (`/api/v1/explain/{user_id}`) with cached feature contribution outputs.
- **Observability stack**: structured JSON logs, request IDs, latency middleware, `/metrics` endpoint (Prometheus-ready).
- **Standardized API envelope**:
  ```json
  {"status":"success","data":{},"meta":{},"error":null}
  ```

## API Surface
- `GET /api/v1/health`, `GET /api/v2/health`
- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`
- `GET /api/v1/explain/{user_id}`
- `POST /api/v1/jobs/genome/{user_id}`
- `POST /api/v1/jobs/graph/{snapshot_id}`
- `GET /api/v1/jobs/{task_id}`
- `POST /api/v1/models/retrain/{model_name}` (admin)
- `POST /api/v1/models/register` (admin)
- `POST /api/v1/privacy/delete/{user_id}`
- `GET /api/v1/privacy/export/{user_id}`
- `GET /metrics`

## Quickstart
1. `cp .env.example .env`
2. `docker compose up --build`
3. Apply DB migrations:
   - `cd backend && alembic upgrade head`
4. Generate synthetic data:
   - `python backend/scripts/generate_synthetic_data.py --records 1000000 --output data/bookings_1m.parquet`
5. Train:
   - `python backend/scripts/train_models.py --input data/bookings_1m.parquet`

## Deployment Targets
- AWS ECS + RDS + ElastiCache + CloudWatch/Prometheus
- Render (API) + Vercel (frontend)
- Railway full-stack deployment

See `docs/deployment.md` for rollout guidance.
