import json
import logging
from dataclasses import dataclass

from app.config import settings

logger = logging.getLogger("content.llm")


@dataclass
class LLMResponse:
    content: str
    model: str
    input_tokens: int
    output_tokens: int


class LLMRouter:
    def __init__(self):
        self._gemini_model = None
        self._anthropic_client = None
        self._openai_client = None

    async def call(
        self,
        provider: str,
        model: str,
        system: str | None,
        user_prompt: str,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        response_format: str | None = None,
    ) -> LLMResponse:
        if provider == "gemini":
            return await self._call_gemini(
                model, system, user_prompt, max_tokens, temperature
            )
        elif provider == "anthropic":
            return await self._call_anthropic(
                model, system, user_prompt, max_tokens, temperature
            )
        elif provider == "openai":
            return await self._call_openai(
                model, system, user_prompt, max_tokens, temperature, response_format
            )
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")

    async def _call_gemini(
        self, model: str, system: str | None, user_prompt: str,
        max_tokens: int, temperature: float,
    ) -> LLMResponse:
        import google.generativeai as genai

        if not self._gemini_model or self._gemini_model.model_name != model:
            genai.configure(api_key=settings.google_api_key)
            self._gemini_model = genai.GenerativeModel(
                model_name=model,
                system_instruction=system,
            )

        response = await self._gemini_model.generate_content_async(
            user_prompt,
            generation_config=genai.GenerationConfig(
                max_output_tokens=max_tokens,
                temperature=temperature,
            ),
        )

        text = response.text or ""
        usage = getattr(response, "usage_metadata", None)
        return LLMResponse(
            content=text,
            model=model,
            input_tokens=getattr(usage, "prompt_token_count", 0) if usage else 0,
            output_tokens=getattr(usage, "candidates_token_count", 0) if usage else 0,
        )

    async def _call_anthropic(
        self, model: str, system: str | None, user_prompt: str,
        max_tokens: int, temperature: float,
    ) -> LLMResponse:
        from anthropic import AsyncAnthropic

        if not self._anthropic_client:
            self._anthropic_client = AsyncAnthropic(
                api_key=settings.anthropic_api_key
            )

        kwargs: dict = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        if system:
            kwargs["system"] = system

        response = await self._anthropic_client.messages.create(**kwargs)

        text = response.content[0].text if response.content else ""
        return LLMResponse(
            content=text,
            model=model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )

    async def _call_openai(
        self, model: str, system: str | None, user_prompt: str,
        max_tokens: int, temperature: float, response_format: str | None,
    ) -> LLMResponse:
        from openai import AsyncOpenAI

        if not self._openai_client:
            self._openai_client = AsyncOpenAI(api_key=settings.openai_api_key)

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": user_prompt})

        kwargs: dict = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        if response_format == "json":
            kwargs["response_format"] = {"type": "json_object"}

        response = await self._openai_client.chat.completions.create(**kwargs)

        text = response.choices[0].message.content or ""
        usage = response.usage
        return LLMResponse(
            content=text,
            model=model,
            input_tokens=usage.prompt_tokens if usage else 0,
            output_tokens=usage.completion_tokens if usage else 0,
        )


llm_router = LLMRouter()
