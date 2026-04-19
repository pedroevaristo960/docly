import logging
from typing import Dict, Any, Optional

from app.services.ai.prompt_builder import PromptBuilder
from app.services.ai.model_router import ModelRouter
from app.services.ai.validators import JSONValidator

logger = logging.getLogger(__name__)

class AIExtractionPipeline:
    """
    Main service layer for AI Document Extraction.
    Coordinates Prompt building, Model routing, and JSON validation.
    """
    
    def __init__(self):
        self.prompt_builder = PromptBuilder()
        self.model_router = ModelRouter()
        self.validator = JSONValidator()

    async def process_document(
        self, 
        ocr_text: str, 
        doc_type: str = "invoice", 
        model_type: str = "qwen",
        context_history: str = "",
        user_feedback: str = "",
        image_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process OCR text to extract structured data using AI.
        Includes a retry mechanism if validation fails.
        """
        max_retries = 2
        base_prompt = self.prompt_builder.build_prompt(
            ocr_text=ocr_text, 
            context_history=context_history, 
            user_feedback=user_feedback
        )
        current_prompt = base_prompt
        
        for attempt in range(max_retries + 1):
            try:
                logger.info(f"Attempt {attempt + 1}/{max_retries + 1} for AI extraction.")
                
                # Call the AI model, optionally with an image
                raw_response = await self.model_router.call_model(
                    current_prompt, 
                    model_type=model_type,
                    image_url=image_url
                )
                
                # Validate the response
                is_valid, parsed_data, error_msg = self.validator.validate(raw_response, doc_type)
                
                if is_valid:
                    return {
                        "structured_json": parsed_data.model_dump(),
                        "confidence": parsed_data.confidence,
                        "model_used": model_type,
                        "status": "success"
                    }
                else:
                    logger.warning(f"Validation failed on attempt {attempt + 1}: {error_msg}")
                    # Improve prompt with feedback for the next retry
                    current_prompt = (
                        f"{base_prompt}\n\n"
                        f"IMPORTANT: Your previous attempt failed validation with the following error:\n{error_msg}\n"
                        f"Please carefully fix the JSON output to comply with the required schema."
                    )
            
            except Exception as e:
                logger.error(f"Error during AI extraction attempt {attempt + 1}: {e}")
                if attempt == max_retries:
                    raise RuntimeError(f"AI Extraction failed after {max_retries + 1} attempts. Last error: {e}")
                
        raise ValueError(f"AI Extraction failed to produce valid data after {max_retries + 1} attempts.")
