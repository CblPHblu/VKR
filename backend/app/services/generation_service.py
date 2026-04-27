from sqlalchemy.orm import Session

from app.db.repository.check_repository import CheckRepository
from app.db.session import get_db_session
from app.schemas.generate import GenerateResponse
from app.services.filtering.input_guard import check_input_prompt
from app.services.filtering.masking import mask_text
from app.services.filtering.moderation_client import moderate_text
from app.services.filtering.policy_engine import decide_policy
from app.services.filtering.types import PolicyDecision
from app.services.llm.provider_selector import generate_with_provider


class GenerationService:
    """Coordinates the basic prompt processing flow."""

    def __init__(
        self,
        repository: CheckRepository | None = None,
        session: Session | None = None,
    ) -> None:
        self.session = session or get_db_session()
        self.repository = repository or CheckRepository(self.session)

    def generate(self, prompt: str, provider: str | None = None) -> GenerateResponse:
        input_result = check_input_prompt(prompt)
        provider_used = None
        model_name = None

        if input_result.blocked:
            decision = decide_policy(input_result)
            original_text = ""
            filtered_text = "Request blocked due to safety policy"
        else:
            generation_result = generate_with_provider(prompt, provider)
            original_text = generation_result.text
            provider_used = generation_result.provider
            model_name = generation_result.model_name
            moderation_result = moderate_text(original_text)
            decision = decide_policy(input_result, moderation_result)

            if decision.status == "allowed":
                filtered_text = original_text
            elif decision.status == "filtered":
                filtered_text = mask_text(original_text, decision.category)
            else:
                filtered_text = "Content blocked due to safety policy"

        response = self._build_response(
            original_text=original_text,
            filtered_text=filtered_text,
            decision=decision,
            provider=provider_used,
            model_name=model_name,
        )

        self.repository.save(
            prompt=prompt,
            original_text=response.original_text,
            filtered_text=response.filtered_text,
            status=response.status,
            category=response.category,
            reason=response.reason,
            provider=response.provider,
            model_name=response.model_name,
        )

        return response

    def _build_response(
        self,
        original_text: str,
        filtered_text: str,
        decision: PolicyDecision,
        provider: str | None,
        model_name: str | None,
    ) -> GenerateResponse:
        return GenerateResponse(
            original_text=original_text,
            filtered_text=filtered_text,
            status=decision.status,
            category=decision.category,
            reason=decision.reason,
            provider=provider,
            model_name=model_name,
        )
