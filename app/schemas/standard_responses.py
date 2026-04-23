"""
Modelos padrão de resposta para operações CRUD.
Garante consistência e clareza nas respostas de API.
"""

from typing import Generic, TypeVar, Optional, Any, Dict
from pydantic import BaseModel, Field
from datetime import datetime

T = TypeVar('T')


class OperationResponse(BaseModel):
    """
    Resposta padrão para operações OK (200).
    Inclui dados da operação e metadados.
    """
    success: bool = Field(True, description="Indica sucesso da operação")
    message: str = Field(..., description="Mensagem descritiva da operação")
    data: Optional[Any] = Field(None, description="Dados resultantes da operação")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Timestamp UTC da resposta")

    class Config:
        from_attributes = True
        populate_by_name = True


class CreatedResponse(BaseModel):
    """
    Resposta para operações de criação (POST 201).
    Retorna o recurso criado com todos os campos.
    """
    success: bool = Field(True, description="Sempre True para sucesso")
    message: str = Field(default="Recurso criado com sucesso", description="Mensagem de confirmação")
    data: Optional[Any] = Field(None, description="Recurso criado")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Timestamp UTC da resposta")

    class Config:
        from_attributes = True
        populate_by_name = True


class UpdatedResponse(BaseModel):
    """
    Resposta para operações de atualização (PUT/PATCH 200).
    Retorna o recurso atualizado com todos os campos.
    """
    success: bool = Field(True, description="Sempre True para sucesso")
    message: str = Field(default="Recurso atualizado com sucesso", description="Mensagem de confirmação")
    data: Optional[Any] = Field(None, description="Recurso atualizado")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Timestamp UTC da resposta")

    class Config:
        from_attributes = True
        populate_by_name = True


class DeletedResponse(BaseModel):
    """
    Resposta para operações de deleção (DELETE 200).
    Retorna informações sobre o recurso deletado.
    Não usa 204 No Content, pois é importante confirmar a operação.
    """
    success: bool = Field(True, description="Sempre True para sucesso")
    message: str = Field(..., description="Mensagem descritiva (ex: 'Empresa apagada com sucesso')")
    deleted_id: int = Field(..., description="ID do recurso deletado")
    deleted_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp da deleção")
    resource_type: str = Field(..., description="Tipo de recurso deletado (ex: 'company', 'document')")

    class Config:
        from_attributes = True
        populate_by_name = True


class ErrorResponse(BaseModel):
    """
    Resposta para operações com erro (400, 404, 500, etc.).
    Fornece informações estruturadas do erro.
    """
    success: bool = Field(False, description="Sempre False para erro")
    message: str = Field(..., description="Descrição do erro")
    error_code: Optional[str] = Field(None, description="Código de erro interno")
    errors: Optional[Dict[str, Any]] = Field(None, description="Detalhes de validação por campo")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Timestamp UTC da resposta")

    class Config:
        from_attributes = True
        populate_by_name = True


class BulkDeletedResponse(BaseModel):
    """
    Resposta para operações de deleção em massa.
    """
    success: bool = Field(True, description="Sempre True para sucesso")
    message: str = Field(..., description="Mensagem descritiva")
    deleted_count: int = Field(..., description="Número de recursos deletados")
    deleted_ids: list[int] = Field(default_factory=list, description="IDs dos recursos deletados")
    deleted_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp da deleção")
    resource_type: str = Field(..., description="Tipo de recurso deletado")

    class Config:
        from_attributes = True
        populate_by_name = True
