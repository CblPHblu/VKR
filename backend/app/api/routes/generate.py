from fastapi import APIRouter

from app.db.repository.check_repository import CheckRepository
from app.db.session import get_db_session
from app.schemas.generate import GenerateRequest, GenerateResponse
from app.services.generation_service import GenerationService

router = APIRouter(tags=["generation"])


@router.post("/generate", response_model=GenerateResponse)
def generate_response(payload: GenerateRequest) -> GenerateResponse:
    session = get_db_session()

    try:
        generation_service = GenerationService(
            repository=CheckRepository(session),
            session=session,
        )
        return generation_service.generate(payload.prompt, payload.provider)
    finally:
        session.close()
