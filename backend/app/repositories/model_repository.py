from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ModelMetadata


class ModelMetadataRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, payload: dict) -> ModelMetadata:
        record = ModelMetadata(**payload)
        self.session.add(record)
        await self.session.commit()
        await self.session.refresh(record)
        return record

    async def list_models(self, model_name: str | None = None) -> list[ModelMetadata]:
        query = select(ModelMetadata)
        if model_name:
            query = query.where(ModelMetadata.model_name == model_name)
        result = await self.session.execute(query.order_by(ModelMetadata.created_at.desc()))
        return list(result.scalars().all())

    async def activate_version(self, model_name: str, version: str) -> None:
        await self.session.execute(update(ModelMetadata).where(ModelMetadata.model_name == model_name).values(is_active=False))
        await self.session.execute(
            update(ModelMetadata)
            .where(ModelMetadata.model_name == model_name, ModelMetadata.version == version)
            .values(is_active=True)
        )
        await self.session.commit()
