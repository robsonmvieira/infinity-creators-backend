from typing import TypedDict


class ContentState(TypedDict, total=False):
    # Input (set before graph starts)
    request_id: str
    brand_dna: dict
    system_prompt: str
    input_content: str
    input_summary: str
    platforms: list[dict]
    category: str
    language: str
    secondary_language: str | None
    tone_override: dict | None
    image_style: str
    options: dict
    writing_rules: dict

    # Set by route node
    route_decisions: list[dict]
    resolved_category: str
    category_source: str

    # Set by write node
    copy_results: dict

    # Set by style node
    style_results: dict | None

    # Set by review node
    review_results: dict

    # Meta
    total_tokens: int
    error: str | None
