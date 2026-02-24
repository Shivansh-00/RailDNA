from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from celery.result import AsyncResult
from app.celery_app.worker import celery_app, compute_genome_task, graph_analytics_task, retrain_model_task
from app.db.session import get_db_session
from app.dependencies.auth import get_current_user, require_admin
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.common import APIResponse
from app.schemas.train import TrainStatus, TrainDetailResponse, StationStop
from app.services.auth_service import create_token_pair, hash_password, verify_password
from app.services.cache import cache_response
from app.services.delay_prediction import DelayPredictionService
from app.services.explainability_service import explain_user
from app.services.live_train_service import LiveTrainService
from app.services.model_registry import ModelRegistryService
from app.services.privacy import deletion_tombstone, export_user_data

router = APIRouter(prefix="/api/v1", tags=["v1"])


@router.get("/health")
async def health() -> APIResponse[dict]:
    return APIResponse(data={"service": "Where is My Train", "status": "ok"}, meta={"version": "v1"})


@router.post("/auth/register")
async def register(payload: RegisterRequest, session: AsyncSession = Depends(get_db_session)) -> APIResponse[dict]:
    repo = UserRepository(session)
    existing = await repo.get_by_email(payload.email)
    if existing:
        raise HTTPException(status_code=409, detail="Email already exists")
    user = await repo.create(email=payload.email, hashed_password=hash_password(payload.password))
    return APIResponse(data={"id": user.id, "email": user.email, "role": user.role})


@router.post("/auth/login", response_model=APIResponse[TokenResponse])
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_db_session)) -> APIResponse[dict]:
    repo = UserRepository(session)
    user = await repo.get_by_email(payload.email)
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    tokens = create_token_pair(str(user.id), user.role)
    return APIResponse(data={**tokens, "token_type": "bearer"})


@router.get("/explain/{user_id}")
@cache_response(ttl=300)
async def explain(user_id: str, _: dict = Depends(get_current_user)) -> dict:
    return APIResponse(data=explain_user(user_id)).model_dump()


@router.post("/jobs/genome/{user_id}")
async def queue_genome_job(user_id: str, _: dict = Depends(get_current_user)) -> APIResponse[dict]:
    task = compute_genome_task.delay(user_id)
    return APIResponse(data={"task_id": task.id, "state": task.state})


@router.post("/jobs/graph/{snapshot_id}")
async def queue_graph_job(snapshot_id: str, _: dict = Depends(get_current_user)) -> APIResponse[dict]:
    task = graph_analytics_task.delay(snapshot_id)
    return APIResponse(data={"task_id": task.id, "state": task.state})


@router.post("/models/retrain/{model_name}")
async def retrain_model(model_name: str, _: dict = Depends(require_admin)) -> APIResponse[dict]:
    task = retrain_model_task.delay(model_name)
    return APIResponse(data={"task_id": task.id, "state": task.state})


@router.get("/jobs/{task_id}")
async def get_task_status(task_id: str, _: dict = Depends(get_current_user)) -> APIResponse[dict]:
    result = AsyncResult(task_id, app=celery_app)
    return APIResponse(data={"task_id": task_id, "state": result.state, "result": result.result if result.ready() else None})


@router.post("/models/register")
async def register_model(background_tasks: BackgroundTasks, model_name: str, version: str, _: dict = Depends(require_admin)) -> APIResponse[dict]:
    registry = ModelRegistryService()

    def _register() -> None:
        registry.register(model_name=model_name, version=version, artifact_bytes=b"mock-model-bytes", metadata={"accuracy": 0.91, "hyperparameters": {"n_clusters": 5}})

    background_tasks.add_task(_register)
    return APIResponse(data={"queued": True, "model_name": model_name, "version": version})


@router.post("/privacy/delete/{user_id}")
async def gdpr_delete(user_id: str, _: dict = Depends(get_current_user)) -> APIResponse[dict]:
    return APIResponse(data=deletion_tombstone(user_id))


@router.get("/privacy/export/{user_id}")
async def gdpr_export(user_id: str, _: dict = Depends(get_current_user)) -> APIResponse[dict]:
    return APIResponse(data=export_user_data(user_id))


# ─── Live Train Tracking Endpoints ────────────────────────────────────
_train_service = LiveTrainService()
_delay_service = DelayPredictionService()


@router.get("/trains/live/{train_number}")
async def get_train_status(train_number: str, date: str | None = None) -> APIResponse[dict]:
    """Get real-time status of a train."""
    status = await _train_service.get_live_status(train_number, date)
    return APIResponse(data=status.model_dump(), meta={"provider": status.source_provider})


@router.get("/trains/search")
async def search_trains(
    from_station: str = Query(..., description="Source station code e.g. NDLS"),
    to_station: str = Query(..., description="Destination station code e.g. HWH"),
    date: str | None = Query(None, description="Date in YYYY-MM-DD format"),
) -> APIResponse[list]:
    """Search trains between two stations."""
    results = await _train_service.search_trains(from_station, to_station, date)
    return APIResponse(data=results, meta={"count": len(results)})


@router.get("/trains/route/{train_number}")
async def get_train_route(train_number: str) -> APIResponse[list]:
    """Get the full route of a train with scheduled/actual timings."""
    route = await _train_service.get_route(train_number)
    return APIResponse(data=[s.model_dump() for s in route])


@router.get("/trains/station/{station_code}")
async def get_station_board(station_code: str) -> APIResponse[list]:
    """Get arrivals/departures board for a station."""
    board = await _train_service.get_station_board(station_code)
    return APIResponse(data=board, meta={"station": station_code})


@router.get("/trains/popular")
async def get_popular_trains() -> APIResponse[list]:
    """Get live status of popular Indian trains."""
    trains = await _train_service.get_popular_trains()
    return APIResponse(data=[t.model_dump() for t in trains], meta={"count": len(trains)})


@router.get("/trains/detail/{train_number}")
async def get_train_detail(train_number: str) -> APIResponse[dict]:
    """Get full train detail: status + route + delay prediction."""
    status = await _train_service.get_live_status(train_number)
    route = await _train_service.get_route(train_number)
    prediction = _delay_service.predict(train_number, status.delay_minutes)
    return APIResponse(
        data=TrainDetailResponse(
            status=status,
            route=route,
            delay_prediction=prediction,
        ).model_dump()
    )


@router.get("/trains/provider/health")
async def provider_health() -> APIResponse[dict]:
    """Check the health of the active data provider."""
    health_info = await _train_service.provider_health()
    return APIResponse(data=health_info)
