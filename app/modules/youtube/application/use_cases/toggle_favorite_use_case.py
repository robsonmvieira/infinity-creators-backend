from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.youtube.infra.repositories.youtube_content_repository import (
    YoutubeContentRepository,
)


class ToggleFavoriteUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = YoutubeContentRepository(db)

    async def execute(self, content_id: UUID, user_id: UUID) -> bool:
        content = await self.repository.find_by_id_and_user(content_id, user_id)
        if not content:
            raise ValueError("Conteudo nao encontrado")

        content.is_favorite = not content.is_favorite
        await self.repository.update(content)
        return content.is_favorite
