import logging
import traceback

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.routes import (
    auth_router,
    brand_router,
    content_router,
    youtube_router,
)

logging.basicConfig(
    level=logging.DEBUG if settings.debug == "1" else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("app")

app = FastAPI(
    title="Infinity Creators API",
    description="API para geracao de posts e carrosseis para redes sociais",
    version="0.1.0",
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "Unhandled error on %s %s: %s",
        request.method,
        request.url.path,
        exc,
        exc_info=True,
    )
    body: dict = {"detail": "Internal Server Error"}
    if settings.app_env == "development":
        body["error"] = str(exc)
        body["traceback"] = traceback.format_exception(exc)
    return JSONResponse(status_code=500, content=body)


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Routers
app.include_router(auth_router)
app.include_router(brand_router)
app.include_router(content_router)
app.include_router(youtube_router)


@app.get("/")
def root():
    return {"message": "Infinity Creators API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
