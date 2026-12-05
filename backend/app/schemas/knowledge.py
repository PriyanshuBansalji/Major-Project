from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    doc_id: str
    title: str
    filename: str
    file_type: str
    file_size: int
    chunk_count: int
    status: str
    error_message: Optional[str] = None
    created_at: datetime


class SearchQueryRequest(BaseModel):
    query: str
    top_k: int = 4
    filter_metadata: Optional[Dict[str, Any]] = None


class SearchResultItem(BaseModel):
    chunk_id: str
    doc_id: str
    title: str
    content: str
    score: float
    metadata: Dict[str, Any]


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResultItem]
    total_found: int


class ChatMessage(BaseModel):
    role: str  # user or assistant
    content: str
    references: Optional[List[Dict[str, Any]]] = None


class ChatRequest(BaseModel):
    query: str
    history: Optional[List[ChatMessage]] = None
    alert_id: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    references: List[Dict[str, Any]]
    telemetry_grounding: Dict[str, Any]
    uncertainty_note: Optional[str] = None
