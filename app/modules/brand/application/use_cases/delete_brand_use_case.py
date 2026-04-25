from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.infra.repositories.brand_repository import BrandRepository


class DeleteBrandUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = BrandRepository(db)

    async def execute(self, brand_id: UUID, user_id: UUID) -> None:
        brand = await self.repository.find_by_id_and_user(brand_id, user_id)
        if not brand:
            raise ValueError("Brand nao encontrada")
        await self.repository.delete(brand)
