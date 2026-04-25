import json
import logging

from app.config import settings
from app.modules.content.application.pipeline.prompts.route_prompt import ROUTE_PROMPT
from app.modules.content.application.pipeline.state import ContentState
from app.modules.content.application.services.llm_router import llm_router

logger = logging.getLogger("content.pipeline.route")


async def route_node(state: ContentState) -> dict:
    enabled_platforms = [p for p in state["platforms"] if p.get("enabled")]
    platforms_json = json.dumps(enabled_platforms, ensure_ascii=False)

    prompt = ROUTE_PROMPT.format(
        content=state["input_content"][:3000],
        platforms_json=platforms_json,
        category=state["category"],
    )

    response = await llm_router.call(
        provider="gemini",
        model=settings.content_cheap_model,
        system=None,
        user_prompt=prompt,
        max_tokens=1024,
        temperature=0.3,
    )

    try:
        raw = response.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        result = json.loads(raw)
    except json.JSONDecodeError:
        logger.error("Failed to parse route response: %s", response.content)
        result = _fallback_route(state)

    return {
        "route_decisions": result.get("decisions", []),
        "resolved_category": result.get("category", state["category"]),
        "category_source": result.get("categorySource", "auto"),
        "input_summary": result.get("inputSummary", state["input_content"][:100]),
        "total_tokens": state.get("total_tokens", 0)
        + response.input_tokens
        + response.output_tokens,
    }


def _fallback_route(state: ContentState) -> dict:
    decisions = []
    for platform in state["platforms"]:
        if not platform.get("enabled"):
            continue
        fmt = platform.get("formatOverride") or platform.get("format", "post")
        if fmt == "auto":
            fmt = "post"
        decisions.append(
            {
                "platformId": platform["id"],
                "format": fmt,
                "formatSource": "fallback",
                "slideCount": 7 if fmt == "carousel" else None,
                "structuralInstructions": f"Gere conteudo no formato {fmt}.",
            }
        )
    return {
        "category": state["category"] if state["category"] != "auto" else "general",
        "categorySource": "fallback",
        "inputSummary": state["input_content"][:100],
        "decisions": decisions,
    }
