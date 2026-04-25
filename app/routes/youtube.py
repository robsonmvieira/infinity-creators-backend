from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.dependencies import get_current_user
from app.modules.identity.domain.entities.user import User
from app.modules.shared.infra.database.async_database import get_async_db
from app.modules.youtube.application.dtos import CreateYoutubeContentInput
from app.modules.youtube.application.jobs.process_youtube_job import (
    process_youtube_job,
)
from app.modules.youtube.application.use_cases.create_youtube_content_use_case import (
    CreateYoutubeContentUseCase,
)
from app.modules.youtube.application.use_cases.delete_youtube_content_use_case import (
    DeleteYoutubeContentUseCase,
)
from app.modules.youtube.application.use_cases.get_youtube_content_use_case import (
    GetYoutubeContentUseCase,
)
from app.modules.youtube.application.use_cases.list_youtube_contents_use_case import (
    ListYoutubeContentsUseCase,
)
from app.modules.youtube.application.use_cases.toggle_favorite_use_case import (
    ToggleFavoriteUseCase,
)

router = APIRouter(prefix="/youtube", tags=["YouTube"])


class CreateYoutubeRequest(BaseModel):
    url: str


@router.post("/", status_code=201)
async def create_youtube_content(
    request: CreateYoutubeRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = CreateYoutubeContentUseCase(db)
    content = await use_case.execute(
        CreateYoutubeContentInput(url=request.url),
        user_id=current_user.id,
    )
    background_tasks.add_task(process_youtube_job, str(content.id))
    return {"id": str(content.id), "status": content.status}


@router.get("/")
async def list_youtube_contents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = ListYoutubeContentsUseCase(db)
    items, total = await use_case.execute(current_user.id, skip, limit)
    return {
        "items": [vars(item) for item in items],
        "total": total,
        "skip": skip,
        "limit": limit,
        "has_more": skip + limit < total,
    }


@router.get("/{content_id}")
async def get_youtube_content(
    content_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = GetYoutubeContentUseCase(db)
    try:
        content = await use_case.execute(content_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return vars(content)


@router.put("/{content_id}/favorite")
async def toggle_favorite(
    content_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = ToggleFavoriteUseCase(db)
    try:
        is_favorite = await use_case.execute(content_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"is_favorite": is_favorite}


@router.delete("/{content_id}", status_code=204)
async def delete_youtube_content(
    content_id: UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    use_case = DeleteYoutubeContentUseCase(db)
    try:
        await use_case.execute(content_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
