from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.youtube.application.services.file_upload_service import (
    FileUploadService,
)
from app.modules.youtube.infra.repositories.youtube_content_repository import (
    YoutubeContentRepository,
)


class DeleteYoutubeContentUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = YoutubeContentRepository(db)

    async def execute(self, content_id: UUID, user_id: UUID) -> None:
        content = await self.repository.find_by_id_and_user(content_id, user_id)
        if not content:
            raise ValueError("Conteudo nao encontrado")

        if content.pdf_key:
            try:
                FileUploadService().delete_object(content.pdf_key)
            except Exception:
                pass

        await self.repository.delete(content)
