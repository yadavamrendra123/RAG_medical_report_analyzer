from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum

class DocumentType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    DICOM = "dicom"
    HTML = "html"

class IngestResponse(BaseModel):
    task_id: str
    filename: str
    status: str = "processing"
    message: str = "File accepted for processing"

class DocumentMetadata(BaseModel):
    patient_id: Optional[str] = None
    report_date: Optional[datetime] = None
    document_type: DocumentType
    original_filename: str
    page_count: Optional[int] = None
    tags: List[str] = []
