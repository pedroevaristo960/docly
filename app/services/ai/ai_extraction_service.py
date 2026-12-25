import logging
from typing import Any, Dict, Optional

from app.core.errors import AIResponseError
from app.services.ai.model_router import ModelRouter
from app.services.ai.prompt_builder import PromptBuilder
from app.services.ai.validators import JSONValidator

logger = logging.getLogger(__name__)


class AIExtractionPipeline:
    """Constrói o prompt, chama o modelo e valida o JSON, repetindo se for inválido."""

    MAX_ATTEMPTS = 3

    def __init__(self):
        self.prompt_builder = PromptBuilder()
        self.model_router = ModelRouter()
        self.validator = JSONValidator()

    async def process_document(
        self,
        ocr_text: str,
        doc_type: str = "invoice",
        model_type: str = "cost-optimized",
        context_history: str = "",
        user_feedback: str = "",
        image_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        base_prompt = self.prompt_builder.build_prompt(
            ocr_text=ocr_text, context_history=context_history, user_feedback=user_feedback
        )
        prompt = base_prompt
        tokens_used = 0

        for attempt in range(1, self.MAX_ATTEMPTS + 1):
            # Falhas do fornecedor propagam-se logo: o SDK já repete as transitórias.
            raw_response, tokens = await self.model_router.call_model(
                prompt, model_type=model_type, image_url=image_url
            )
            tokens_used += tokens

            is_valid, parsed, error = self.validator.validate(raw_response, doc_type)
            if is_valid:
                return {
                    "structured_json": parsed.model_dump(),
                    "confidence": parsed.confidence,
                    "model_used": self.model_router.MODELS[model_type],
                    "tokens_used": tokens_used,
                    "status": "success",
                }

            logger.warning("Extração inválida (tentativa %d/%d): %s", attempt, self.MAX_ATTEMPTS, error)
            prompt = (
                f"{base_prompt}\n\n"
                f"IMPORTANT: Your previous attempt failed validation with the following error:\n{error}\n"
                f"Please carefully fix the JSON output to comply with the required schema."
            )

        raise AIResponseError("A IA não devolveu dados válidos. Tenta novamente")
