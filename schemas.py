from pydantic import BaseModel, Field, field_validator
from typing import List, Optional

#Schemas de Entrada

class DocumentUpload(BaseModel):
    """Schema para cargar un nuevo documento"""
    title: str = Field(..., description="Título del documento", min_length=1)
    content: str = Field(..., description="Contenido del documento", min_length=100)
    category: Optional[str] = Field(None, description="Categoría del documento")
    
    @field_validator('title', 'content')
    def not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('El campo no puede estar vacío')
        return v.strip()

class QueryRequest(BaseModel):
    """Schema para consultas del usuario"""
    question: str = Field(..., min_length=3, description="Pregunta del usuario")
    
    @field_validator('question')
    def validate_question(cls, v):
        if not v or not v.strip():
            raise ValueError('La pregunta no puede estar vacía')
        return v.strip()

#Schemas de SalidaS

class SearchResult(BaseModel):
    """Resultado individual de búsqueda"""
    document_id: str
    title: str
    content_snippet: str
    similarity_score: float = Field(..., ge=0.0, le=1.0)
    category: Optional[str] = None

class QueryResponse(BaseModel):
    """Respuesta completa del sistema"""
    question: str
    answer: str
    sources: List[SearchResult]
    grounded: bool
    confidence: float = Field(..., ge=0.0, le=1.0)
    warning: Optional[str] = None

class UploadResponse(BaseModel):
    """Respuesta al cargar un documento"""
    message: str
    document_id: str
    title: str

class HealthResponse(BaseModel):
    """Estado del sistema"""
    status: str
    documents_count: int
    collection_name: str