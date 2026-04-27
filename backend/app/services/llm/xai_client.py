from openai import OpenAI

from app.core.config import settings


class XAIClient:
    """Minimal Grok/xAI client wrapper."""

    def generate(self, prompt: str) -> str:
        if not settings.xai_api_key:
            raise RuntimeError("XAI_API_KEY environment variable is required for Grok.")

        client = OpenAI(
            api_key=settings.xai_api_key,
            base_url=settings.xai_base_url,
        )
        response = client.chat.completions.create(
            model=settings.xai_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant. Answer clearly and directly.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=512,
        )

        if not response.choices or response.choices[0].message is None:
            raise RuntimeError("Grok returned an empty response.")

        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("Grok returned an empty message content.")

        return content
