from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class CreateYoutubeContentInput:
    url: str


@dataclass
class YoutubeContentDTO:
    id: UUID
    url: str
    video_id: str | None
    title: str | None
    duration: str | None
    thumbnail_url: str | None
    channel_name: str | None
    transcription: str | None
    transcription_language: str | None
    summary: str | None
    comment_insights: dict | None
    file_url: str | None
    is_favorite: bool
    status: str
    error_message: str | None
    created_at: datetime
    updated_at: datetime


@dataclass
class YoutubeContentListItemDTO:
    id: UUID
    url: str
    title: str | None
    thumbnail_url: str | None
    channel_name: str | None
    is_favorite: bool
    status: str
    created_at: datetime
