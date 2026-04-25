import logging
import uuid

import httpx

from app.config import settings

logger = logging.getLogger("content.runware")

# Mapeamento de estilo visual → modelo Runware (AIR ID)
STYLE_MODELS = {
    "photographic": "bfl:5@1",       # FLUX.2 [pro] — fotorealismo premium ($0.03/img)
    "illustration": "recraft:v4-pro@0",  # Recraft V4 Pro — design-grade illustration ($0.25/img)
    "3d-isometric": "bfl:5@1",       # FLUX.2 [pro] — excelente em 3D espacial ($0.03/img)
}

# Negative prompts por estilo para melhorar qualidade
STYLE_NEGATIVE_PROMPTS = {
    "photographic": (
        "blurry, low quality, distorted, deformed, ugly, bad anatomy, "
        "bad hands, extra fingers, watermark, text, logo, signature"
    ),
    "illustration": (
        "photorealistic, blurry, low quality, distorted, ugly, "
        "watermark, text, logo, signature, 3d render"
    ),
    "3d-isometric": (
        "blurry, low quality, distorted, ugly, watermark, text, logo, "
        "signature, photorealistic, flat 2d"
    ),
}


class RunwareService:
    BASE_URL = "https://api.runware.ai/v1"

    async def generate_image(
        self,
        prompt: str,
        style: str = "photographic",
        width: int = 1080,
        height: int = 1350,
        number_results: int = 1,
    ) -> list[str]:
        if not settings.runware_api_key:
            logger.warning("Runware API key not configured")
            return []

        model = STYLE_MODELS.get(style, STYLE_MODELS["photographic"])
        negative_prompt = STYLE_NEGATIVE_PROMPTS.get(style, "")

        task = {
            "taskType": "imageInference",
            "taskUUID": str(uuid.uuid4()),
            "model": model,
            "positivePrompt": prompt,
            "negativePrompt": negative_prompt,
            "width": width,
            "height": height,
            "numberResults": number_results,
            "outputType": "URL",
            "outputFormat": "PNG",
            "outputQuality": 95,
            "includeCost": True,
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                self.BASE_URL,
                headers={
                    "Authorization": f"Bearer {settings.runware_api_key}",
                    "Content-Type": "application/json",
                },
                json=[task],
            )

            if response.status_code != 200:
                logger.error(
                    "Runware API error: %s %s", response.status_code, response.text
                )
                return []

            data = response.json()
            images = data.get("data", [])

            cost = sum(img.get("cost", 0) for img in images if isinstance(img.get("cost"), (int, float)))
            if cost > 0:
                logger.info(
                    "Runware [%s/%s]: %d images, cost=$%.4f",
                    style, model, len(images), cost,
                )

            return [
                img.get("imageURL", "")
                for img in images
                if img.get("imageURL")
            ]

    async def search_photos(
        self,
        query: str,
        count: int = 7,
        style: str = "photographic",
    ) -> list[dict]:
        """Gera imagens no estilo solicitado e retorna no formato padrao do pipeline."""
        urls = await self.generate_image(
            prompt=query,
            style=style,
            width=1080,
            height=1350,
            number_results=count,
        )
        return [
            {
                "url": url,
                "thumbUrl": url,
                "title": query,
                "source": "runware",
            }
            for url in urls
        ]
