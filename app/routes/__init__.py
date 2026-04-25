from app.routes.auth import router as auth_router
from app.routes.brand import router as brand_router
from app.routes.content import router as content_router
from app.routes.youtube import router as youtube_router

__all__ = [
    "auth_router",
    "brand_router",
    "content_router",
    "youtube_router",
]
