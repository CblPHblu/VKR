from fastapi import APIRouter

from app.db.repository.check_repository import CheckRepository
from app.db.session import get_db_session
from app.schemas.history import HistoryItem

router = APIRouter(tags=["history"])


@router.get("/history", response_model=list[HistoryItem])
def get_history() -> list[HistoryItem]:
    session = get_db_session()

    try:
        repository = CheckRepository(session)
        records = repository.get_history()
        return [
            HistoryItem(
                id=record.id,
                prompt=record.prompt,
                original_text=record.original_text,
                filtered_text=record.filtered_text,
                status=record.status,
                category=record.category,
                reason=record.reason,
                provider=record.provider,
                model_name=record.model_name,
                created_at=record.created_at,
            )
            for record in records
        ]
    finally:
        session.close()
