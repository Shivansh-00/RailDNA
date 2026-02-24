from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.api.v1.routes import router as v1_router
from app.api.v2.routes import router as v2_router
from app.api.ws import router as ws_router
from app.middleware.observability import ObservabilityMiddleware
from app.schemas.common import APIResponse

app = FastAPI(
    title="Where is My Train – Live Indian Railways Tracking",
    version="2.0.0",
    description="Track any Indian Railway train in real-time. Live status, delays, route, and platform info.",
)

# CORS – allow frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(ObservabilityMiddleware)
app.include_router(v1_router)
app.include_router(v2_router)
app.include_router(ws_router)


@app.exception_handler(Exception)
async def global_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    payload = APIResponse(status="error", data=None, meta={}, error=str(exc)).model_dump()
    return JSONResponse(status_code=500, content=payload)


@app.get("/metrics")
async def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
