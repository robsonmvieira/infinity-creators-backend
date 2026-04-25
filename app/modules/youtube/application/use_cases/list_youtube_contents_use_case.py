from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.youtube.application.dtos import YoutubeContentListItemDTO
from app.modules.youtube.infra.repositories.youtube_content_repository import (
    YoutubeContentRepository,
)


class ListYoutubeContentsUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = YoutubeContentRepository(db)

    async def execute(
        self, user_id: UUID, skip: int = 0, limit: int = 20
    ) -> tuple[list[YoutubeContentListItemDTO], int]:
        items = await self.repository.list_by_user(user_id, skip, limit)
        total = await self.repository.count_by_user(user_id)

        dtos = [
            YoutubeContentListItemDTO(
                id=item.id,
                url=item.url,
                title=item.title,
                thumbnail_url=item.thumbnail_url,
                channel_name=item.channel_name,
                is_favorite=item.is_favorite,
                status=item.status,
                created_at=item.created_at,
            )
            for item in items
        ]
        return dtos, total
