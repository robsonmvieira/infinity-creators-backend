import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.modules.shared.infra.database.orm.metadata import Base


class Brand(Base):
    __tablename__ = "brands"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Queryable flat columns
    name = Column(String(255), nullable=False)
    product_id = Column(String(100), nullable=True)
    language = Column(String(10), nullable=False, default="pt-BR")
    secondary_language = Column(String(10), nullable=True)

    # JSONB columns (camelCase structure from frontend)
    persona = Column(JSONB, nullable=True)
    audience = Column(Text, nullable=True)
    tonality = Column(JSONB, nullable=True)
    writing_rules = Column(JSONB, nullable=True)
    references = Column(JSONB, nullable=True)
    visual_identity = Column(JSONB, nullable=True)

    # Status
    is_active = Column(Boolean, default=False, nullable=False)

    # Timestamps
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
