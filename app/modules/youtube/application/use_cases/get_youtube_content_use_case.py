from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.youtube.application.dtos import YoutubeContentDTO
from app.modules.youtube.infra.repositories.youtube_content_repository import (
    YoutubeContentRepository,
)


class GetYoutubeContentUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = YoutubeContentRepository(db)

    async def execute(self, content_id: UUID, user_id: UUID) -> YoutubeContentDTO:
        content = await self.repository.find_by_id_and_user(content_id, user_id)
        if not content:
            raise ValueError("Conteudo nao encontrado")

        return YoutubeContentDTO(
            id=content.id,
            url=content.url,
            video_id=content.video_id,
            title=content.title,
            duration=content.duration,
            thumbnail_url=content.thumbnail_url,
            channel_name=content.channel_name,
            transcription=content.transcription,
            transcription_language=content.transcription_language,
            summary=content.summary,
            comment_insights=content.comment_insights,
            file_url=content.file_url,
            is_favorite=content.is_favorite,
            status=content.status,
            error_message=content.error_message,
            created_at=content.created_at,
            updated_at=content.updated_at,
        )
