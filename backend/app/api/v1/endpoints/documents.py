import threading
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.document import Document, DocumentStatus
from app.models.user import User
from app.schemas.document import (
    DocumentListItem,
    DocumentRead,
    DocumentStats,
    DocumentUploadResponse,
)
from app.services import s3_service
from app.services.auth_service import get_current_user
from app.services.document_processor import process_document

settings = get_settings()
router = APIRouter(prefix="/documents", tags=["documents"])


def _allowed_file(filename: str, content_type: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in settings.allowed_extensions


def _run_local_processing(document_id: int, file_bytes: bytes) -> None:
    """Process document in a background thread (local worker mode)."""
    from app.core.database import SessionLocal

    db = SessionLocal()
    try:
        doc = db.get(Document, document_id)
        if not doc:
            return

        doc.status = DocumentStatus.PROCESSING
        db.commit()

        result = process_document(file_bytes, doc.content_type, doc.original_filename)

        doc.extracted_text = result.extracted_text
        doc.page_count = result.page_count
        doc.word_count = result.word_count
        doc.language = result.language
        doc.summary = result.summary
        doc.status = DocumentStatus.COMPLETED
        doc.processed_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        db = SessionLocal()
        doc = db.get(Document, document_id)
        if doc:
            doc.status = DocumentStatus.FAILED
            doc.error_message = str(exc)
            db.commit()
    finally:
        db.close()


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DocumentUploadResponse:
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided")

    if not _allowed_file(file.filename, file.content_type or ""):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"File type not allowed. Allowed: {', '.join(settings.allowed_extensions)}",
        )

    file_bytes = await file.read()
    if len(file_bytes) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.max_upload_size_mb}MB limit",
        )

    s3_key = s3_service.generate_s3_key(current_user.id, file.filename)

    upload_ok = s3_service.upload_file(
        file_bytes=file_bytes,
        s3_key=s3_key,
        content_type=file.content_type or "application/octet-stream",
    )
    if not upload_ok and settings.is_production:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to upload file to storage",
        )

    doc = Document(
        owner_id=current_user.id,
        filename=s3_key.split("/")[-1],
        original_filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        file_size=len(file_bytes),
        s3_key=s3_key,
        s3_bucket=settings.aws_s3_bucket_name,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    if settings.use_local_worker:
        thread = threading.Thread(
            target=_run_local_processing, args=(doc.id, file_bytes), daemon=True
        )
        thread.start()

    return DocumentUploadResponse(
        id=doc.id,
        original_filename=doc.original_filename,
        status=doc.status,
        message="Document uploaded and queued for processing",
    )


@router.get("/", response_model=list[DocumentListItem])
def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status_filter: DocumentStatus | None = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[DocumentListItem]:
    query = db.query(Document).filter(Document.owner_id == current_user.id)
    if status_filter:
        query = query.filter(Document.status == status_filter)
    docs = query.order_by(Document.created_at.desc()).offset(skip).limit(limit).all()
    return [DocumentListItem.model_validate(d) for d in docs]


@router.get("/stats", response_model=DocumentStats)
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DocumentStats:
    base = db.query(Document).filter(Document.owner_id == current_user.id)
    total = base.count()

    status_counts = {s: 0 for s in DocumentStatus}
    for row in base.with_entities(Document.status, func.count(Document.id)).group_by(Document.status).all():
        status_counts[row[0]] = row[1]

    total_size = base.with_entities(func.coalesce(func.sum(Document.file_size), 0)).scalar() or 0
    total_words = base.with_entities(func.coalesce(func.sum(Document.word_count), 0)).scalar() or 0

    return DocumentStats(
        total_documents=total,
        pending=status_counts[DocumentStatus.PENDING],
        processing=status_counts[DocumentStatus.PROCESSING],
        completed=status_counts[DocumentStatus.COMPLETED],
        failed=status_counts[DocumentStatus.FAILED],
        total_size_bytes=int(total_size),
        total_words=int(total_words),
    )


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DocumentRead:
    doc = db.query(Document).filter(
        Document.id == document_id, Document.owner_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return DocumentRead.model_validate(doc)


@router.get("/{document_id}/download-url")
def get_download_url(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    doc = db.query(Document).filter(
        Document.id == document_id, Document.owner_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    url = s3_service.generate_presigned_url(doc.s3_key)
    if not url:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not generate download URL",
        )
    return {"url": url, "expires_in": 3600}


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    doc = db.query(Document).filter(
        Document.id == document_id, Document.owner_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    s3_service.delete_file(doc.s3_key)
    db.delete(doc)
    db.commit()
