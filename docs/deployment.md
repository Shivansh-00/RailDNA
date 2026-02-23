# Deployment Guide

## AWS (Recommended)
- API: ECS Fargate service behind ALB.
- Worker: ECS Fargate Celery worker service.
- DB: PostgreSQL on RDS (Multi-AZ).
- Cache/Broker: ElastiCache Redis.
- Frontend: Vercel or S3 + CloudFront.
- Metrics: Prometheus scrape `/metrics` + Grafana dashboards.
- Logs: structured JSON to CloudWatch / OpenSearch.

## Render + Vercel
- Deploy `backend/` API service.
- Deploy separate background worker service: `celery -A app.celery_app.worker.celery_app worker --loglevel=info`.
- Use managed Postgres + Redis.
- Deploy `frontend/` on Vercel with `NEXT_PUBLIC_API_URL`.

## Railway
- Provision PostgreSQL + Redis plugins.
- Deploy API, frontend, and worker as separate services.
- Add scheduled retraining job hitting `/api/v1/models/retrain/{model_name}` with admin JWT.
