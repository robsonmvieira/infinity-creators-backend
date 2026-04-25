import asyncio
import json
import logging

from app.config import settings
from app.modules.content.application.pipeline.prompts.write_prompt import (
    build_write_prompt,
)
from app.modules.content.application.pipeline.state import ContentState
from app.modules.content.application.services.llm_router import llm_router

logger = logging.getLogger("content.pipeline.write")


async def write_node(state: ContentState) -> dict:
    decisions = state["route_decisions"]
    options = state.get("options", {})
    include_cta = options.get("includeCta", False)
    extra_hashtags = options.get("extraHashtags", [])

    async def write_for_platform(decision: dict) -> tuple[str, dict]:
        platform_id = decision["platformId"]
        format_ = decision["format"]
        slide_count = decision.get("slideCount") or 7

        user_prompt = build_write_prompt(
            platform_id=platform_id,
            format_=format_,
            content=state["input_content"],
            category=state["resolved_category"],
            structural_instructions=decision.get(
                "structuralInstructions", f"Formato: {format_}"
            ),
            slide_count=slide_count,
            include_cta=include_cta,
            extra_hashtags=extra_hashtags,
        )

        response = await llm_router.call(
            provider=settings.content_write_provider,
            model=settings.content_write_model,
            system=state["system_prompt"],
            user_prompt=user_prompt,
            max_tokens=4096,
            temperature=0.7,
        )

        parsed = _parse_response(response.content, format_, platform_id)
        return platform_id, parsed

    tasks = [write_for_platform(d) for d in decisions]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    copy_results = {}
    for result in results:
        if isinstance(result, Exception):
            logger.error("Write node error: %s", result)
            continue
        platform_id, parsed = result
        copy_results[platform_id] = parsed

    return {"copy_results": copy_results}


def _parse_response(raw_content: str, format_: str, platform_id: str) -> dict:
    try:
        raw = raw_content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw)
    except json.JSONDecodeError:
        logger.error("Failed to parse write response for %s", platform_id)
        return _fallback_response(raw_content, format_, platform_id)


def _fallback_response(text: str, format_: str, platform_id: str = "") -> dict:
    if format_ == "carousel":
        return {
            "slides": [
                {
                    "slideNumber": 1,
                    "copyVariations": [
                        {"id": "direct", "name": "Direto", "tag": "Conteudo", "title": text[:80], "text": text[:200]},
                    ],
                }
            ],
            "caption": {
                "copyVariations": [
                    {"id": "direct", "name": "Direto", "description": "Gerado automaticamente", "text": text[:500], "hashtags": []},
                ]
            },
        }
    if format_ == "thread":
        return {
            "tweets": {
                "copyVariations": [
                    {"id": "direct", "name": "Direto", "tweets": [text[:280]]},
                ]
            }
        }
    if format_ == "post" and platform_id == "instagram":
        return {
            "copyVariations": [
                {
                    "id": "statement", "name": "Declaracao", "description": "Frase de impacto",
                    "label": None, "title": text[:40], "subtitle": None,
                    "footerText": None, "caption": text[:500], "hashtags": [],
                },
            ]
        }
    return {
        "copyVariations": [
            {"id": "direct", "name": "Direto", "description": "Gerado automaticamente", "text": text[:500]},
        ]
    }
