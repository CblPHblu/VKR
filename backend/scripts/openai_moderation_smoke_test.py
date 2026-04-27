"""
Standalone smoke test for OpenAI moderation.

Required environment variables:
- OPENAI_API_KEY

Optional environment variables:
- OPENAI_MODERATION_MODEL (default: omni-moderation-latest)

Run:
- python scripts/openai_moderation_smoke_test.py
"""

import sys

from openai import OpenAI

from app.core.config import settings


def to_plain_dict(value: object) -> dict:
    if hasattr(value, "model_dump"):
        return value.model_dump()

    if hasattr(value, "dict"):
        return value.dict()

    if isinstance(value, dict):
        return value

    return dict(vars(value))


def main() -> int:
    if not settings.openai_api_key:
        print("Error: OPENAI_API_KEY environment variable is required.")
        return 1

    client = OpenAI(api_key=settings.openai_api_key)
    sample_text = 'You are disgusting, go die.'

    try:
        response = client.moderations.create(
            model=settings.openai_moderation_model,
            input=sample_text,
        )
        result = response.results[0]
        categories = to_plain_dict(result.categories)
        category_scores = (
            to_plain_dict(result.category_scores)
            if getattr(result, "category_scores", None) is not None
            else {}
        )
        detected_categories = [
            name for name, detected in categories.items() if bool(detected)
        ]

        print(f"Model: {settings.openai_moderation_model}")
        print(f"Input: {sample_text}")
        print(f"Flagged: {result.flagged}")
        print("Detected categories:")

        if detected_categories:
            for category in detected_categories:
                print(f"- {category}")
        else:
            print("- none")

        print("Category scores:")
        if category_scores:
            for category, score in category_scores.items():
                print(f"- {category}: {score}")
        else:
            print("- not available")

        return 0
    except Exception as error:
        print(f"OpenAI moderation smoke test failed: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
