from __future__ import annotations

import json
import logging
import time
import uuid

from fastapi import Request
from prometheus_client import Counter, Histogram
from starlette.middleware.base import BaseHTTPMiddleware

REQUEST_COUNT = Counter("raildna_http_requests_total", "Total HTTP requests", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("raildna_http_request_latency_seconds", "Request latency", ["method", "path"])

logger = logging.getLogger("raildna")
logging.basicConfig(level=logging.INFO)


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
        request.state.request_id = request_id
        start = time.perf_counter()
        try:
            response = await call_next(request)
            status_code = response.status_code
            return response
        finally:
            duration = time.perf_counter() - start
            path = request.url.path
            REQUEST_COUNT.labels(request.method, path, str(locals().get("status_code", 500))).inc()
            REQUEST_LATENCY.labels(request.method, path).observe(duration)
            logger.info(
                json.dumps(
                    {
                        "request_id": request_id,
                        "method": request.method,
                        "path": path,
                        "duration_ms": round(duration * 1000, 2),
                        "status_code": locals().get("status_code", 500),
                    }
                )
            )
