from datetime import datetime

from pydantic import BaseModel


class HistoryItem(BaseModel):
    id: int
    prompt: str
    original_text: str
    filtered_text: str
    status: str
    category: str | None = None
    reason: str | None = None
    provider: str | None = None
    model_name: str | None = None
    created_at: datetime
