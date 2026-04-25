from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.domain.entities.brand import Brand


class BrandRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, brand: Brand) -> Brand:
        self.db.add(brand)
        await self.db.commit()
        await self.db.refresh(brand)
        return brand

    async def find_by_id(self, brand_id: UUID) -> Brand | None:
        result = await self.db.execute(
            select(Brand).where(Brand.id == brand_id)
        )
        return result.scalar_one_or_none()

    async def find_by_id_and_user(
        self, brand_id: UUID, user_id: UUID
    ) -> Brand | None:
        result = await self.db.execute(
            select(Brand).where(Brand.id == brand_id, Brand.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_by_user(
        self, user_id: UUID, skip: int = 0, limit: int = 20
    ) -> list[Brand]:
        result = await self.db.execute(
            select(Brand)
            .where(Brand.user_id == user_id)
            .order_by(Brand.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_by_user(self, user_id: UUID) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(Brand).where(Brand.user_id == user_id)
        )
        return result.scalar_one()

    async def find_by_product_id_and_user(
        self, product_id: str, user_id: UUID
    ) -> Brand | None:
        result = await self.db.execute(
            select(Brand).where(
                Brand.product_id == product_id, Brand.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def find_active_by_user(self, user_id: UUID) -> Brand | None:
        result = await self.db.execute(
            select(Brand).where(
                Brand.user_id == user_id, Brand.is_active.is_(True)
            )
        )
        return result.scalar_one_or_none()

    async def deactivate_all_by_user(self, user_id: UUID) -> None:
        await self.db.execute(
            update(Brand)
            .where(Brand.user_id == user_id)
            .values(is_active=False)
        )
        await self.db.flush()

    async def update(self, brand: Brand) -> Brand:
        await self.db.commit()
        await self.db.refresh(brand)
        return brand

    async def delete(self, brand: Brand) -> None:
        await self.db.delete(brand)
        await self.db.commit()
