from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Citation(BaseModel):
    file_name: str
    page_number: Optional[int] = None
    chunk_id: str
    text_preview: str
    score: float

class RAGResponse(BaseModel):
    answer: str
    findings: List[str] = Field(default_factory=list, description="Structured findings extracted from the answer")
    impression: Optional[str] = Field(None, description="Clinical impression or summary")
    citations: List[Citation] = Field(default_factory=list, description="Source evidence")
    confidence_score: float = Field(..., ge=0.0, le=1.0)

class RAGRequest(BaseModel):
    query: str
    patient_id: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None
    include_citations: bool = True
