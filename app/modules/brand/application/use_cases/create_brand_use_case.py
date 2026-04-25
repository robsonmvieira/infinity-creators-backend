from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.application.dtos import BrandDTO, CreateBrandInput
from app.modules.brand.domain.entities.brand import Brand
from app.modules.brand.infra.repositories.brand_repository import BrandRepository


class CreateBrandUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = BrandRepository(db)

    async def execute(self, input_data: CreateBrandInput, user_id: UUID) -> BrandDTO:
        brand = Brand(
            user_id=user_id,
            name=input_data.name,
            product_id=input_data.product_id,
            language=input_data.language,
            secondary_language=input_data.secondary_language,
            persona=input_data.persona,
            audience=input_data.audience,
            tonality=input_data.tonality,
            writing_rules=input_data.writing_rules,
            references=input_data.references,
            visual_identity=input_data.visual_identity,
        )
        brand = await self.repository.create(brand)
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
