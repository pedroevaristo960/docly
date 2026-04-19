import os
import logging
from abc import ABC, abstractmethod
import json
from typing import Optional

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    @abstractmethod
    async def generate_response(self, prompt: str, model: str, image_url: Optional[str] = None) -> str:
        """Generate response from the AI model, optionally including an image."""
        pass

class OpenAILikeProvider(AIProvider):
    """
    Generic provider for OpenAI compatible APIs.
    Now optimized for HuggingFace Router and Vision Models.
    """
    def __init__(self):
        # We try to import openai here to avoid crashing if it's not installed
        try:
            from openai import AsyncOpenAI
            
            # Uses HF_TOKEN by default (HuggingFace), falls back to OPENAI_API_KEY
            api_key = os.getenv("HF_TOKEN") or os.getenv("OPENAI_API_KEY", "dummy_key")
            # Default to HuggingFace router URL
            base_url = os.getenv("AI_BASE_URL", "https://router.huggingface.co/v1")
            
            self.client = AsyncOpenAI(
                api_key=api_key,
                base_url=base_url
            )
        except ImportError:
            logger.warning("openai package not installed. OpenAILikeProvider will fail if used.")
            self.client = None

    async def generate_response(self, prompt: str, model: str, image_url: Optional[str] = None) -> str:
        if not self.client:
            raise RuntimeError("OpenAI client is not initialized. Please install 'openai'.")
            
        try:
            # Format message content based on whether an image is provided
            if image_url:
                content = [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            else:
                content = prompt

            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "user", "content": content}
                ],
                temperature=0.0, # low temperature for more deterministic JSON extraction
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error calling AI API: {e}")
            # Mock fallback if key is invalid, just for development/testing
            if "dummy_key" in (os.getenv("HF_TOKEN", "") or os.getenv("OPENAI_API_KEY", "dummy_key")):
                logger.warning("Using mock response due to dummy API key.")
                return self._mock_response()
            raise e
            
    def _mock_response(self) -> str:
        return json.dumps({
            "document_type": "invoice",
            "supplier_name": "Mock Vendor Ltd",
            "invoice_number": "MOCK-123",
            "invoice_date": "2023-10-27",
            "currency": "USD",
            "subtotal": 100.00,
            "tax": 5.50,
            "discount": 0.0,
            "total": 105.50,
            "items": [
                {
                    "description": "Mock Item 1",
                    "quantity": 2,
                    "unit_price": 50.00,
                    "total": 100.00
                }
            ],
            "validation": {
                "math_consistency": True,
                "items_sum_matches_total": True,
                "ocr_quality": "high"
            },
            "confidence": 0.95,
            "confidence_reason": "Clean OCR, all totals match perfectly.",
            "learning_signals": {
                "new_patterns_detected": ["Standard USD layout"],
                "corrections_applied": []
            }
        })

class ModelRouter:
    """
    Routes requests to appropriate AI models.
    """
    
    # Pre-defined model configurations
    MODELS = {
        "fast-model": "gpt-3.5-turbo",
        "accurate-model": "gpt-4-turbo",
        "qwen": "Qwen/Qwen2.5-VL-7B-Instruct:hyperbolic"
    }
    
    def __init__(self):
        self.provider = OpenAILikeProvider()
        
    async def call_model(self, prompt: str, model_type: str = "qwen", image_url: Optional[str] = None) -> str:
        """
        Routes the prompt (and optional image) to the selected model type.
        """
        target_model = self.MODELS.get(model_type, "Qwen/Qwen2.5-VL-7B-Instruct:hyperbolic")
        logger.info(f"Routing request to model: {target_model} (type: {model_type})")
        
        return await self.provider.generate_response(prompt, target_model, image_url=image_url)
