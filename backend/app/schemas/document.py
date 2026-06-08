from datetime import datetime

from pydantic import BaseModel

from app.models.document import DocumentStatus


class DocumentRead(BaseModel):
    id: int
    owner_id: int
    filename: str
    original_filename: str
    content_type: str
    file_size: int
    s3_key: str
    status: DocumentStatus
    error_message: str | None = None
    extracted_text: str | None = None
    page_count: int | None = None
    word_count: int | None = None
    language: str | None = None
    summary: str | None = None
    created_at: datetime
    processed_at: datetime | None = None

    model_config = {"from_attributes": True}


class DocumentListItem(BaseModel):
    id: int
    original_filename: str
    content_type: str
    file_size: int
    status: DocumentStatus
    page_count: int | None = None
    word_count: int | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentUploadResponse(BaseModel):
    id: int
    original_filename: str
    status: DocumentStatus
    message: str


class DocumentStats(BaseModel):
    total_documents: int
    pending: int
    processing: int
    completed: int
    failed: int
    total_size_bytes: int
    total_words: int
