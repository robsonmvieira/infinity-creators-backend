from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.content.application.dtos import ContentRequestDTO
from app.modules.content.infra.repositories.content_request_repository import (
    ContentRequestRepository,
)


class GetContentRequestUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = ContentRequestRepository(db)

    async def execute(self, request_id: UUID, user_id: UUID) -> ContentRequestDTO:
        content_request = await self.repository.find_by_request_id_and_user(
            request_id, user_id
        )
        if not content_request:
            raise ValueError("Content request nao encontrado")

        return ContentRequestDTO(
            id=content_request.id,
            request_id=content_request.request_id,
            status=content_request.status,
            results=content_request.results,
            meta=content_request.meta,
            error_message=content_request.error_message,
            created_at=content_request.created_at,
            updated_at=content_request.updated_at,
        )
