from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from decimal import Decimal


# ========================================
# 📋 SIMPLE EXTRACTION - Schema Minimalista
# ========================================
class SimpleInvoiceItem(BaseModel):
    """Item extraído (schema minimalista)"""
    description: Optional[str] = Field(None, description="Descrição do item")
    quantity: Optional[float] = Field(None, description="Quantidade")
    unit_price: Optional[float] = Field(None, description="Preço unitário")
    total: Optional[float] = Field(None, description="Total do item")


class SimpleSupplier(BaseModel):
    """Informações do fornecedor (schema minimalista)"""
    name: Optional[str] = Field(None, description="Nome do fornecedor")
    tax_id: Optional[str] = Field(None, description="CNPJ/CPF/Tax ID")
    confidence: float = Field(..., ge=0, le=1, description="Confiança (0-1)")


class SimpleFinancialSummary(BaseModel):
    """Resumo financeiro (schema minimalista)"""
    subtotal: Optional[float] = Field(None, description="Subtotal")
    tax_amount: Optional[float] = Field(None, description="Total de impostos")
    discount: Optional[float] = Field(None, description="Desconto")
    total: Optional[float] = Field(None, description="Total")
    currency: Optional[str] = Field(None, description="Moeda (USD, BRL, EUR, etc)")


class SimpleCompliance(BaseModel):
    """Conformidade e recomendações (schema minimalista)"""
    potential_fraud_flags: List[str] = Field(default_factory=list, description="Bandeiras de fraude")
    recommendations: List[str] = Field(default_factory=list, description="Recomendações")


class SimpleDocumentAnalysis(BaseModel):
    """Análise de documento (schema minimalista - NOVO)"""
    document_type: str = Field(..., description="invoice | receipt | unknown")
    supplier: SimpleSupplier = Field(..., description="Informações do fornecedor")
    financial_summary: SimpleFinancialSummary = Field(..., description="Resumo financeiro")
    items: List[SimpleInvoiceItem] = Field(default_factory=list, description="Itens extraídos")
    compliance: SimpleCompliance = Field(..., description="Verificações de conformidade")


# ========================================
# 📋 INVOICE ITEMS - Itens da Fatura (Legado)
# ========================================
class InvoiceItemExtraction(BaseModel):
    """Item extraído da fatura"""
    description: str = Field(..., description="Descrição do item/serviço")
    quantity: float = Field(default=1, description="Quantidade")
    unit_price: float = Field(..., description="Preço unitário")
    total: float = Field(..., description="Total (quantidade × preço unitário)")
    category: Optional[str] = Field(None, description="Categoria do item")
    tax_rate: Optional[float] = Field(None, description="Taxa de imposto se aplicável")
    confidence: float = Field(..., ge=0, le=1, description="Confiança da extração (0-1)")


# ========================================
# 💰 SUPPLIER INFO - Informações do Fornecedor (Legado)
# ========================================
class SupplierInfo(BaseModel):
    """Informações do fornecedor/prestador"""
    name: str = Field(..., description="Nome do fornecedor")
    tax_id: Optional[str] = Field(None, description="CNPJ/CPF/Tax ID")
    email: Optional[str] = Field(None)
    phone: Optional[str] = Field(None)
    address: Optional[str] = Field(None)
    confidence: float = Field(..., ge=0, le=1)


# ========================================
# 📅 INVOICE DATES - Datas da Fatura
# ========================================
class InvoiceDateInfo(BaseModel):
    """Informações de datas"""
    issue_date: Optional[str] = Field(None, description="Data de emissão (ISO 8601)")
    due_date: Optional[str] = Field(None, description="Data de vencimento (ISO 8601)")
    payment_terms: Optional[str] = Field(None, description="Termos de pagamento (ex: 30 dias)")
    confidence: float = Field(..., ge=0, le=1)


# ========================================
# 💵 FINANCIAL SUMMARY - Resumo Financeiro
# ========================================
class FinancialSummary(BaseModel):
    """Resumo dos valores financeiros"""
    currency: str = Field(default="USD", description="Moeda (USD, BRL, EUR, etc)")
    subtotal: float = Field(..., description="Subtotal antes de impostos")
    tax_amount: float = Field(default=0, description="Total de impostos")
    discount_amount: float = Field(default=0, description="Desconto aplicado")
    total: float = Field(..., description="Total final")
    tax_rate: Optional[float] = Field(None, description="Taxa de imposto (se única)")
    confidence: float = Field(..., ge=0, le=1)


# ========================================
# 🔍 DATA QUALITY - Qualidade dos Dados
# ========================================
class DataQuality(BaseModel):
    """Análise de qualidade dos dados extraídos"""
    overall_score: float = Field(..., ge=0, le=100, description="Score geral (0-100)")
    completeness: float = Field(..., ge=0, le=100, description="Quantos campos foram preenchidos")
    consistency: float = Field(..., ge=0, le=100, description="Consistência dos dados")
    format_compliance: float = Field(..., ge=0, le=100, description="Conformidade com formato padrão")
    issues: List[str] = Field(default=[], description="Problemas encontrados")


# ========================================
# ⚠️ COMPLIANCE & RULES - Conformidade
# ========================================
class ComplianceCheck(BaseModel):
    """Verificações de conformidade e regras"""
    has_required_fields: bool = Field(..., description="Possui todos os campos obrigatórios")
    potential_fraud_flags: List[str] = Field(default=[], description="Possíveis sinais de fraude")
    missing_information: List[str] = Field(default=[], description="Informações faltando")
    suspicious_patterns: List[str] = Field(default=[], description="Padrões suspeitos")
    recommendations: List[str] = Field(default=[], description="Recomendações de ação")


# ========================================
# 📊 DOCUMENT ANALYSIS RESULT - Resultado Final
# ========================================
class DocumentAnalysisResult(BaseModel):
    """Análise profissional estruturada de fatura"""
    
    # Informações básicas
    document_type: str = Field(..., description="Tipo de documento identificado")
    extracted_invoice_number: Optional[str] = Field(None, description="Número da fatura")
    confidence_overall: float = Field(..., ge=0, le=1, description="Confiança geral (0-1)")
    
    # Dados estruturados
    supplier: SupplierInfo = Field(..., description="Informações do fornecedor")
    dates: InvoiceDateInfo = Field(..., description="Informações de datas")
    financial_summary: FinancialSummary = Field(..., description="Resumo financeiro")
    items: List[InvoiceItemExtraction] = Field(..., description="Itens da fatura")
    
    # Análise de qualidade
    quality_assessment: DataQuality = Field(..., description="Avaliação de qualidade")
    compliance: ComplianceCheck = Field(..., description="Verificações de conformidade")
    
    # Texto e contexto
    raw_text: str = Field(..., description="Texto bruto extraído do documento")
    document_summary: str = Field(..., description="Resumo executivo do documento")
    
    # Metadata
    processing_notes: Optional[str] = Field(None, description="Notas adicionais do processamento")
    ocr_quality: Optional[float] = Field(None, ge=0, le=1, description="Qualidade do OCR")


# ========================================
# REQUEST & RESPONSE
# ========================================
class DocumentAnalysisRequest(BaseModel):
    """Request para análise de documento"""
    texto: Optional[str] = None
    arquivo_base64: Optional[str] = None
    mime_type: Optional[str] = "application/pdf"
    document_type: Optional[str] = Field("invoice", description="Tipo de documento esperado")


class DocumentAnalysisResponse(BaseModel):
    """Response da análise de documento"""
    status: str = Field(..., description="success ou error")
    timestamp: datetime = Field(..., description="Timestamp da análise")
    analysis: DocumentAnalysisResult = Field(..., description="Análise estruturada")
    model: str = Field(..., description="Modelo utilizado (gemini-1.5-pro)")
    file_type: Optional[str] = None
    processing_time_seconds: Optional[float] = None

    class Config:
        from_attributes = True
