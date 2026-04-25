from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.youtube.application.dtos import CreateYoutubeContentInput
from app.modules.youtube.domain.entities.youtube_content import YoutubeContent
from app.modules.youtube.infra.repositories.youtube_content_repository import (
    YoutubeContentRepository,
)


class CreateYoutubeContentUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = YoutubeContentRepository(db)

    async def execute(
        self, input_data: CreateYoutubeContentInput, user_id: UUID
    ) -> YoutubeContent:
        content = YoutubeContent(
            url=input_data.url.strip(),
            user_id=user_id,
            status="PENDING",
        )
        return await self.repository.create(content)
