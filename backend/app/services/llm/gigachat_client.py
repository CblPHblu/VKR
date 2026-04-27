from gigachat import GigaChat

from app.core.config import settings


class GigaChatClient:
    """Minimal GigaChat client wrapper."""

    def generate(self, prompt: str) -> str:
        credentials = settings.gigachat_credentials
        if not credentials:
            raise RuntimeError("GIGACHAT_CREDENTIALS environment variable is required.")

        client_kwargs = {
            "credentials": credentials,
            "scope": settings.gigachat_scope,
            "verify_ssl_certs": False,
        }

        if settings.gigachat_model:
            client_kwargs["model"] = settings.gigachat_model

        with GigaChat(**client_kwargs) as client:
            response = client.chat(prompt)
            return response.choices[0].message.content
