import logging
import time

from langgraph.graph import END, StateGraph

from app.config import settings
from app.modules.content.application.pipeline.nodes.review_node import review_node
from app.modules.content.application.pipeline.nodes.route_node import route_node
from app.modules.content.application.pipeline.nodes.style_node import style_node
from app.modules.content.application.pipeline.nodes.write_node import write_node
from app.modules.content.application.pipeline.state import ContentState

logger = logging.getLogger("content.pipeline.graph")


def build_content_graph():
    graph = StateGraph(ContentState)

    graph.add_node("route", route_node)
    graph.add_node("write", write_node)
    graph.add_node("style", style_node)
    graph.add_node("review", review_node)

    graph.set_entry_point("route")

    graph.add_edge("route", "write")
    graph.add_edge("route", "style")

    graph.add_edge("write", "review")
    graph.add_edge("style", "review")

    graph.add_edge("review", END)

    return graph.compile()


content_graph = build_content_graph()


async def run_pipeline(state: ContentState) -> dict:
    start = time.time()
    result = await content_graph.ainvoke(state)
    elapsed_ms = int((time.time() - start) * 1000)

    decisions = result.get("route_decisions", [])
    copy_results = result.get("copy_results", {})
    style_results = result.get("style_results") or {}
    review_results = result.get("review_results", {})

    platform_results = []
    for decision in decisions:
        pid = decision["platformId"]
        fmt = decision["format"]
        copy_data = copy_results.get(pid, {})
        style_data = style_results.get(pid, {})
        review_data = review_results.get(pid, {"passed": True, "flags": []})

        if fmt == "carousel":
            platform_results.append(
                _assemble_carousel(pid, decision, copy_data, style_data, review_data)
            )
        elif fmt == "thread":
            platform_results.append(
                _assemble_thread(pid, decision, copy_data, style_data, review_data)
            )
        elif pid == "instagram" and fmt == "post":
            platform_results.append(
                _assemble_single_post(pid, decision, copy_data, style_data, review_data)
            )
        else:
            platform_results.append(
                _assemble_post(pid, decision, copy_data, style_data, review_data)
            )

    meta = {
        "totalTokens": result.get("total_tokens", 0),
        "writeModel": settings.content_write_model,
        "routeModel": settings.content_cheap_model,
        "reviewModel": settings.content_cheap_model,
        "latencyMs": elapsed_ms,
        "category": result.get("resolved_category", ""),
        "categorySource": result.get("category_source", ""),
    }

    return {"results": platform_results, "meta": meta}


def _assemble_carousel(
    pid: str, decision: dict, copy_data: dict, style_data: dict, review_data: dict
) -> dict:
    """Monta CarouselResult no formato v2 do contrato frontend."""
    slides_copy = copy_data.get("slides", [])
    caption = copy_data.get("caption", {})
    styles = style_data.get("styles", [])
    per_slide_images = style_data.get("perSlideImages", [])
    per_slide_backgrounds = style_data.get("perSlideBackgrounds", [])
    brand_footer = style_data.get("brandFooter")

    # Merge copy + images + backgrounds por slide
    slides = []
    for slide in slides_copy:
        slide_num = slide.get("slideNumber", 1)
        idx = slide_num - 1

        merged = {
            "slideNumber": slide_num,
            "imageOptions": per_slide_images[idx] if idx < len(per_slide_images) else [],
            "backgroundOptions": per_slide_backgrounds[idx] if idx < len(per_slide_backgrounds) else [],
            "copyVariations": slide.get("copyVariations", []),
        }
        slides.append(merged)

    return {
        "platformId": pid,
        "format": "carousel",
        "formatSource": decision.get("formatSource", "auto"),
        "styles": styles,
        "slides": slides,
        "caption": caption,
        "brandFooter": brand_footer,
        "review": review_data,
    }


def _assemble_single_post(
    pid: str, decision: dict, copy_data: dict, style_data: dict, review_data: dict
) -> dict:
    """Monta SinglePostResult (Instagram post unico) no formato v2."""
    return {
        "platformId": pid,
        "format": "post",
        "formatSource": decision.get("formatSource", "auto"),
        "styles": style_data.get("styles", []),
        "imageOptions": style_data.get("imageOptions", []),
        "backgroundOptions": style_data.get("backgroundOptions", []),
        "colorOptions": style_data.get("colorOptions", []),
        "copyVariations": copy_data.get("copyVariations", []),
        "brandFooter": style_data.get("brandFooter"),
        "review": review_data,
    }


def _assemble_post(
    pid: str, decision: dict, copy_data: dict, style_data: dict, review_data: dict
) -> dict:
    """Monta PostResult (Threads, TikTok, etc) no formato v2."""
    return {
        "platformId": pid,
        "format": decision["format"],
        "formatSource": decision.get("formatSource", "auto"),
        "imageOptions": style_data.get("imageOptions", []),
        "copyVariations": copy_data.get("copyVariations", []),
        "brandFooter": style_data.get("brandFooter"),
        "review": review_data,
    }


def _assemble_thread(
    pid: str, decision: dict, copy_data: dict, style_data: dict, review_data: dict
) -> dict:
    """Monta ThreadResult (X/Twitter) no formato v2."""
    return {
        "platformId": pid,
        "format": "thread",
        "formatSource": decision.get("formatSource", "auto"),
        "tweets": copy_data.get("tweets", {}),
        "brandFooter": style_data.get("brandFooter"),
        "review": review_data,
    }
