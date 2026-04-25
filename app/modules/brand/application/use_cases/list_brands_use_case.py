from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.application.dtos import BrandListItemDTO
from app.modules.brand.infra.repositories.brand_repository import BrandRepository


class ListBrandsUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = BrandRepository(db)

    async def execute(
        self, user_id: UUID, skip: int = 0, limit: int = 20
    ) -> tuple[list[BrandListItemDTO], int]:
        items = await self.repository.list_by_user(user_id, skip, limit)
        total = await self.repository.count_by_user(user_id)

        dtos = [
            BrandListItemDTO(
                id=item.id,
                name=item.name,
                language=item.language,
                is_active=item.is_active,
                created_at=item.created_at,
            )
            for item in items
        ]
        return dtos, total
