"""
API Routes para Model Selection/Routing
"""
import logging
from fastapi import APIRouter, HTTPException

from app.services.ai.model_router import ModelSelectionEngine, ModelSelectionRequest, ModelSelectionResponse

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/models",
    tags=["Model Selection"],
)


@router.post("/select", response_model=ModelSelectionResponse)
async def select_best_model(request: ModelSelectionRequest):
    """
    Seleciona o melhor modelo (GPT-4 ou Gemini) baseado em critérios.
    
    **Parâmetros:**
    - `document_text` (str, optional): Texto do documento para análise
    - `ocr_quality` (str): "low", "medium", "high"
    - `complexity` (str): "low", "medium", "high"
    - `priority` (str): "accuracy", "speed", "cost"
    
    **Lógica de Seleção:**
    
    🏆 GPT-4-Turbo (Recomendado para Qualidade):
    - Ruído de OCR presente (low/medium)
    - Documento complexo ou não-estruturado
    - Prioridade em **accuracy**
    - Validação lógica rigorosa necessária
    
    ⚡ Gemini 2.0 Flash (Recomendado para Speed/Cost):
    - OCR clean (high)
    - Documento simples e estruturado
    - Prioridade em **speed** ou **cost**
    - Alto volume de requisições
    
    **Retorna:**
    ```json
    {
        "selected_model": "gpt-4-turbo | gemini-2.0-flash",
        "reason": "Explicação da escolha",
        "confidence": 0.85
    }
    ```
    
    **Exemplos:**
    
    Caso 1: Documento complexo com OCR ruim
    ```json
    {
        "document_text": "...",
        "ocr_quality": "low",
        "complexity": "high",
        "priority": "accuracy"
    }
    → Recomendação: GPT-4-Turbo (confidence: 0.92)
    ```
    
    Caso 2: Fatura simples para processamento em massa
    ```json
    {
        "document_text": "...",
        "ocr_quality": "high",
        "complexity": "low",
        "priority": "cost"
    }
    → Recomendação: Gemini 2.0 Flash (confidence: 0.88)
    ```
    
    Caso 3: Documento médio, prioridade em velocidade
    ```json
    {
        "ocr_quality": "medium",
        "complexity": "medium",
        "priority": "speed"
    }
    → Recomendação: Gemini 2.0 Flash (confidence: 0.75)
    ```
    """
    try:
        result = await ModelSelectionEngine.select_model(request)
        logger.info(f"✅ Model selected: {result.selected_model} (confidence: {result.confidence:.2%})")
        return result
    except Exception as e:
        logger.error(f"❌ Error selecting model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", tags=["Health"])
async def model_router_health():
    """Verifica disponibilidade do Model Router"""
    return {
        "status": "ok",
        "service": "model-selection-router",
        "available_models": ["gpt-4-turbo", "gemini-2.0-flash"],
        "selection_criteria": ["ocr_quality", "complexity", "priority"],
    }
