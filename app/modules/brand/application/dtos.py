from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class CreateBrandInput:
    name: str
    product_id: str | None
    language: str
    secondary_language: str | None
    persona: dict | None
    audience: str | None
    tonality: list | None
    writing_rules: dict | None
    references: dict | None
    visual_identity: dict | None


@dataclass
class UpdateBrandInput:
    name: str
    product_id: str | None
    language: str
    secondary_language: str | None
    persona: dict | None
    audience: str | None
    tonality: list | None
    writing_rules: dict | None
    references: dict | None
    visual_identity: dict | None


@dataclass
class PatchBrandInput:
    name: str | None = None
    product_id: str | None = None
    language: str | None = None
    secondary_language: str | None = None
    persona: dict | None = None
    audience: str | None = None
    tonality: list | None = None
    writing_rules: dict | None = None
    references: dict | None = None
    visual_identity: dict | None = None


@dataclass
class BrandDTO:
    id: UUID
    name: str
    product_id: str | None
    language: str
    secondary_language: str | None
    persona: dict | None
    audience: str | None
    tonality: list | None
    writing_rules: dict | None
    references: dict | None
    visual_identity: dict | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


@dataclass
class BrandListItemDTO:
    id: UUID
    name: str
    language: str
    is_active: bool
    created_at: datetime
