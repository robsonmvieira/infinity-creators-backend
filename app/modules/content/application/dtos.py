from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class ExpandInput:
    product_id: str
    content: str
    mode: str
    language: str


@dataclass
class ExpandOutput:
    expanded_content: str
    original_content: str
    model: str
    tokens_used: int


@dataclass
class ContentRequestDTO:
    id: UUID
    request_id: UUID
    status: str
    results: list | None
    meta: dict | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime
