"""Generic repository helpers."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.db.base import Base


class BaseRepository[ModelT: Base]:
    model: type[ModelT]

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def get_by_id(self, entity_id: int) -> ModelT | None:
        async with self._session_factory() as session:
            return await session.get(self.model, entity_id)

    async def list_paginated(self, page: int, page_size: int) -> tuple[list[ModelT], int]:
        offset = (page - 1) * page_size
        async with self._session_factory() as session:
            total = await session.scalar(select(func.count()).select_from(self.model)) or 0
            result = await session.execute(
                select(self.model).order_by(self.model.id).offset(offset).limit(page_size)
            )
            return list(result.scalars().all()), total

    async def add(self, entity: ModelT) -> ModelT:
        async with self._session_factory() as session:
            session.add(entity)
            await session.commit()
            await session.refresh(entity)
            return entity

    async def save(self, entity: ModelT) -> ModelT:
        async with self._session_factory() as session:
            merged = await session.merge(entity)
            await session.commit()
            await session.refresh(merged)
            return merged

    async def delete(self, entity: ModelT) -> None:
        async with self._session_factory() as session:
            merged = await session.merge(entity)
            await session.delete(merged)
            await session.commit()

    async def count(self) -> int:
        async with self._session_factory() as session:
            return await session.scalar(select(func.count()).select_from(self.model)) or 0
