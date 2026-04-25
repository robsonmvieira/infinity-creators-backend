import asyncio
import logging
from re import sub as re_sub

from app.config import settings
from app.modules.content.application.pipeline.state import ContentState
from app.modules.content.application.services.gradient_builder import (
    generate_gradient_sets,
)
from app.modules.content.application.services.llm_router import llm_router
from app.modules.content.application.services.runware_service import RunwareService

logger = logging.getLogger("content.pipeline.style")

VISUAL_FORMATS = {"carousel", "reel", "story"}

STYLE_PROMPT_PREFIX = {
    "photographic": "Professional photograph of",
    "illustration": "Flat vector illustration of",
    "3d-isometric": "3D isometric scene of",
}

STYLE_PROMPT_SUFFIX = {
    "photographic": "high quality, cinematic lighting, shallow depth of field, no text, 4:5 aspect ratio",
    "illustration": "minimal style, warm colors, clean lines, no text, 4:5 aspect ratio",
    "3d-isometric": "clean minimal style, soft lighting, pastel colors, no text, 4:5 aspect ratio",
}

IMAGE_QUERY_PROMPT = """Gere 3 queries de busca de imagem para um carrossel sobre:
Tema: {input_summary}
Categoria: {category}
Estilo visual: {image_style}

Cada query deve descrever uma cena/cenario diferente que combine com o tema.
Retorne APENAS as 3 queries, uma por linha, em ingles.
Exemplo para tema "lancamento de feature":
- developer celebrating at desk
- modern workspace with coffee
- dark moody coding setup"""


async def style_node(state: ContentState) -> dict:
    decisions = state.get("route_decisions", [])
    has_visual = any(d.get("format") in VISUAL_FORMATS for d in decisions)
    has_post = any(d.get("format") == "post" for d in decisions)

    if not has_visual and not has_post:
        return {"style_results": None}

    image_style = state.get("image_style", "photographic")
    colors = _get_colors(state)
    persona = state.get("brand_dna", {}).get("persona", {})
    brand_footer = {
        "avatarUrl": persona.get("avatarUrl", ""),
        "handle": persona.get("handle", ""),
        "displayName": persona.get("displayName", persona.get("name", "")),
    }

    queries = await _generate_queries(
        state.get("input_summary", ""),
        state.get("resolved_category", "general"),
        image_style,
    )

    slide_count = max(
        (d.get("slideCount") or 7 for d in decisions if d.get("format") in VISUAL_FORMATS),
        default=7,
    )
    image_sets = await _fetch_image_sets(queries, image_style, slide_count)

    style_results = {}
    for decision in decisions:
        pid = decision["platformId"]
        fmt = decision.get("format", "post")
        style_results[pid] = _build_platform_style(
            pid, fmt, image_style, image_sets, colors, brand_footer, slide_count
        )

    return {"style_results": style_results}


def _build_platform_style(
    pid: str, fmt: str, image_style: str,
    image_sets: list[dict], colors: dict, brand_footer: dict, slide_count: int,
) -> dict:
    if fmt == "carousel":
        return _style_for_carousel(image_style, image_sets, colors, brand_footer, slide_count)
    if pid == "instagram" and fmt == "post":
        return _style_for_instagram_post(image_sets, colors, brand_footer)
    if fmt == "post":
        return _style_for_text_post(pid, image_sets, brand_footer)
    return {"brandFooter": brand_footer}


def _style_for_carousel(
    image_style: str, image_sets: list[dict], colors: dict,
    brand_footer: dict, slide_count: int,
) -> dict:
    style_name = {
        "photographic": "Editorial com Foto",
        "illustration": "Editorial com Ilustracao",
        "3d-isometric": "Editorial 3D",
    }.get(image_style, "Editorial")

    return {
        "styles": [
            {"id": "editorial-overlay", "name": style_name, "layout": {"type": "overlay", "hasSlideNumber": True}},
            {"id": "typography-gradient", "name": "Tipografia Pura", "layout": {"type": "split", "hasSlideNumber": False}},
            {"id": "bold-minimal", "name": "Bold Minimalista", "layout": {"type": "full-text", "hasSlideNumber": False}},
        ],
        "perSlideImages": _build_per_slide_image_options(image_sets, slide_count),
        "perSlideBackgrounds": _build_per_slide_background_options(colors, slide_count),
        "brandFooter": brand_footer,
    }


def _style_for_instagram_post(
    image_sets: list[dict], colors: dict, brand_footer: dict,
) -> dict:
    return {
        "styles": [
            {"id": "code-hero", "name": "Code Hero", "layout": {"type": "code-hero", "hasSlideNumber": False}},
            {"id": "centered-blur", "name": "Blur Centralizado", "layout": {"type": "centered-blur", "hasSlideNumber": False}},
            {"id": "bold-solid", "name": "Bold Solido", "layout": {"type": "full-text", "hasSlideNumber": False}},
        ],
        "imageOptions": _flat_images(image_sets),
        "backgroundOptions": _build_flat_background_options(colors),
        "colorOptions": _build_color_options(colors),
        "brandFooter": brand_footer,
    }


def _style_for_text_post(pid: str, image_sets: list[dict], brand_footer: dict) -> dict:
    return {
        "imageOptions": [
            {**img, "id": f"{pid}-{img['id']}"}
            for img in _flat_images(image_sets)
        ],
        "brandFooter": brand_footer,
    }


def _flat_images(image_sets: list[dict]) -> list[dict]:
    return [
        {"id": s["imageSetId"], "label": s["name"], "url": s["images"][0]["url"]}
        for s in image_sets
        if s["images"]
    ]


def _build_flat_background_options(colors: dict) -> list[dict]:
    gradient_sets = generate_gradient_sets(colors)
    options = []
    for gset in gradient_sets:
        if gset["backgrounds"]:
            options.append({
                "id": gset["bgSetId"],
                "label": gset["name"],
                "css": gset["backgrounds"][0]["css"],
            })
    options.append({"id": "solid-black", "label": "Preto Puro", "css": "#000000"})
    options.append({"id": "solid-brand", "label": "Cor da Marca", "css": colors["brand"]})
    return options


def _build_color_options(colors: dict) -> list[dict]:
    return [
        {"id": "white", "label": "Branco", "hex": "#ffffff"},
        {"id": "navy", "label": "Navy", "hex": "#1D2939"},
        {"id": "brand", "label": "Marca", "hex": colors["brand"]},
        {"id": "warm", "label": "Quente", "hex": "#FF6E05"},
    ]


def _get_colors(state: ContentState) -> dict:
    vi = state.get("brand_dna", {}).get("visualIdentity", {})
    colors = vi.get("colors", {})
    if isinstance(colors, dict):
        return {
            "brand": colors.get("brand", "#000000"),
            "background": colors.get("background", "#FFFFFF"),
            "text": colors.get("text", "#1E293B"),
        }
    if isinstance(colors, list) and colors:
        return {
            "brand": colors[0].get("hex", "#000000"),
            "background": "#FFFFFF",
            "text": "#1E293B",
        }
    return {"brand": "#000000", "background": "#FFFFFF", "text": "#1E293B"}


async def _generate_queries(
    input_summary: str, category: str, image_style: str
) -> list[str]:
    prompt = IMAGE_QUERY_PROMPT.format(
        input_summary=input_summary,
        category=category,
        image_style=image_style,
    )

    response = await llm_router.call(
        provider="gemini",
        model=settings.content_cheap_model,
        system=None,
        user_prompt=prompt,
        max_tokens=200,
        temperature=0.5,
    )

    lines = [
        line.strip().lstrip("- ").strip()
        for line in response.content.strip().split("\n")
        if line.strip() and not line.strip().startswith("#")
    ]
    return lines[:3] if lines else ["modern workspace", "creative process", "tech aesthetic"]


async def _fetch_image_sets(
    queries: list[str], style: str, slide_count: int
) -> list[dict]:
    """Gera N imagens por query. Retorna [{imageSetId, name, images: [{slideNumber, url}]}]."""
    runware = RunwareService()
    prefix = STYLE_PROMPT_PREFIX.get(style, "Image of")
    suffix = STYLE_PROMPT_SUFFIX.get(style, "no text, 4:5 aspect ratio")

    async def generate_set(query: str) -> dict | None:
        prompt = f"{prefix} {query}, {suffix}"
        try:
            urls = await runware.generate_image(
                prompt=prompt,
                style=style,
                width=1080,
                height=1350,
                number_results=min(slide_count, 7),
            )
            if urls:
                return {
                    "imageSetId": _slugify(query),
                    "name": query.title(),
                    "images": [
                        {"slideNumber": i + 1, "url": url}
                        for i, url in enumerate(urls)
                    ],
                }
        except Exception as e:
            logger.error("Runware generation failed for '%s': %s", query, e)
        return None

    results = await asyncio.gather(
        *(generate_set(q) for q in queries), return_exceptions=True
    )
    return [r for r in results if isinstance(r, dict)]


def _build_per_slide_image_options(
    image_sets: list[dict], slide_count: int
) -> list[list[dict]]:
    """Retorna imageOptions por slide: [[{id, label, url}], ...]."""
    per_slide: list[list[dict]] = []
    for slide_num in range(1, slide_count + 1):
        options = []
        for img_set in image_sets:
            img = next(
                (i for i in img_set["images"] if i["slideNumber"] == slide_num),
                None,
            )
            if img:
                options.append({
                    "id": f"{img_set['imageSetId']}-{slide_num}",
                    "label": img_set["name"],
                    "url": img["url"],
                })
        per_slide.append(options)
    return per_slide


def _build_per_slide_background_options(
    colors: dict, slide_count: int
) -> list[list[dict]]:
    """Retorna backgroundOptions por slide: [[{id, label, css}], ...]."""
    gradient_sets = generate_gradient_sets(colors)
    per_slide: list[list[dict]] = []

    for slide_num in range(1, slide_count + 1):
        options = []
        for gset in gradient_sets:
            bg = next(
                (b for b in gset["backgrounds"] if b["slideNumber"] == slide_num),
                None,
            )
            if bg:
                options.append({
                    "id": f"{gset['bgSetId']}-{slide_num}",
                    "label": gset["name"],
                    "css": bg["css"],
                })
        # Add brand solid colors
        options.append({
            "id": f"brand-{slide_num}",
            "label": "Cor da Marca",
            "css": colors["brand"] if slide_num % 2 == 1 else colors["background"],
        })
        options.append({
            "id": f"dark-{slide_num}",
            "label": "Escuro",
            "css": "#0a0a0a",
        })
        per_slide.append(options)
    return per_slide


def _slugify(text: str) -> str:
    return re_sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
