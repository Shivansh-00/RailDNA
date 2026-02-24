from fastapi import APIRouter

from app.schemas.common import APIResponse

router = APIRouter(prefix="/api/v2", tags=["v2"])


@router.get("/health")
async def health_v2() -> APIResponse[dict]:
    return APIResponse(
        data={
            "service": "RailLive",
            "status": "ok",
            "features": [
                "live-tracking",
                "websocket-streams",
                "delay-prediction",
                "provider-abstraction",
                "async-jobs",
                "model-registry",
                "rbac",
            ],
        },
        meta={"version": "v2"},
    )
