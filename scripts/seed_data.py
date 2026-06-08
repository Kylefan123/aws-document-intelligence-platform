#!/usr/bin/env python3
"""
Seed the local database with sample users and documents.

Usage:
  cd backend
  python ../scripts/seed_data.py

Requires DATABASE_URL to be set (or a .env file in backend/).
"""

import os
import sys
from pathlib import Path

# Allow running from project root or backend/
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / "backend" / ".env")
load_dotenv(Path(__file__).parent.parent / ".env")

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models.document import Document, DocumentStatus
from app.models.user import User


SAMPLE_USERS = [
    {"email": "alice@example.com", "full_name": "Alice Johnson", "password": "password123"},
    {"email": "bob@example.com",   "full_name": "Bob Smith",     "password": "password123"},
]

SAMPLE_DOCUMENTS = [
    {
        "original_filename": "project_proposal.pdf",
        "filename": "abc123.pdf",
        "content_type": "application/pdf",
        "file_size": 245_000,
        "s3_key": "documents/1/abc123.pdf",
        "s3_bucket": "doc-intelligence-local",
        "status": DocumentStatus.COMPLETED,
        "page_count": 12,
        "word_count": 3_450,
        "language": "en",
        "extracted_text": "Executive Summary\n\nThis proposal outlines a cloud-native document processing platform...",
        "summary": "This proposal outlines a cloud-native document processing platform leveraging AWS services.",
        "processed_at": datetime.now(timezone.utc),
    },
    {
        "original_filename": "meeting_notes.txt",
        "filename": "def456.txt",
        "content_type": "text/plain",
        "file_size": 8_200,
        "s3_key": "documents/1/def456.txt",
        "s3_bucket": "doc-intelligence-local",
        "status": DocumentStatus.COMPLETED,
        "page_count": 1,
        "word_count": 650,
        "language": "en",
        "extracted_text": "Q4 Planning Meeting Notes\nDate: 2024-11-15\n\nAttendees: Alice, Bob, Carol...",
        "summary": "Q4 planning meeting discussing roadmap priorities and resource allocation.",
        "processed_at": datetime.now(timezone.utc),
    },
    {
        "original_filename": "annual_report.docx",
        "filename": "ghi789.docx",
        "content_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "file_size": 1_450_000,
        "s3_key": "documents/1/ghi789.docx",
        "s3_bucket": "doc-intelligence-local",
        "status": DocumentStatus.PENDING,
        "page_count": None,
        "word_count": None,
    },
    {
        "original_filename": "broken_file.pdf",
        "filename": "err001.pdf",
        "content_type": "application/pdf",
        "file_size": 512,
        "s3_key": "documents/2/err001.pdf",
        "s3_bucket": "doc-intelligence-local",
        "status": DocumentStatus.FAILED,
        "error_message": "PDF is corrupted or password-protected",
    },
]


def seed(db: Session) -> None:
    Base.metadata.create_all(bind=engine)

    # Create users
    users = []
    for u in SAMPLE_USERS:
        existing = db.query(User).filter(User.email == u["email"]).first()
        if existing:
            users.append(existing)
            print(f"  User already exists: {u['email']}")
        else:
            user = User(
                email=u["email"],
                full_name=u["full_name"],
                hashed_password=hash_password(u["password"]),
            )
            db.add(user)
            db.flush()
            users.append(user)
            print(f"  Created user: {u['email']}")

    db.commit()

    # Create documents
    owner = users[0]
    owner2 = users[1]
    doc_owners = [owner, owner, owner, owner2]

    for i, d in enumerate(SAMPLE_DOCUMENTS):
        s3_key = d["s3_key"]
        if db.query(Document).filter(Document.s3_key == s3_key).first():
            print(f"  Document already exists: {d['original_filename']}")
            continue

        doc = Document(owner_id=doc_owners[i].id, **{k: v for k, v in d.items()})
        db.add(doc)
        print(f"  Created document: {d['original_filename']} ({d['status']})")

    db.commit()
    print("\nSeed complete.")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
