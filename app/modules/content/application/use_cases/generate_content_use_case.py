from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.infra.repositories.brand_repository import BrandRepository
from app.modules.content.domain.entities.content_request import ContentRequest
from app.modules.content.infra.repositories.content_request_repository import (
    ContentRequestRepository,
)


class GenerateContentUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = ContentRequestRepository(db)
        self.brand_repository = BrandRepository(db)

    async def execute(
        self,
        request_id: str,
        product_id: str,
        user_id: UUID,
        input_data: dict,
        platforms: list[dict],
        content_meta: dict,
        tone: dict,
        image_style: str,
        options: dict,
    ) -> ContentRequest:
        # Idempotency: check if request already exists
        existing = await self.repository.find_by_request_id(UUID(request_id))
        if existing:
            return existing

        # Find brand
        brand = await self.brand_repository.find_by_product_id_and_user(
            product_id, user_id
        )
        if not brand:
            brand = await self.brand_repository.find_active_by_user(user_id)

        brand_id = brand.id if brand else None

        content_request = ContentRequest(
            request_id=UUID(request_id),
            user_id=user_id,
            brand_id=brand_id,
            input=input_data,
            platforms=platforms,
            content_meta=content_meta,
            tone=tone,
            image_style=image_style,
            options=options,
            status="PENDING",
        )
        return await self.repository.create(content_request)
