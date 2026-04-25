import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.modules.shared.infra.database.orm.metadata import Base


class ContentRequest(Base):
    __tablename__ = "content_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    request_id = Column(
        UUID(as_uuid=True), nullable=False, unique=True, index=True
    )
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    brand_id = Column(
        UUID(as_uuid=True),
        ForeignKey("brands.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Request data
    input = Column(JSONB, nullable=False)
    platforms = Column(JSONB, nullable=False)
    content_meta = Column(JSONB, nullable=False)
    tone = Column(JSONB, nullable=False)
    image_style = Column(String(30), nullable=False, default="photographic")
    options = Column(JSONB, nullable=False)

    # Results
    results = Column(JSONB, nullable=True)
    status = Column(String(20), nullable=False, default="PENDING", index=True)
    error_message = Column(Text, nullable=True)

    # Metadata
    meta = Column(JSONB, nullable=True)

    # Timestamps
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
