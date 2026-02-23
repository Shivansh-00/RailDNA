# RailDNA System Architecture

## Services
1. **gateway-api** (FastAPI): request routing, auth checks, API contracts.
2. **feature-service**: booking event normalization, engineered mobility vectors.
3. **ml-service**: clustering, sequence models, explainability artifacts.
4. **graph-service**: network centrality, community detection, evolution metrics.
5. **privacy-service**: irreversible user hashing, aggregation thresholds.

## Data Flows
- Raw booking events -> feature vectors -> clustering + forecasting -> graph snapshots.
- Batch training nightly; online scoring every API request with Redis cache.

## Scale Envelope
- 10M users, 100M monthly booking records, 5-year history.
- Horizontal API autoscaling, asynchronous retraining, and partitioned graph storage.
