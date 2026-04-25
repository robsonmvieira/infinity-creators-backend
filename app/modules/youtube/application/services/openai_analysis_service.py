import json
import logging

import tiktoken
from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger("youtube.openai")


class OpenAIAnalysisService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.model

    async def summarize_video(self, transcript: str, title: str = "") -> str:
        chunks = self._split_into_chunks(transcript, max_tokens=12000)

        if len(chunks) == 1:
            return await self._summarize_single(chunks[0], title)

        partial_summaries = []
        for i, chunk in enumerate(chunks):
            summary = await self._summarize_single(
                chunk, f"{title} (parte {i + 1}/{len(chunks)})"
            )
            partial_summaries.append(summary)

        combined = "\n\n".join(partial_summaries)
        return await self._summarize_single(combined, f"{title} (resumo final)")

    async def analyze_comments(
        self, comments: list[str], video_title: str
    ) -> dict:
        if not comments:
            return {"message": "Nenhum comentario encontrado para analise"}

        comments_text = "\n".join(f"- {c}" for c in comments[:80])

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Voce e um analista de sentimento e engajamento de audiencia. "
                        "Analise os comentarios do video e retorne um JSON com: "
                        "sentiment_overview (positivo/negativo/misto), "
                        "main_themes (lista dos 5 principais temas discutidos), "
                        "audience_pain_points (dores e problemas mencionados), "
                        "content_ideas (ideias de conteudo derivadas dos comentarios), "
                        "engagement_level (alto/medio/baixo com justificativa). "
                        "Responda APENAS com JSON valido, sem markdown."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Video: {video_title}\n\n"
                        f"Comentarios:\n{comments_text}"
                    ),
                },
            ],
            temperature=0.3,
        )

        raw = response.choices[0].message.content or "{}"
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("Failed to parse comment analysis JSON")
            return {"raw_analysis": raw}

    async def _summarize_single(self, text: str, title: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Voce e um especialista em resumir conteudo de video para "
                        "criacao de posts em redes sociais. Faca um resumo detalhado "
                        "e estruturado do conteudo, destacando: pontos principais, "
                        "insights valiosos, frases de impacto e possiveis temas para "
                        "posts e reels. Responda em portugues."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Titulo: {title}\n\nTranscricao:\n{text}",
                },
            ],
            temperature=0.4,
        )
        return response.choices[0].message.content or ""

    @staticmethod
    def _split_into_chunks(text: str, max_tokens: int = 12000) -> list[str]:
        try:
            enc = tiktoken.encoding_for_model("gpt-4o-mini")
        except Exception:
            enc = tiktoken.get_encoding("cl100k_base")

        tokens = enc.encode(text)
        if len(tokens) <= max_tokens:
            return [text]

        chunks = []
        for i in range(0, len(tokens), max_tokens):
            chunk_tokens = tokens[i : i + max_tokens]
            chunks.append(enc.decode(chunk_tokens))
        return chunks
