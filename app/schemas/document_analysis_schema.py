from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ========================================
# 📋 EXTRACTION SCHEMAS
# ========================================
class SimpleInvoiceItem(BaseModel):
    """Item extraído da fatura"""
    description: Optional[str] = Field(None, description="Descrição do item")
    quantity: Optional[float] = Field(None, description="Quantidade")
    unit_price: Optional[float] = Field(None, description="Preço unitário")
    total: Optional[float] = Field(None, description="Total do item")


class SimpleSupplier(BaseModel):
    """Informações do fornecedor"""
    name: Optional[str] = Field(None, description="Nome do fornecedor")
    tax_id: Optional[str] = Field(None, description="CNPJ/CPF/Tax ID")


class SimpleFinancialSummary(BaseModel):
    """Resumo financeiro"""
    subtotal: Optional[float] = Field(None, description="Subtotal")
    tax_amount: Optional[float] = Field(None, description="Total de impostos")
    discount: Optional[float] = Field(None, description="Desconto")
    total: Optional[float] = Field(None, description="Total")
    currency: Optional[str] = Field(None, description="Moeda (USD, BRL, EUR, AOA)")


class SimpleCompliance(BaseModel):
    """Conformidade e recomendações"""
    potential_fraud_flags: List[str] = Field(default_factory=list, description="Bandeiras de fraude")
    recommendations: List[str] = Field(default_factory=list, description="Recomendações")


class SimpleDocumentAnalysis(BaseModel):
    """Análise completa de documento — compatível com output do GPT-4.1-mini"""
    document_type: str = Field(..., description="invoice | receipt | unknown")
    invoice_number: Optional[str] = Field(None, description="Número da fatura")
    issue_date: Optional[str] = Field(None, description="Data de emissão (YYYY-MM-DD)")
    due_date: Optional[str] = Field(None, description="Data de vencimento (YYYY-MM-DD)")
    confidence: Optional[float] = Field(None, ge=0, le=1, description="Confiança global (0 a 1)")
    supplier: SimpleSupplier = Field(..., description="Informações do fornecedor")
    financial_summary: SimpleFinancialSummary = Field(..., description="Resumo financeiro")
    items: List[SimpleInvoiceItem] = Field(default_factory=list, description="Itens extraídos")
    compliance: SimpleCompliance = Field(..., description="Verificações de conformidade")


class TokenUsage(BaseModel):
    """Uso de tokens da chamada à API"""
    input: Optional[int] = Field(None, description="Tokens de entrada")
    output: Optional[int] = Field(None, description="Tokens de saída")
    total: Optional[int] = Field(None, description="Total de tokens")


# ========================================
# REQUEST & RESPONSE
# ========================================
class DocumentAnalysisRequest(BaseModel):
    """Request para análise de documento via texto"""
    texto: Optional[str] = None
    arquivo_base64: Optional[str] = None
    mime_type: Optional[str] = "application/pdf"
    document_type: Optional[str] = Field("invoice", description="Tipo de documento esperado")


class DocumentAnalysisResponse(BaseModel):
    """Response padronizada da análise de documento"""
    status: str = Field(..., description="success ou error")
    timestamp: str = Field(..., description="Timestamp UTC da análise")
    analysis: SimpleDocumentAnalysis = Field(..., description="Análise estruturada")
    model: str = Field(..., description="Modelo utilizado")
    file_type: Optional[str] = Field(None, description="MIME type do ficheiro (se aplicável)")
    document_type: Optional[str] = Field(None, description="Tipo de documento")
    tokens_used: Optional[TokenUsage] = Field(None, description="Consumo de tokens")

    model_config = ConfigDict(from_attributes=True)
