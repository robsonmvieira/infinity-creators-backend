import asyncio
import logging

logger = logging.getLogger("youtube.job")


def process_youtube_job(content_id: str) -> None:
    """Background job entry point. Runs the async pipeline in its own event loop session."""
    asyncio.run(_run(content_id))


async def _run(content_id: str) -> None:
    from app.modules.shared.infra.database.async_database import AsyncSessionLocal
    from app.modules.youtube.application.use_cases.process_youtube_content_use_case import (
        ProcessYoutubeContentUseCase,
    )

    async with AsyncSessionLocal() as db:
        try:
            use_case = ProcessYoutubeContentUseCase(db)
            await use_case.execute(content_id)
        except Exception as e:
            logger.error(
                "Failed to process youtube content %s: %s",
                content_id,
                e,
                exc_info=True,
            )
