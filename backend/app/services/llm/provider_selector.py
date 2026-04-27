from dataclasses import dataclass

from app.core.config import settings
from app.services.llm.gigachat_client import GigaChatClient
from app.services.llm.xai_client import XAIClient


@dataclass
class GenerationResult:
    text: str
    provider: str
    model_name: str


def generate_with_provider(prompt: str, provider: str | None = None) -> GenerationResult:
    resolved_provider = (provider or settings.default_llm_provider).lower()

    if resolved_provider == "gigachat":
        client = GigaChatClient()
        return GenerationResult(
            text=client.generate(prompt),
            provider="gigachat",
            model_name=settings.gigachat_model or "gigachat",
        )

    if resolved_provider == "grok":
        client = XAIClient()
        return GenerationResult(
            text=client.generate(prompt),
            provider="grok",
            model_name=settings.xai_model,
        )

    raise ValueError(f"Unsupported provider: {resolved_provider}")
