# Load Testing Strategy
- Tooling: k6 + Locust for API and model endpoints.
- Targets:
  - 2k RPS on `/api/v1/intelligence/genome`
  - p95 latency < 250ms with warm cache
  - batch retraining completion < 40 minutes for 10M rows
- Scenarios:
  - burst seasonal spike
  - uneven corridor concentration
  - cache cold-start
