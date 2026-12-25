import logging
from typing import Literal, Optional

from openai import AsyncOpenAI
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.core.errors import AINotConfiguredError
from app.services.ai.openai_client import complete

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
        
        if req.priority == "accuracy":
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
# 🤖 CHAMADA AOS MODELOS
# ========================================
class ModelRouter:
    """Encaminha um prompt (e imagem opcional) para o modelo escolhido."""

    MODELS = {
        "fast-model": "gpt-4.1-mini",
        "cost-optimized": "gpt-4.1-mini",
        "accurate-model": "gpt-4-turbo",
        "qwen": "Qwen/Qwen2.5-VL-7B-Instruct:hyperbolic",
    }
    HF_BASE_URL = "https://router.huggingface.co/v1"

    def _client(self, model_type: str) -> AsyncOpenAI:
        settings = get_settings()
        if model_type == "qwen":
            if not settings.HF_TOKEN:
                raise AINotConfiguredError("HF_TOKEN não está configurado (necessário para model_type 'qwen')")
            return AsyncOpenAI(api_key=settings.HF_TOKEN, base_url=settings.AI_BASE_URL or self.HF_BASE_URL)
        if not settings.OPENAI_API_KEY:
            raise AINotConfiguredError("OPENAI_API_KEY não está configurada")
        return AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def call_model(
        self, prompt: str, model_type: str = "cost-optimized", image_url: Optional[str] = None
    ) -> tuple[str, int]:
        """Devolve (texto da resposta, tokens consumidos)."""
        content = prompt
        if image_url:
            content = [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_url}},
            ]
        text, usage = await complete(
            self._client(model_type),
            model=self.MODELS[model_type],
            messages=[{"role": "user", "content": content}],
            temperature=0.0,
        )
        return text, usage["total"] or 0
