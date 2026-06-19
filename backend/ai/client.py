from typing import Any

from backend.config import settings
from backend.core.exceptions import AIError
from backend.core.logging import get_logger

logger = get_logger(__name__)


class AIClient:
    """Unified client for multiple LLM providers."""

    PROVIDERS = {"openai", "anthropic", "google"}

    def __init__(self, provider: str | None = None):
        self.provider = (provider or settings.default_ai_provider).lower()
        if self.provider not in self.PROVIDERS:
            raise AIError(f"Unknown AI provider: {self.provider}")

        self._client = None
        self.model = self._get_model()

    def _get_model(self) -> str:
        if self.provider == "openai":
            return settings.openai_model
        elif self.provider == "anthropic":
            return settings.anthropic_model
        elif self.provider == "google":
            return settings.google_model
        return "gpt-4o-mini"

    @property
    def client(self):
        if self._client is None:
            self._client = self._init_client()
        return self._client

    def _init_client(self):
        if self.provider == "openai":
            import openai

            kwargs = {"api_key": settings.openai_api_key}
            if settings.openai_base_url:
                kwargs["base_url"] = settings.openai_base_url
            return openai.AsyncOpenAI(**kwargs)
        elif self.provider == "anthropic":
            import anthropic

            return anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        elif self.provider == "google":
            import google.generativeai as genai

            genai.configure(api_key=settings.google_api_key)
            return genai
        return None

    async def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 2000,
        json_mode: bool = False,
    ) -> str:
        """Send a completion request to the configured LLM."""
        logger.debug(
            "ai_request",
            provider=self.provider,
            model=self.model,
            prompt_length=len(prompt),
        )

        try:
            if self.provider == "openai":
                return await self._openai_complete(
                    prompt, system_prompt, temperature, max_tokens, json_mode
                )
            elif self.provider == "anthropic":
                return await self._anthropic_complete(
                    prompt, system_prompt, temperature, max_tokens
                )
            elif self.provider == "google":
                return await self._google_complete(prompt, system_prompt, temperature, max_tokens)
        except Exception as e:
            logger.error("ai_request_failed", provider=self.provider, error=str(e))
            raise AIError(f"AI request failed: {e}") from e

        raise AIError("No AI provider configured")

    async def _openai_complete(
        self,
        prompt: str,
        system_prompt: str | None,
        temperature: float,
        max_tokens: int,
        json_mode: bool,
    ) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        response = await self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content or ""

    async def _anthropic_complete(
        self,
        prompt: str,
        system_prompt: str | None,
        temperature: float,
        max_tokens: int,
    ) -> str:
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt or "",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text if response.content else ""

    async def _google_complete(
        self,
        prompt: str,
        system_prompt: str | None,
        temperature: float,
        max_tokens: int,
    ) -> str:
        model = self.client.GenerativeModel(self.model)
        generation_config = self.client.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        content = prompt
        if system_prompt:
            content = f"{system_prompt}\n\n{prompt}"

        response = await model.generate_content_async(
            content,
            generation_config=generation_config,
        )
        return response.text or ""
