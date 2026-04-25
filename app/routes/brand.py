from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.dependencies import get_current_user
from app.modules.identity.domain.entities.user import User
from app.modules.shared.infra.database.async_database import get_async_db
from app.modules.brand.application.dtos import (
    CreateBrandInput,
    PatchBrandInput,
    UpdateBrandInput,
)
from app.modules.brand.application.use_cases.activate_brand_use_case import (
    ActivateBrandUseCase,
)
from app.modules.brand.application.use_cases.create_brand_use_case import (
    CreateBrandUseCase,
)
from app.modules.brand.application.use_cases.delete_brand_use_case import (
    DeleteBrandUseCase,
)
from app.modules.brand.application.use_cases.get_brand_prompt_use_case import (
    GetBrandPromptUseCase,
)
from app.modules.brand.application.use_cases.get_brand_use_case import (
    GetBrandUseCase,
)
from app.modules.brand.application.use_cases.list_brands_use_case import (
    ListBrandsUseCase,
)
from app.modules.brand.application.use_cases.patch_brand_use_case import (
    PatchBrandUseCase,
)
from app.modules.brand.application.use_cases.update_brand_use_case import (
    UpdateBrandUseCase,
)

router = APIRouter(prefix="/brands", tags=["Brand"])


# ── Pydantic Schemas (camelCase matching frontend) ──


class PersonaSchema(BaseModel):
    name: str | None = None
    displayName: str | None = None
    handle: str | None = None
    avatarUrl: str | None = None
    bio: str | None = None
    styleReferences: list[str] | None = None


class TonalitySliderSchema(BaseModel):
    id: str
    labelLeft: str
    labelRight: str
    value: int


class WritingRulesSchema(BaseModel):
    alwaysUse: list[str] | None = None
    neverUse: list[str] | None = None


class AnchorTagSchema(BaseModel):
    label: str
    variant: str


class AnchorSchema(BaseModel):
    id: str
    title: str
    content: str
    sourceType: str
    sourceUrl: str | None = None
    annotation: str | None = None
    tags: list[AnchorTagSchema] | None = None


class AntiPatternSchema(BaseModel):
    id: str
    title: str
    content: str
    sourceType: str
    annotation: str | None = None
    tags: list[AnchorTagSchema] | None = None


class LearnedPatternSchema(BaseModel):
    id: str
    text: str
    edits: int | None = None
    status: str | None = None
    appliedRuleId: str | None = None


class ReferencesSchema(BaseModel):
    anchors: list[AnchorSchema] | None = None
    antiPatterns: list[AntiPatternSchema] | None = None
    learnedPatterns: list[LearnedPatternSchema] | None = None


class LogoSchema(BaseModel):
    url: str


class ColorsSchema(BaseModel):
    brand: str = "#000000"
    background: str = "#FFFFFF"
    text: str = "#1E293B"


class FontSchema(BaseModel):
    role: str
    fontName: str
    source: str


class VisualIdentitySchema(BaseModel):
    logo: LogoSchema | None = None
    colors: ColorsSchema | None = None
    fonts: list[FontSchema] | None = None
    defaultImageStyle: str | None = "photographic"


class CreateBrandRequest(BaseModel):
    name: str
    productId: str | None = None
    language: str = "pt-BR"
    secondaryLanguage: str | None = None
    persona: PersonaSchema | None = None
    audience: str | None = None
    tonality: list[TonalitySliderSchema] | None = None
    writingRules: WritingRulesSchema | None = None
    references: ReferencesSchema | None = None
    visualIdentity: VisualIdentitySchema | None = None


class UpdateBrandRequest(BaseModel):
    name: str
    productId: str | None = None
    language: str = "pt-BR"
    secondaryLanguage: str | None = None
    persona: PersonaSchema | None = None
    audience: str | None = None
    tonality: list[TonalitySliderSchema] | None = None
    writingRules: WritingRulesSchema | None = None
    references: ReferencesSchema | None = None
    visualIdentity: VisualIdentitySchema | None = None


class PatchBrandRequest(BaseModel):
    name: str | None = None
    productId: str | None = None
    language: str | None = None
    secondaryLanguage: str | None = None
    persona: PersonaSchema | None = None
    audience: str | None = None
    tonality: list[TonalitySliderSchema] | None = None
    writingRules: WritingRulesSchema | None = None
    references: ReferencesSchema | None = None
    visualIdentity: VisualIdentitySchema | None = None


# ── Helpers ──


def _to_json(val) -> dict | list | None:
    if val is None:
        return None
    return val.model_dump() if hasattr(val, "model_dump") else val


def _to_json_list(val) -> list | None:
    if val is None:
        return None
    return [v.model_dump() for v in val]


# ── Endpoints ──


@router.post("/", status_code=201)
async def create_brand(
    request: CreateBrandRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = CreateBrandUseCase(db)
    brand = await use_case.execute(
        CreateBrandInput(
            name=request.name,
            product_id=request.productId,
            language=request.language,
            secondary_language=request.secondaryLanguage,
            persona=_to_json(request.persona),
            audience=request.audience,
            tonality=_to_json_list(request.tonality),
            writing_rules=_to_json(request.writingRules),
            references=_to_json(request.references),
            visual_identity=_to_json(request.visualIdentity),
        ),
        user_id=current_user.id,
    )
    return vars(brand)


@router.get("/")
async def list_brands(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = ListBrandsUseCase(db)
    items, total = await use_case.execute(current_user.id, skip, limit)
    return {
        "items": [vars(item) for item in items],
        "total": total,
        "skip": skip,
        "limit": limit,
        "has_more": skip + limit < total,
    }


@router.get("/{brand_id}")
async def get_brand(
    brand_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = GetBrandUseCase(db)
    try:
        brand = await use_case.execute(brand_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return vars(brand)


@router.put("/{brand_id}")
async def update_brand(
    brand_id: UUID,
    request: UpdateBrandRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = UpdateBrandUseCase(db)
    try:
        brand = await use_case.execute(
            brand_id,
            current_user.id,
            UpdateBrandInput(
                name=request.name,
                product_id=request.productId,
                language=request.language,
                secondary_language=request.secondaryLanguage,
                persona=_to_json(request.persona),
                audience=request.audience,
                tonality=_to_json_list(request.tonality),
                writing_rules=_to_json(request.writingRules),
                references=_to_json(request.references),
                visual_identity=_to_json(request.visualIdentity),
            ),
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return vars(brand)


@router.patch("/{brand_id}")
async def patch_brand(
    brand_id: UUID,
    request: PatchBrandRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = PatchBrandUseCase(db)
    try:
        brand = await use_case.execute(
            brand_id,
            current_user.id,
            PatchBrandInput(
                name=request.name,
                product_id=request.productId,
                language=request.language,
                secondary_language=request.secondaryLanguage,
                persona=_to_json(request.persona),
                audience=request.audience,
                tonality=_to_json_list(request.tonality),
                writing_rules=_to_json(request.writingRules),
                references=_to_json(request.references),
                visual_identity=_to_json(request.visualIdentity),
            ),
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return vars(brand)


@router.delete("/{brand_id}", status_code=204)
async def delete_brand(
    brand_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = DeleteBrandUseCase(db)
    try:
        await use_case.execute(brand_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.put("/{brand_id}/activate")
async def activate_brand(
    brand_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = ActivateBrandUseCase(db)
    try:
        brand = await use_case.execute(brand_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return vars(brand)


@router.get("/{brand_id}/prompt")
async def get_brand_prompt(
    brand_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = GetBrandPromptUseCase(db)
    try:
        prompt = await use_case.execute(brand_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"prompt": prompt}
