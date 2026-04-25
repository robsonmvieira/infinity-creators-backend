from typing import Literal
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.dependencies import get_current_user
from app.modules.identity.domain.entities.user import User
from app.modules.shared.infra.database.async_database import get_async_db
from app.modules.content.application.dtos import ExpandInput
from app.modules.content.application.use_cases.expand_content_use_case import (
    ExpandContentUseCase,
)
from app.modules.content.application.use_cases.generate_content_use_case import (
    GenerateContentUseCase,
)
from app.modules.content.application.use_cases.get_content_request_use_case import (
    GetContentRequestUseCase,
)
from app.modules.content.application.jobs.generate_content_job import (
    generate_content_job,
)

router = APIRouter(prefix="/content", tags=["Content"])


# ── Pydantic Schemas ──


class ExpandRequest(BaseModel):
    productId: str
    content: str
    mode: Literal["text", "url", "audio"] = "text"
    language: str = "pt-BR"


class InputPayload(BaseModel):
    mode: Literal["text", "url", "audio"]
    content: str | None = None
    expandedContent: str | None = None
    sourceUrl: str | None = None
    audioTranscript: str | None = None
    audioMeta: dict | None = None


class PlatformSelection(BaseModel):
    id: str
    enabled: bool
    format: Literal["auto", "carousel", "post", "thread", "reel", "story"] = "auto"
    formatOverride: str | None = None


class ContentMeta(BaseModel):
    category: str = "auto"
    language: str = "pt-BR"
    secondaryLanguage: str | None = None


class ToneConfig(BaseModel):
    source: str = "brand-dna"
    override: dict | None = None


class GenerateOptions(BaseModel):
    variations: int = 1
    includeCta: bool = False
    extraHashtags: list[str] = []


class GenerateRequest(BaseModel):
    requestId: str
    productId: str
    brandDnaVersion: str | None = None
    input: InputPayload
    platforms: list[PlatformSelection]
    content: ContentMeta
    tone: ToneConfig
    imageStyle: str = "photographic"
    options: GenerateOptions


class SlideSelection(BaseModel):
    slideNumber: int
    imageId: str | None = None
    copyId: str
    editedTitle: str | None = None
    editedText: str | None = None


class FinalizeSelection(BaseModel):
    platformId: str
    styleId: str | None = None
    slideSelections: list[SlideSelection] | None = None
    captionCopyId: str | None = None
    editedCaption: str | None = None
    imageId: str | None = None
    copyId: str | None = None
    editedText: str | None = None
    tweetsCopyId: str | None = None


class FinalizeRequest(BaseModel):
    requestId: str
    selections: list[FinalizeSelection]
    action: Literal["schedule", "publish-now", "save-draft"]
    scheduleAt: str | None = None


# ── Endpoints ──


@router.post("/expand")
async def expand_content(
    request: ExpandRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = ExpandContentUseCase(db)
    result = await use_case.execute(
        ExpandInput(
            product_id=request.productId,
            content=request.content,
            mode=request.mode,
            language=request.language,
        ),
        user_id=current_user.id,
    )
    return {
        "expandedContent": result.expanded_content,
        "originalContent": result.original_content,
        "model": result.model,
        "tokensUsed": result.tokens_used,
    }


@router.post("/generate", status_code=202)
async def generate_content(
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = GenerateContentUseCase(db)
    content_request = await use_case.execute(
        request_id=request.requestId,
        product_id=request.productId,
        user_id=current_user.id,
        input_data=request.input.model_dump(),
        platforms=[p.model_dump() for p in request.platforms],
        content_meta=request.content.model_dump(),
        tone=request.tone.model_dump(),
        image_style=request.imageStyle,
        options=request.options.model_dump(),
    )

    if content_request.status == "COMPLETED":
        return {
            "requestId": str(content_request.request_id),
            "status": content_request.status,
            "results": content_request.results,
        }

    background_tasks.add_task(
        generate_content_job, str(content_request.request_id)
    )
    return {
        "requestId": str(content_request.request_id),
        "status": content_request.status,
    }


@router.get("/generate/{request_id}")
async def get_content_request(
    request_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = GetContentRequestUseCase(db)
    try:
        dto = await use_case.execute(request_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {
        "requestId": str(dto.request_id),
        "status": dto.status,
        "results": dto.results,
        "meta": dto.meta,
        "errorMessage": dto.error_message,
    }


@router.post("/finalize")
async def finalize_content(
    request: FinalizeRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    # TODO: implement finalize use case
    return {"status": "ok", "action": request.action}
