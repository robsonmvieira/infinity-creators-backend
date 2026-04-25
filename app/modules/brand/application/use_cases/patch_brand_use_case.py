from dataclasses import asdict
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.application.dtos import BrandDTO, PatchBrandInput
from app.modules.brand.domain.entities.brand import Brand
from app.modules.brand.infra.repositories.brand_repository import BrandRepository


class PatchBrandUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = BrandRepository(db)

    async def execute(
        self, brand_id: UUID, user_id: UUID, input_data: PatchBrandInput
    ) -> BrandDTO:
        brand = await self.repository.find_by_id_and_user(brand_id, user_id)
        if not brand:
            raise ValueError("Brand nao encontrada")

        for field, value in asdict(input_data).items():
            if value is not None:
                setattr(brand, field, value)

        brand = await self.repository.update(brand)
        return _to_dto(brand)


def _to_dto(brand: Brand) -> BrandDTO:
    return BrandDTO(
        id=brand.id,
        name=brand.name,
        product_id=brand.product_id,
        language=brand.language,
        secondary_language=brand.secondary_language,
        persona=brand.persona,
        audience=brand.audience,
        tonality=brand.tonality,
        writing_rules=brand.writing_rules,
        references=brand.references,
        visual_identity=brand.visual_identity,
        is_active=brand.is_active,
        created_at=brand.created_at,
        updated_at=brand.updated_at,
    )
