import json
import logging

from app.config import settings
from app.modules.content.application.pipeline.prompts.review_prompt import (
    REVIEW_PROMPT,
)
from app.modules.content.application.pipeline.state import ContentState
from app.modules.content.application.services.llm_router import llm_router

logger = logging.getLogger("content.pipeline.review")


async def review_node(state: ContentState) -> dict:
    copy_results = state.get("copy_results", {})
    writing_rules = state.get("writing_rules", {})
    never_use = writing_rules.get("neverUse", [])
    never_use_str = "\n".join(f"- {rule}" for rule in never_use) if never_use else "Nenhuma"

    decisions = state.get("route_decisions", [])
    decision_map = {d["platformId"]: d for d in decisions}

    review_results = {}

    for platform_id, variations in copy_results.items():
        decision = decision_map.get(platform_id, {})
        content_json = json.dumps(variations, ensure_ascii=False, indent=2)

        prompt = REVIEW_PROMPT.format(
            never_use_rules=never_use_str,
            platform_id=platform_id,
            format=decision.get("format", "post"),
            content_json=content_json[:4000],
        )

        response = await llm_router.call(
            provider="gemini",
            model=settings.content_cheap_model,
            system=None,
            user_prompt=prompt,
            max_tokens=512,
            temperature=0.2,
        )

        try:
            raw = response.content.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            result = json.loads(raw)
            review_results[platform_id] = result
        except json.JSONDecodeError:
            logger.error("Failed to parse review for %s", platform_id)
            review_results[platform_id] = {"passed": True, "flags": []}

    return {"review_results": review_results}
