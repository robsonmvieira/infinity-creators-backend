import asyncio
import logging

logger = logging.getLogger("content.job")


def generate_content_job(request_id: str) -> None:
    asyncio.run(_run(request_id))


async def _run(request_id: str) -> None:
    from uuid import UUID

    from app.modules.brand.application.services.brand_prompt_builder import (
        BrandPromptBuilder,
    )
    from app.modules.brand.infra.repositories.brand_repository import BrandRepository
    from app.modules.content.application.pipeline.graph import run_pipeline
    from app.modules.content.infra.repositories.content_request_repository import (
        ContentRequestRepository,
    )
    from app.modules.shared.infra.database.async_database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        repo = ContentRequestRepository(db)
        brand_repo = BrandRepository(db)

        content_request = await repo.find_by_request_id(UUID(request_id))
        if not content_request:
            logger.error("Content request %s not found", request_id)
            return

        content_request.status = "PROCESSING"
        await repo.update(content_request)

        try:
            # Fetch brand DNA
            brand = None
            if content_request.brand_id:
                brand = await brand_repo.find_by_id(content_request.brand_id)

            brand_dna = {}
            system_prompt = ""
            writing_rules = {}
            if brand:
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
                system_prompt = BrandPromptBuilder.build_system_prompt(brand_dna)
                writing_rules = brand.writing_rules or {}

            # Resolve input content
            input_data = content_request.input or {}
            input_content = (
                input_data.get("expandedContent")
                or input_data.get("audioTranscript")
                or input_data.get("content")
                or ""
            )

            content_meta = content_request.content_meta or {}
            tone = content_request.tone or {}

            # Build pipeline state
            state = {
                "request_id": request_id,
                "brand_dna": brand_dna,
                "system_prompt": system_prompt,
                "input_content": input_content,
                "platforms": content_request.platforms or [],
                "category": content_meta.get("category", "auto"),
                "language": content_meta.get("language", "pt-BR"),
                "secondary_language": content_meta.get("secondaryLanguage"),
                "tone_override": tone.get("override"),
                "image_style": content_request.image_style or "photographic",
                "options": content_request.options or {},
                "writing_rules": writing_rules,
                "total_tokens": 0,
            }

            # Run pipeline
            output = await run_pipeline(state)

            content_request.results = output["results"]
            content_request.meta = output["meta"]
            content_request.status = "COMPLETED"
            content_request.error_message = None
            await repo.update(content_request)

            logger.info("Pipeline completed for %s", request_id)

        except Exception as e:
            logger.error(
                "Pipeline failed for %s: %s", request_id, e, exc_info=True
            )
            content_request.status = "FAILED"
            content_request.error_message = str(e)
            await repo.update(content_request)
