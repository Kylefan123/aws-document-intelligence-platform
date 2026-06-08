# AWS Document Intelligence Platform

> Upload documents, store them securely in AWS S3, process them asynchronously with a Lambda-compatible worker, and explore extracted text and metadata through a real-time React dashboard.

[![CI](https://github.com/Kylefan123/aws-document-intelligence-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/Kylefan123/aws-document-intelligence-platform/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)](https://typescriptlang.org)
[![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC?logo=terraform&logoColor=white)](https://terraform.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Local Setup](#local-setup)
- [Running Tests](#running-tests)
- [AWS Deployment](#aws-deployment)
- [Environment Variables](#environment-variables)
- [Screenshots](#screenshots)
- [Resume Bullet Points](#resume-bullet-points)
- [Future Improvements](#future-improvements)

---

## Overview

**DocIntel** is a production-style, full-stack cloud application that demonstrates end-to-end software engineering across the backend, frontend, cloud infrastructure, and DevOps layers.

Users register, log in, and upload documents (PDF, DOCX, TXT, or images). Files are stored in **AWS S3**, a processing job is dispatched asynchronously, and the system extracts text, counts words, detects language, and generates a plain-text summary. The **React dashboard** polls for status in real time and renders the results when ready.

**Key engineering decisions:**
- The document processor runs as a background thread locally (`USE_LOCAL_WORKER=true`) and as an **AWS Lambda function** in production — the same logic in both places.
- **LocalStack** mocks AWS S3 in the local Docker Compose stack, so no AWS account is needed to develop or test.
- **SQLite in-memory** is used for the test suite; PostgreSQL is used in development and production via Docker Compose.
- Infrastructure is fully defined in **Terraform**, covering S3, IAM roles, Lambda, and CloudWatch.

---

## Architecture

```mermaid
graph TD
    Browser["🖥️ Browser\nReact + TypeScript"]
    API["⚙️ FastAPI\nREST API + JWT Auth"]
    DB[("🗄️ PostgreSQL\nUsers · Documents")]
    S3[("☁️ AWS S3\nDocument Storage")]
    Lambda["λ Lambda Worker\nAsync Processor"]

    Browser -->|"HTTPS / JWT"| API
    API -->|"SQLAlchemy ORM"| DB
    API -->|"boto3 upload"| S3
    API -->|"invoke (prod)\nor thread (dev)"| Lambda
    Lambda -->|"boto3 download"| S3
    Lambda -->|"PATCH status + text"| API

    subgraph Local["Local Dev (Docker Compose)"]
        direction TB
        DB
        LocalStack["🧪 LocalStack\nS3 mock on :4566"]
    end

    subgraph AWS["AWS Production"]
        direction TB
        S3
        Lambda
        CW["📋 CloudWatch Logs"]
        Lambda --> CW
    end
```

### Request Flow

| Step | What happens |
|------|-------------|
| 1 | User registers or logs in → receives a JWT |
| 2 | User uploads a file → API validates size/type, streams to S3, creates a DB record (`status=pending`) |
| 3 | API triggers the processor (background thread in dev, Lambda invoke in production) |
| 4 | Processor downloads the file from S3, extracts text and metadata |
| 5 | DB record updated (`status=completed`) with word count, page count, language, summary, and extracted text |
| 6 | Frontend polls every 3 s and renders results when processing finishes |

---

## Features

| Feature | Detail |
|---------|--------|
| **JWT Authentication** | Register + login with bcrypt-hashed passwords; stateless Bearer tokens |
| **Document Upload** | Drag-and-drop modal with upload progress bar; 50 MB limit |
| **Supported Formats** | PDF, DOCX, TXT, PNG, JPG/JPEG |
| **Async Processing** | Background thread (dev) or AWS Lambda (prod); status polling from the UI |
| **Text Extraction** | Full extracted text via PyPDF, python-docx, and Pillow |
| **Metadata Analysis** | Word count, page count, language detection, plain-text summary |
| **Real-Time Dashboard** | Stats cards, document table, live status badge updates |
| **Document Detail** | Full extracted text, summary, metadata; presigned S3 download URL |
| **Delete Documents** | Removes DB record and S3 object atomically |
| **AWS Infrastructure** | S3 (encrypted, versioned), IAM least-privilege roles, Lambda, CloudWatch |
| **Local AWS Mock** | LocalStack emulates S3 — no AWS account needed for local dev |
| **Seed Data** | `make seed` loads four sample documents (various statuses) |
| **CI Pipeline** | GitHub Actions: ruff lint, mypy type check, 25 pytest tests, frontend build, Trivy security scan |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | React 18, TypeScript 5, Vite, Tailwind CSS, Axios, React Router v6 |
| **Backend** | FastAPI 0.115, Python 3.11/3.12, SQLAlchemy 2.0, Alembic, Pydantic v2 |
| **Auth** | JWT via python-jose, bcrypt via passlib |
| **Database** | PostgreSQL 16 (prod/dev) · SQLite in-memory (tests) |
| **Cloud Storage** | AWS S3 · LocalStack (local dev) |
| **Document Processing** | PyPDF, python-docx, Pillow |
| **Async Worker** | AWS Lambda (Python 3.12) · background thread (local mode) |
| **Infrastructure** | Terraform ≥ 1.6 |
| **Containers** | Docker, Docker Compose |
| **CI/CD** | GitHub Actions |
| **Testing** | pytest 8, pytest-cov, httpx TestClient, SQLite in-memory fixtures |
| **Linting / Types** | ruff, mypy, ESLint, TypeScript strict mode |

---

## Project Structure

```
aws-document-intelligence-platform/
│
├── .github/
│   └── workflows/ci.yml          # Lint → type check → test → build → security scan
│
├── frontend/                     # React + TypeScript + Vite
│   ├── src/
│   │   ├── components/           # Reusable UI (StatusBadge, Navbar)
│   │   ├── pages/                # Auth pages, Dashboard, Document detail
│   │   ├── services/api.ts       # Axios client with JWT interceptor
│   │   ├── hooks/useAuth.ts      # Auth state and helpers
│   │   ├── types/index.ts        # Shared TypeScript interfaces
│   │   └── utils/format.ts       # formatBytes, formatDate, status helpers
│   ├── Dockerfile                # Multi-stage: dev server + Nginx production image
│   └── package.json
│
├── backend/                      # FastAPI application
│   ├── app/
│   │   ├── api/v1/endpoints/     # auth.py · documents.py
│   │   ├── core/                 # config.py · database.py · security.py
│   │   ├── models/               # SQLAlchemy ORM: User · Document
│   │   ├── schemas/              # Pydantic request/response models
│   │   └── services/             # s3_service · document_processor · auth_service
│   ├── tests/
│   │   ├── unit/                 # Security and processor unit tests
│   │   └── integration/          # Auth and document API tests (25 total)
│   ├── alembic/                  # Database migration scripts
│   ├── Dockerfile
│   └── requirements*.txt
│
├── worker/                       # AWS Lambda document processor
│   ├── lambda_function.py        # Lambda handler (S3 trigger + direct invoke)
│   └── processor.py              # Core logic; no FastAPI/SQLAlchemy dependency
│
├── terraform/                    # AWS infrastructure as code
│   ├── main.tf                   # Provider + backend config
│   ├── variables.tf / outputs.tf
│   ├── s3.tf                     # Bucket: versioning, encryption, lifecycle, S3 trigger
│   ├── iam.tf                    # Lambda execution role + backend policy (least-privilege)
│   └── lambda.tf                 # Function, S3 event trigger, CloudWatch log group
│
├── scripts/
│   ├── seed_data.py              # Load sample documents into local DB
│   └── localstack-init.sh        # Bootstrap S3 bucket inside LocalStack
│
├── docker-compose.yml            # PostgreSQL + Backend + Frontend + LocalStack
├── Makefile                      # Developer commands (make dev, test, lint, seed…)
├── .env.example                  # All environment variables with descriptions
└── README.md
```

---

## Local Setup

### Prerequisites

| Tool | Version | Notes |
|------|---------|-------|
| Docker Desktop | Latest | Runs PostgreSQL, LocalStack, and app containers |
| Node.js | 20+ | Required for `frontend/` development and build |
| Python | 3.11 or 3.12 | Required if running backend outside Docker |
| Make | Any | Convenience wrapper around Docker Compose commands |

> **Frontend build note:** The frontend TypeScript build (`npm run build`) requires Node.js 20+.
> If Node is not installed locally, install it from [nodejs.org](https://nodejs.org) before running
> `make setup-frontend` or the frontend Docker image build.

### Option A — Full stack with Docker Compose (recommended)

```bash
# 1. Clone the repository
git clone https://github.com/Kylefan123/aws-document-intelligence-platform.git
cd aws-document-intelligence-platform

# 2. Copy environment file (defaults work for local dev)
cp .env.example .env

# 3. Start all services (Postgres, LocalStack, backend, frontend)
make dev

# 4. Load sample documents (optional)
make seed-docker
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| LocalStack S3 | http://localhost:4566 |

### Option B — Backend only (no Docker)

```bash
cd backend

# Create and activate a virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements-dev.txt

# Copy and edit environment file
cp ../.env.example .env
# Set USE_LOCAL_WORKER=true and point DATABASE_URL at a local Postgres instance

# Run migrations (requires Postgres to be running)
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --port 8000
```

### Option C — Frontend only

```bash
cd frontend
npm install      # requires Node 20+
npm run dev
```

---

## Running Tests

The test suite uses SQLite in-memory and mocked S3 calls — no database or AWS account needed.

```bash
cd backend

# Create venv if you haven't
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# Run all 25 tests
pytest tests/ -v

# With coverage report
pytest tests/ -v --cov=app --cov-report=term-missing
```

**Test breakdown:**

| Suite | File | Tests |
|-------|------|-------|
| Unit — security | `tests/unit/test_security.py` | 4 |
| Unit — processor | `tests/unit/test_document_processor.py` | 5 |
| Integration — auth | `tests/integration/test_auth.py` | 8 |
| Integration — documents | `tests/integration/test_documents.py` | 8 |
| **Total** | | **25** |

---

## AWS Deployment

> ⚠️ **Cost warning:** Deploying this project creates real AWS resources that incur charges.
> Review [AWS pricing](https://aws.amazon.com/pricing/) before proceeding.
> Estimated cost for light usage: **< $1/month** (S3 + Lambda free tier covers most of it).
> Always run `make terraform-destroy` when done experimenting.

### 1. Package the Lambda worker

```bash
make lambda-package
# Produces lambda.zip in the project root (~25 MB)
```

### 2. Configure variables

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:

```hcl
aws_region     = "us-east-1"
environment    = "production"
s3_bucket_name = "your-globally-unique-bucket-name"
api_base_url   = "https://your-api-domain.com"
worker_api_key = "a-long-random-secret"
```

### 3. Deploy infrastructure

```bash
make terraform-init    # download providers
make terraform-plan    # preview changes — read carefully
make terraform-apply   # creates S3, IAM, Lambda (requires confirmation)
```

### 4. Configure backend for production

```dotenv
# .env.production
APP_ENV=production
USE_LOCAL_WORKER=false
AWS_S3_BUCKET_NAME=<value from terraform output s3_bucket_name>
LAMBDA_FUNCTION_NAME=<value from terraform output lambda_function_name>
DATABASE_URL=postgresql+psycopg://user:pass@your-rds-endpoint:5432/docdb
JWT_SECRET_KEY=<long random string>
APP_SECRET_KEY=<long random string>
```

### 5. Tear down when finished

```bash
make terraform-destroy   # removes all AWS resources (requires confirmation)
```

---

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `APP_ENV` | No | `development` | `development` or `production` |
| `APP_SECRET_KEY` | Yes (prod) | — | Session signing secret |
| `DATABASE_URL` | Yes | local Postgres URL | PostgreSQL connection string |
| `JWT_SECRET_KEY` | Yes (prod) | — | JWT signing secret |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | No | `60` | Token lifetime in minutes |
| `AWS_ACCESS_KEY_ID` | Yes (prod) | — | AWS credentials |
| `AWS_SECRET_ACCESS_KEY` | Yes (prod) | — | AWS credentials |
| `AWS_DEFAULT_REGION` | No | `us-east-1` | AWS region |
| `AWS_S3_BUCKET_NAME` | Yes | — | S3 bucket for document storage |
| `USE_LOCAL_WORKER` | No | `true` | `true` = in-process thread; `false` = Lambda |
| `LAMBDA_FUNCTION_NAME` | Prod only | — | Lambda function to invoke |
| `VITE_API_BASE_URL` | No | `http://localhost:8000` | API base URL for frontend |

See [`.env.example`](.env.example) for the full reference.

---

## Screenshots

> Screenshots will be added after the first live deployment. See [`screenshots/`](screenshots/README.md) for details.

| View | Description |
|------|-------------|
| Login / Register | Auth forms with inline validation |
| Dashboard | Stats overview + sortable document table with live status badges |
| Upload Modal | Drag-and-drop zone with real-time upload progress bar |
| Document Detail | Extracted text, summary, word count, language, presigned download link |

---

## Resume Bullet Points

- **Designed and built** a production-style full-stack document intelligence platform using FastAPI, React/TypeScript, PostgreSQL, and AWS S3, with JWT authentication and role-based access control

- **Implemented asynchronous document processing** with a Lambda-compatible Python worker that extracts text, detects language, and generates summaries from PDF, DOCX, and image files, running as a background thread in development and AWS Lambda in production

- **Provisioned AWS cloud infrastructure** using Terraform — S3 with server-side encryption and versioning, least-privilege IAM roles, Lambda with S3 event triggers, and CloudWatch log retention

- **Containerised the full development stack** with Docker Compose including PostgreSQL and LocalStack for AWS S3 emulation, enabling zero-config local development without an AWS account

- **Achieved 25/25 test pass rate** across unit and integration test suites using pytest, in-memory SQLite fixtures, and dependency injection overrides; CI enforces tests on every pull request

- **Built a responsive React dashboard** with real-time document status polling, drag-and-drop file upload with progress tracking, and presigned S3 download URLs

- **Configured a GitHub Actions CI pipeline** with ruff linting, mypy static type checking, pytest test coverage, Vite production build verification, and Trivy container security scanning

---

## Future Improvements

- [ ] **Amazon Textract** — higher-accuracy OCR for scanned PDFs and complex layouts
- [ ] **Amazon Bedrock / OpenAI** — LLM-powered summarisation and document Q&A
- [ ] **Full-text search** — PostgreSQL `tsvector` or pgvector for semantic search
- [ ] **SQS queue** — decouple API from Lambda for resilience under load
- [ ] **Email notifications** — SNS or SES alerts when processing completes
- [ ] **Batch upload** — upload and process multiple files in one request
- [ ] **AWS App Runner / ECS Fargate** — managed container deployment for the backend
- [ ] **Admin panel** — user management, system-wide document stats
- [ ] **Document sharing** — generate shareable links with expiry
- [ ] **Webhook support** — push processing results to external systems

---

## License

MIT © Kyle Theodore — see [LICENSE](LICENSE) for details.
