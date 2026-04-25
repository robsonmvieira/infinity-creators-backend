from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.content.domain.entities.content_request import ContentRequest


class ContentRequestRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, content_request: ContentRequest) -> ContentRequest:
        self.db.add(content_request)
        await self.db.commit()
        await self.db.refresh(content_request)
        return content_request

    async def find_by_request_id(self, request_id: UUID) -> ContentRequest | None:
        result = await self.db.execute(
            select(ContentRequest).where(ContentRequest.request_id == request_id)
        )
        return result.scalar_one_or_none()

    async def find_by_request_id_and_user(
        self, request_id: UUID, user_id: UUID
    ) -> ContentRequest | None:
        result = await self.db.execute(
            select(ContentRequest).where(
                ContentRequest.request_id == request_id,
                ContentRequest.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def update(self, content_request: ContentRequest) -> ContentRequest:
        await self.db.commit()
        await self.db.refresh(content_request)
        return content_request
