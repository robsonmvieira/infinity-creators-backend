from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.application.services.brand_prompt_builder import (
    BrandPromptBuilder,
)
from app.modules.brand.infra.repositories.brand_repository import BrandRepository


class GetBrandPromptUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = BrandRepository(db)

    async def execute(self, brand_id: UUID, user_id: UUID) -> str:
        brand = await self.repository.find_by_id_and_user(brand_id, user_id)
        if not brand:
            raise ValueError("Brand nao encontrada")

        brand_dna = {
            "productId": brand.product_id,
            "language": brand.language,
            "secondaryLanguage": brand.secondary_language,
            "persona": brand.persona or {},
            "audience": brand.audience or "",
            "tonality": brand.tonality or [],
            "writingRules": brand.writing_rules or {},
            "references": brand.references or {},
            "visualIdentity": brand.visual_identity or {},
        }

        return BrandPromptBuilder.build_system_prompt(brand_dna)
