from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.application.dtos import BrandDTO, UpdateBrandInput
from app.modules.brand.domain.entities.brand import Brand
from app.modules.brand.infra.repositories.brand_repository import BrandRepository


class UpdateBrandUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = BrandRepository(db)

    async def execute(
        self, brand_id: UUID, user_id: UUID, input_data: UpdateBrandInput
    ) -> BrandDTO:
        brand = await self.repository.find_by_id_and_user(brand_id, user_id)
        if not brand:
            raise ValueError("Brand nao encontrada")

        brand.name = input_data.name
        brand.product_id = input_data.product_id
        brand.language = input_data.language
        brand.secondary_language = input_data.secondary_language
        brand.persona = input_data.persona
        brand.audience = input_data.audience
        brand.tonality = input_data.tonality
        brand.writing_rules = input_data.writing_rules
        brand.references = input_data.references
        brand.visual_identity = input_data.visual_identity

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
