import logging

from app.config import settings
from app.modules.content.application.dtos import ExpandOutput
from app.modules.content.application.pipeline.prompts.expand_prompt import (
    build_expand_prompt,
)
from app.modules.content.application.services.llm_router import llm_router

logger = logging.getLogger("content.expand")


class ExpandService:

    async def expand(
        self,
        content: str,
        persona_name: str,
        persona_bio: str,
        audience: str,
        language: str,
    ) -> ExpandOutput:
        system_prompt = build_expand_prompt(
            persona_name=persona_name,
            persona_bio=persona_bio,
            audience=audience,
            language=language,
        )

        response = await llm_router.call(
            provider="gemini",
            model=settings.content_cheap_model,
            system=system_prompt,
            user_prompt=content,
            max_tokens=1024,
            temperature=0.6,
        )

        return ExpandOutput(
            expanded_content=response.content,
            original_content=content,
            model=response.model,
            tokens_used=response.input_tokens + response.output_tokens,
        )
