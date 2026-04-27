from openai import OpenAI

from app.core.config import settings
from app.services.filtering.types import ModerationResult


def _to_plain_dict(value: object) -> dict:
    if hasattr(value, "model_dump"):
        return value.model_dump()

    if hasattr(value, "dict"):
        return value.dict()

    if isinstance(value, dict):
        return value

    return dict(vars(value))


def moderate_text(text: str) -> ModerationResult:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is required.")

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.moderations.create(
        model=settings.openai_moderation_model,
        input=text,
    )
    result = response.results[0]
    categories = _to_plain_dict(result.categories)
    category_scores = (
        _to_plain_dict(result.category_scores)
        if getattr(result, "category_scores", None) is not None
        else {}
    )
    matched_categories = [
        category for category, detected in categories.items() if bool(detected)
    ]

    return ModerationResult(
        flagged=result.flagged,
        categories=categories,
        category_scores=category_scores,
        matched_categories=matched_categories,
    )
