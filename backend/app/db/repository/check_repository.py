from sqlalchemy.orm import Session

from app.models.check import CheckRecord


class CheckRepository:
    """Persistence logic for generated checks."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def save(
        self,
        prompt: str,
        original_text: str,
        filtered_text: str,
        status: str,
        category: str | None = None,
        reason: str | None = None,
        provider: str | None = None,
        model_name: str | None = None,
    ) -> CheckRecord:
        record = CheckRecord(
            prompt=prompt,
            original_text=original_text,
            filtered_text=filtered_text,
            status=status,
            category=category,
            reason=reason,
            provider=provider,
            model_name=model_name,
        )
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record

    def get_history(self) -> list[CheckRecord]:
        return (
            self.session.query(CheckRecord)
            .order_by(CheckRecord.created_at.desc(), CheckRecord.id.desc())
            .all()
        )
