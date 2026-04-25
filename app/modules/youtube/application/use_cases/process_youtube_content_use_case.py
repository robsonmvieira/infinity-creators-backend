import logging
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.youtube.application.services.file_upload_service import (
    FileUploadService,
)
from app.modules.youtube.application.services.openai_analysis_service import (
    OpenAIAnalysisService,
)
from app.modules.youtube.application.services.pdf_generator_service import (
    PdfGeneratorService,
)
from app.modules.youtube.application.services.youtube_extractor_service import (
    YoutubeExtractorService,
)
from app.modules.youtube.infra.repositories.youtube_content_repository import (
    YoutubeContentRepository,
)

logger = logging.getLogger("youtube.pipeline")


class ProcessYoutubeContentUseCase:
    def __init__(self, db: AsyncSession):
        self.repository = YoutubeContentRepository(db)
        self.extractor = YoutubeExtractorService()
        self.openai_service = OpenAIAnalysisService()
        self.pdf_service = PdfGeneratorService()
        self.s3_service = FileUploadService()

    async def execute(self, content_id: str) -> None:
        content_uuid = UUID(content_id)
        content = await self.repository.find_by_id(content_uuid)
        if not content:
            logger.error("Content %s not found", content_id)
            return

        await self.repository.update_status(content_uuid, "PROCESSING")

        try:
            # 1. Extract video ID
            video_id = self.extractor.extract_video_id(content.url)
            if not video_id:
                raise ValueError(f"Nao foi possivel extrair video_id de: {content.url}")
            content.video_id = video_id

            # 2. Get video metadata
            logger.info("Extracting metadata for %s", video_id)
            info = self.extractor.get_video_info(content.url)
            content.title = info["title"]
            content.duration = info["duration"]
            content.thumbnail_url = info["thumbnail_url"]
            content.channel_name = info["channel_name"]

            # 3. Get transcription
            logger.info("Getting transcript for %s", video_id)
            try:
                transcript_text, transcript_lang = self.extractor.get_transcript(
                    video_id
                )
                content.transcription = transcript_text
                content.transcription_language = transcript_lang
            except Exception as e:
                logger.warning("Transcript not available for %s: %s", video_id, e)
                content.transcription = None
                content.transcription_language = None

            # 4. Get comments
            logger.info("Extracting comments for %s", video_id)
            comments = self.extractor.get_comments(content.url)

            # 5. Analyze comments with OpenAI
            if comments:
                logger.info("Analyzing %d comments for %s", len(comments), video_id)
                content.comment_insights = await self.openai_service.analyze_comments(
                    comments, content.title or ""
                )
            else:
                content.comment_insights = {
                    "message": "Nenhum comentario encontrado para analise"
                }

            # 6. Summarize video with OpenAI
            if content.transcription:
                logger.info("Summarizing video %s", video_id)
                content.summary = await self.openai_service.summarize_video(
                    content.transcription, content.title or ""
                )

            # 7. Generate PDF (Portuguese only)
            logger.info("Generating PDF for %s", video_id)
            pdf_bytes = self.pdf_service.generate(
                title=content.title or "",
                channel=content.channel_name or "",
                duration=content.duration or "",
                url=content.url,
                transcript=content.transcription or "",
                summary=content.summary or "",
                comment_insights=content.comment_insights,
            )

            # 8. Upload PDF to S3
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            pdf_key = f"youtube/{content_uuid}/{timestamp}.pdf"
            logger.info("Uploading PDF to S3: %s", pdf_key)
            self.s3_service.put_object(pdf_key, pdf_bytes, "application/pdf")
            content.pdf_key = pdf_key
            content.file_url = self.s3_service.generate_presigned_url(pdf_key)

            # 9. Mark as completed
            content.status = "COMPLETED"
            content.error_message = None
            await self.repository.update(content)
            logger.info("Pipeline completed for %s", video_id)

        except Exception as e:
            logger.error(
                "Pipeline failed for content %s: %s", content_id, e, exc_info=True
            )
            await self.repository.update_status(
                content_uuid, "FAILED", error_message=str(e)
            )
