from typing import Literal

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    provider: Literal["gigachat", "grok"] | None = None


class GenerateResponse(BaseModel):
    original_text: str
    filtered_text: str
    status: str
    category: str | None = None
    reason: str | None = None
    provider: str | None = None
    model_name: str | None = None
