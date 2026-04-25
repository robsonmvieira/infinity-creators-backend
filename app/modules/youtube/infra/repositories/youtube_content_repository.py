from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.youtube.domain.entities.youtube_content import YoutubeContent


class YoutubeContentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, content: YoutubeContent) -> YoutubeContent:
        self.db.add(content)
        await self.db.commit()
        await self.db.refresh(content)
        return content

    async def find_by_id(self, content_id: UUID) -> YoutubeContent | None:
        result = await self.db.execute(
            select(YoutubeContent).where(YoutubeContent.id == content_id)
        )
        return result.scalar_one_or_none()

    async def find_by_id_and_user(
        self, content_id: UUID, user_id: UUID
    ) -> YoutubeContent | None:
        result = await self.db.execute(
            select(YoutubeContent).where(
                YoutubeContent.id == content_id,
                YoutubeContent.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_user(
        self, user_id: UUID, skip: int = 0, limit: int = 20
    ) -> list[YoutubeContent]:
        result = await self.db.execute(
            select(YoutubeContent)
            .where(YoutubeContent.user_id == user_id)
            .order_by(YoutubeContent.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_by_user(self, user_id: UUID) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(YoutubeContent)
            .where(YoutubeContent.user_id == user_id)
        )
        return result.scalar_one()

    async def update_status(
        self,
        content_id: UUID,
        status: str,
        error_message: str | None = None,
    ) -> None:
        values: dict = {"status": status}
        if error_message is not None:
            values["error_message"] = error_message
        await self.db.execute(
            update(YoutubeContent)
            .where(YoutubeContent.id == content_id)
            .values(**values)
        )
        await self.db.commit()

    async def update(self, content: YoutubeContent) -> YoutubeContent:
        await self.db.commit()
        await self.db.refresh(content)
        return content

    async def delete(self, content: YoutubeContent) -> None:
        await self.db.delete(content)
        await self.db.commit()
