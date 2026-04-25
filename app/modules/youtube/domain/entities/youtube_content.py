import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.modules.shared.infra.database.orm.metadata import Base


class YoutubeContent(Base):
    __tablename__ = "youtube_contents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Video metadata
    url = Column(Text, nullable=False)
    video_id = Column(String(20), nullable=True)
    title = Column(Text, nullable=True)
    duration = Column(String(50), nullable=True)
    thumbnail_url = Column(Text, nullable=True)
    channel_name = Column(String(255), nullable=True)

    # Extracted content
    transcription = Column(Text, nullable=True)
    transcription_language = Column(String(10), nullable=True)
    summary = Column(Text, nullable=True)
    comment_insights = Column(JSONB, nullable=True)

    # PDF / S3
    file_url = Column(Text, nullable=True)
    pdf_key = Column(Text, nullable=True)

    # Status
    is_favorite = Column(Boolean, default=False, nullable=False)
    status = Column(String(20), default="PENDING", nullable=False, index=True)
    error_message = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
