import logging
import re

from youtube_transcript_api import YouTubeTranscriptApi

logger = logging.getLogger("youtube.extractor")


class YoutubeExtractorService:

    _URL_PATTERNS = [
        re.compile(r"(?:v=|/v/|youtu\.be/)([a-zA-Z0-9_-]{11})"),
        re.compile(r"(?:embed/)([a-zA-Z0-9_-]{11})"),
        re.compile(r"(?:shorts/)([a-zA-Z0-9_-]{11})"),
    ]

    @staticmethod
    def extract_video_id(url: str) -> str | None:
        for pattern in YoutubeExtractorService._URL_PATTERNS:
            match = pattern.search(url)
            if match:
                return match.group(1)
        return None

    @staticmethod
    def get_video_info(url: str) -> dict:
        import yt_dlp

        opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
            "extract_flat": False,
        }
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)

        duration_secs = info.get("duration", 0) or 0
        minutes, seconds = divmod(int(duration_secs), 60)
        hours, minutes = divmod(minutes, 60)
        duration_str = (
            f"{hours}:{minutes:02d}:{seconds:02d}"
            if hours
            else f"{minutes}:{seconds:02d}"
        )

        return {
            "title": info.get("title", ""),
            "duration": duration_str,
            "thumbnail_url": info.get("thumbnail", ""),
            "channel_name": info.get("uploader", "") or info.get("channel", ""),
        }

    @staticmethod
    def get_transcript(video_id: str) -> tuple[str, str]:
        ytt_api = YouTubeTranscriptApi()
        language_priority = ["pt-BR", "pt", "en"]

        transcript = ytt_api.fetch(video_id, languages=language_priority)

        parts = [entry.text for entry in transcript.snippets]
        text = " ".join(parts)
        lang = transcript.language_code or "unknown"

        return text, lang

    @staticmethod
    def get_comments(url: str, max_comments: int = 100) -> list[str]:
        import yt_dlp

        comments: list[str] = []

        # Fallback 1: yt-dlp with extractor_args
        try:
            opts = {
                "quiet": True,
                "no_warnings": True,
                "skip_download": True,
                "getcomments": True,
                "extractor_args": {
                    "youtube": {
                        "max_comments": [str(max_comments)],
                        "comment_sort": ["top"],
                    }
                },
            }
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                raw_comments = info.get("comments", []) or []
                comments = [c.get("text", "") for c in raw_comments if c.get("text")]
                if comments:
                    return comments[:max_comments]
        except Exception:
            logger.warning("Comment extraction fallback 1 failed for %s", url)

        # Fallback 2: yt-dlp simplified
        try:
            opts = {
                "quiet": True,
                "no_warnings": True,
                "skip_download": True,
                "getcomments": True,
            }
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
                raw_comments = info.get("comments", []) or []
                comments = [c.get("text", "") for c in raw_comments if c.get("text")]
                if comments:
                    return comments[:max_comments]
        except Exception:
            logger.warning("Comment extraction fallback 2 failed for %s", url)

        return []
