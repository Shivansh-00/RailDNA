from celery import Celery

from app.core.config import get_settings

settings = get_settings()
celery_app = Celery("raildna", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(task_track_started=True, task_serializer="json", result_serializer="json", accept_content=["json"])


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10, soft_time_limit=120)
def compute_genome_task(self, user_id: str):
    try:
        return {"user_id": user_id, "status": "completed", "archetype": "Class-Upgrader"}
    except Exception as exc:  # noqa: BLE001
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=15, soft_time_limit=300)
def graph_analytics_task(self, snapshot_id: str):
    try:
        return {"snapshot_id": snapshot_id, "status": "completed", "hubs": ["Delhi", "Mumbai"]}
    except Exception as exc:  # noqa: BLE001
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=2, default_retry_delay=60, soft_time_limit=1800)
def retrain_model_task(self, model_name: str):
    try:
        return {"model_name": model_name, "status": "completed", "version": "v-next"}
    except Exception as exc:  # noqa: BLE001
        raise self.retry(exc=exc)
