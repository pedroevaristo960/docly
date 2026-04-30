import os
import logging
from abc import ABC, abstractmethod
import json
from typing import Optional, Dict, Any, Literal
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# ========================================
# 🤖 MODEL SELECTION SCHEMA
# ========================================
class ModelSelectionRequest(BaseModel):
    """Request para seleção de modelo"""
    document_text: Optional[str] = Field(None, description="Texto do documento")
    ocr_quality: Literal["low", "medium", "high"] = Field("medium", description="Qualidade do OCR")
    complexity: Literal["low", "medium", "high"] = Field("medium", description="Complexidade do documento")
    priority: Literal["accuracy", "speed", "cost"] = Field("accuracy", description="Prioridade")


class ModelSelectionResponse(BaseModel):
    """Response da seleção de modelo"""
    selected_model: Literal["gpt-4.1-mini", "gpt-4-turbo", "gemini-2.0-flash"] = Field(..., description="Modelo selecionado")
    reason: str = Field(..., description="Explicação da escolha")
    confidence: float = Field(..., ge=0, le=1, description="Confiança da seleção")


# ========================================
# 🧠 MODEL SELECTION ENGINE
# ========================================
class ModelSelectionEngine:
    """
    Engine para selecionar o melhor modelo baseado em critérios de negócio.
    
    REGRAS DE SELEÇÃO:
    
    Use GPT-4-Turbo (melhor qualidade) se:
    - Documento é complexo ou não-estruturado
    - Precisão financeira é crítica
    - Ruído de OCR está presente
    - Validação lógica é rigorosa
    
    Use Gemini Flash (rápido/barato) se:
    - Documento é simples e limpo
    - Processamento em alto volume
    - Otimização de custo é prioridade
    - Requisição é baixo risco
    """
    
    # Pesos para cada fator
    WEIGHTS = {
        "ocr_quality": 0.25,      # Qualidade do OCR
        "complexity": 0.30,       # Complexidade do documento
        "priority": 0.45,         # Prioridade do usuário (mais importante)
    }
    
    @classmethod
    async def select_model(cls, request: ModelSelectionRequest) -> ModelSelectionResponse:
        """
        Seleciona o melhor modelo baseado em critérios.
        
        Args:
            request: ModelSelectionRequest com parâmetros
            
        Returns:
            ModelSelectionResponse com modelo selecionado e razão
        """
        
        # Calcular pontuação para GPT-4 (accuracy bias)
        gpt4_score = cls._calculate_gpt4_score(request)
        
        # Calcular pontuação para Gemini (speed/cost bias)
        gemini_score = cls._calculate_gemini_score(request)
        
        # Selecionar o modelo com score mais alto
        if gpt4_score >= gemini_score:
            selected_model = "gpt-4-turbo"
            confidence = gpt4_score / (gpt4_score + gemini_score)
            reason = cls._generate_gpt4_reason(request, gpt4_score)
        else:
            selected_model = "gemini-2.0-flash"
            confidence = gemini_score / (gpt4_score + gemini_score)
            reason = cls._generate_gemini_reason(request, gemini_score)
        
        logger.info(f"📊 Model Selection: {selected_model} | GPT4: {gpt4_score:.2f} vs Gemini: {gemini_score:.2f}")
        
        return ModelSelectionResponse(
            selected_model=selected_model,
            reason=reason,
            confidence=confidence
        )
    
    @classmethod
    def _calculate_gpt4_score(cls, req: ModelSelectionRequest) -> float:
        """Calcula pontuação para GPT-4 (favorece qualidade)"""
        score = 0.0
        
        # OCR Quality: ruim → favor GPT-4
        ocr_scores = {"low": 0.8, "medium": 0.4, "high": 0.1}
        score += ocr_scores.get(req.ocr_quality, 0.4) * cls.WEIGHTS["ocr_quality"]
        
        # Complexity: complexo → favor GPT-4
        complexity_scores = {"low": 0.2, "medium": 0.5, "high": 0.9}
        score += complexity_scores.get(req.complexity, 0.5) * cls.WEIGHTS["complexity"]
        
        # Priority: accuracy → favor GPT-4
        priority_scores = {"accuracy": 0.9, "speed": 0.3, "cost": 0.1}
        score += priority_scores.get(req.priority, 0.5) * cls.WEIGHTS["priority"]
        
        return score
    
    @classmethod
    def _calculate_gemini_score(cls, req: ModelSelectionRequest) -> float:
        """Calcula pontuação para Gemini (favorece speed/cost)"""
        score = 0.0
        
        # OCR Quality: bom → favor Gemini
        ocr_scores = {"low": 0.2, "medium": 0.6, "high": 0.9}
        score += ocr_scores.get(req.ocr_quality, 0.6) * cls.WEIGHTS["ocr_quality"]
        
        # Complexity: simples → favor Gemini
        complexity_scores = {"low": 0.9, "medium": 0.5, "high": 0.1}
        score += complexity_scores.get(req.complexity, 0.5) * cls.WEIGHTS["complexity"]
        
        # Priority: speed/cost → favor Gemini
        priority_scores = {"accuracy": 0.1, "speed": 0.7, "cost": 0.9}
        score += priority_scores.get(req.priority, 0.5) * cls.WEIGHTS["priority"]
        
        return score
    
    @classmethod
    def _generate_gpt4_reason(cls, req: ModelSelectionRequest, score: float) -> str:
        """Gera explicação para seleção de GPT-4"""
        reasons = []
        
        if req.ocr_quality == "low":
            reasons.append("OCR noise detected → GPT-4 is more robust")
        
        if req.complexity == "high":
            reasons.append("High complexity → Requires GPT-4 reasoning")
        
        if req.priority in ["accuracy", "accuracy"]:
            reasons.append("Accuracy prioritized → GPT-4 is more reliable")
        
        if not reasons:
            reasons.append("GPT-4 selected for better quality")
        
        return "; ".join(reasons)
    
    @classmethod
    def _generate_gemini_reason(cls, req: ModelSelectionRequest, score: float) -> str:
        """Gera explicação para seleção de Gemini"""
        reasons = []
        
        if req.ocr_quality == "high":
            reasons.append("High OCR quality → Gemini is sufficient")
        
        if req.complexity == "low":
            reasons.append("Low complexity → Gemini handles well")
        
        if req.priority in ["speed", "cost"]:
            reasons.append(f"{req.priority.capitalize()} prioritized → Gemini is optimal")
        
        if not reasons:
            reasons.append("Gemini selected for cost efficiency")
        
        return "; ".join(reasons)


# ========================================
# 🤖 AI PROVIDERS (Existente)
# ========================================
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
            
            # Use OPENAI_API_KEY for OpenAI models, HF_TOKEN for HuggingFace models
            api_key = os.getenv("OPENAI_API_KEY") or os.getenv("HF_TOKEN", "dummy_key")
            base_url = os.getenv("AI_BASE_URL")  # None = use default OpenAI URL
            
            kwargs = {"api_key": api_key}
            if base_url:
                kwargs["base_url"] = base_url
            
            self.client = AsyncOpenAI(**kwargs)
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
        "fast-model": "gpt-4.1-mini",
        "accurate-model": "gpt-4-turbo",
        "cost-optimized": "gpt-4.1-mini",
        "qwen": "Qwen/Qwen2.5-VL-7B-Instruct:hyperbolic",
    }
    
    def __init__(self):
        self.provider = OpenAILikeProvider()
        
    async def call_model(self, prompt: str, model_type: str = "cost-optimized", image_url: Optional[str] = None) -> str:
        """
        Routes the prompt (and optional image) to the selected model type.
        Default: cost-optimized (gpt-4.1-mini)
        """
        target_model = self.MODELS.get(model_type, "gpt-4.1-mini")
        logger.info(f"Routing request to model: {target_model} (type: {model_type})")
        
        return await self.provider.generate_response(prompt, target_model, image_url=image_url)
