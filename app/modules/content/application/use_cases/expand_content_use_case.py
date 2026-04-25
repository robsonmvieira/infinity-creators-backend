from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.brand.infra.repositories.brand_repository import BrandRepository
from app.modules.content.application.dtos import ExpandInput, ExpandOutput
from app.modules.content.application.services.expand_service import ExpandService


class ExpandContentUseCase:
    def __init__(self, db: AsyncSession):
        self.brand_repository = BrandRepository(db)
        self.expand_service = ExpandService()

    async def execute(self, input_data: ExpandInput, user_id: UUID) -> ExpandOutput:
        brand = await self.brand_repository.find_by_product_id_and_user(
            input_data.product_id, user_id
        )
        if not brand:
            # Fallback: try to find active brand
            brand = await self.brand_repository.find_active_by_user(user_id)

        persona_name = ""
        persona_bio = ""
        audience = ""

        if brand:
            persona = brand.persona or {}
            persona_name = persona.get("name", "")
            persona_bio = persona.get("bio", "")
            audience = brand.audience or ""

        return await self.expand_service.expand(
            content=input_data.content,
            persona_name=persona_name,
            persona_bio=persona_bio,
            audience=audience,
            language=input_data.language,
        )
