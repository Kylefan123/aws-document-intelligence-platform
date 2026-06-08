# Architecture Deep Dive

## System Overview

DocIntel is a three-tier web application with an asynchronous processing layer.

```
┌─────────────────────────────────────────────────────────────────┐
│  Client Tier                                                    │
│  React 18 + TypeScript + Vite + Tailwind CSS                   │
│  - SPA served by Nginx (prod) or Vite dev server (local)       │
│  - Communicates with backend via REST + JWT Bearer tokens       │
└───────────────────────────┬─────────────────────────────────────┘
                            │ HTTPS / REST
┌───────────────────────────▼─────────────────────────────────────┐
│  Application Tier                                               │
│  FastAPI (Python 3.11/3.12)                                     │
│  - Stateless — horizontally scalable                           │
│  - SQLAlchemy ORM + Alembic migrations                         │
│  - Pydantic v2 request/response validation                     │
│  - bcrypt password hashing, HS256 JWT signing                  │
└──────────┬───────────────────┬──────────────────────────────────┘
           │ SQL               │ boto3
┌──────────▼──────────┐  ┌────▼──────────────────────────────────┐
│  Data Tier          │  │  Storage + Compute Tier               │
│  PostgreSQL 16      │  │  AWS S3 (object storage)              │
│  - Users            │  │  AWS Lambda (document processor)      │
│  - Documents        │  │  CloudWatch (logs, metrics)           │
└─────────────────────┘  └───────────────────────────────────────┘
```

## Component Breakdown

### Frontend (`frontend/`)

| File/Dir | Responsibility |
|----------|---------------|
| `src/services/api.ts` | Axios instance with JWT interceptor and automatic logout on 401 |
| `src/hooks/useAuth.ts` | Auth state, login/register/logout actions |
| `src/pages/dashboard/` | Main views: document table, upload modal, detail page |
| `src/components/ui/` | Stateless presentational components |

The frontend polls the document list every 3 seconds while any document is in `pending` or `processing` state. Polling stops as soon as all documents reach a terminal state (`completed` or `failed`).

### Backend (`backend/app/`)

```
app/
├── main.py              FastAPI application factory + CORS middleware
├── api/v1/
│   ├── endpoints/
│   │   ├── auth.py      POST /register, POST /login, GET /me
│   │   └── documents.py POST /upload, GET /, GET /stats, GET /:id,
│   │                    GET /:id/download-url, DELETE /:id
│   └── router.py        API v1 router aggregation
├── core/
│   ├── config.py        Pydantic Settings from environment variables
│   ├── database.py      SQLAlchemy engine + session + Base
│   └── security.py      JWT encode/decode + bcrypt hashing
├── models/
│   ├── user.py          User SQLAlchemy model
│   └── document.py      Document model with DocumentStatus enum
├── schemas/
│   ├── user.py          UserCreate, UserRead, TokenResponse, LoginRequest
│   └── document.py      DocumentRead, DocumentListItem, DocumentStats, ...
└── services/
    ├── auth_service.py        FastAPI dependency: get_current_user
    ├── s3_service.py          upload_file, generate_presigned_url, delete_file
    └── document_processor.py  process_pdf / process_docx / process_text / process_image
```

### Document Processor

The processor is designed to run in two contexts:

1. **Local development** (`USE_LOCAL_WORKER=true`): a Python `threading.Thread` is spawned inside the API process. The thread opens its own DB session, downloads the file from S3 (or LocalStack), processes it, and writes results back to the DB.

2. **Production** (`USE_LOCAL_WORKER=false`): the API invokes the Lambda function synchronously with `lambda_function.handler`. Lambda downloads from S3, runs the same processing logic (duplicated in `worker/processor.py` to keep the Lambda zip self-contained), then PATCHes the result back to the API via an internal endpoint.

### Worker (`worker/`)

`processor.py` is intentionally standalone — no FastAPI, SQLAlchemy, or backend imports. This keeps the Lambda deployment package as small as possible and avoids circular dependency issues.

`lambda_function.py` handles two invocation patterns:
- **Direct invoke** from the backend (`{"document_id": 42, "s3_key": "..."}`)
- **S3 event trigger** — for future extensibility without code changes

### Infrastructure (`terraform/`)

| Resource | File | Purpose |
|----------|------|---------|
| `aws_s3_bucket` | `s3.tf` | Document storage with AES-256 encryption, versioning, and public access blocked |
| `aws_s3_bucket_notification` | `s3.tf` | Triggers Lambda on `s3:ObjectCreated:*` under `documents/` |
| `aws_iam_role.lambda_exec` | `iam.tf` | Lambda execution role with basic logging + S3 read on `documents/*` |
| `aws_iam_policy.backend_s3` | `iam.tf` | Backend app policy: S3 read/write/delete + Lambda invoke |
| `aws_lambda_function.processor` | `lambda.tf` | Python 3.12 function, 512 MB RAM, 5 min timeout |
| `aws_cloudwatch_log_group` | `lambda.tf` | 14-day log retention for Lambda output |

## Data Models

### User

| Column | Type | Notes |
|--------|------|-------|
| id | int PK | |
| email | varchar(255) UNIQUE | |
| full_name | varchar(255) | |
| hashed_password | varchar(255) | bcrypt |
| is_active | bool | soft-disable accounts |
| is_admin | bool | reserved for future admin panel |
| created_at | timestamptz | |

### Document

| Column | Type | Notes |
|--------|------|-------|
| id | int PK | |
| owner_id | int FK → users | |
| original_filename | varchar(500) | display name |
| filename | varchar(500) | UUID-based storage name |
| content_type | varchar(100) | MIME type |
| file_size | int | bytes |
| s3_key | varchar(1000) UNIQUE | `documents/{owner_id}/{uuid}.ext` |
| s3_bucket | varchar(255) | |
| status | enum | pending · processing · completed · failed |
| error_message | text | nullable |
| extracted_text | text | nullable; populated after processing |
| page_count | int | nullable |
| word_count | int | nullable |
| language | varchar(50) | nullable; `en` or `unknown` |
| summary | text | nullable; first 3 meaningful sentences |
| created_at | timestamptz | indexed |
| processed_at | timestamptz | nullable |

## Security Architecture

See [SECURITY.md](../SECURITY.md) for the full security design.

## Test Strategy

```
tests/
├── unit/
│   ├── test_security.py          Pure unit tests — no DB, no HTTP
│   └── test_document_processor.py  Pure unit tests — in-process file parsing
└── integration/
    ├── test_auth.py              Full HTTP stack with SQLite in-memory DB
    └── test_documents.py         Full HTTP stack; S3 and worker mocked via unittest.mock
```

The `conftest.py` fixture uses `monkeypatch` to replace the production SQLAlchemy engine with an in-memory SQLite engine for the duration of each test function. `get_db` is overridden as a FastAPI dependency so the test session is injected into every endpoint.
