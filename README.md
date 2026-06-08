# AWS Document Intelligence Platform

> A production-style, full-stack cloud application for uploading, storing, and intelligently processing documents using AWS services.

[![CI](https://github.com/Kylefan123/aws-document-intelligence-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/Kylefan123/aws-document-intelligence-platform/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6)](https://typescriptlang.org)
[![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC)](https://terraform.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Overview

**DocIntel** lets users upload documents (PDF, DOCX, TXT, images), stores them securely in **AWS S3**, and processes them asynchronously with a **Lambda-compatible worker** that extracts text, counts words, detects language, and generates summaries. Results appear in a clean **React dashboard** that polls for status updates in real time.

The project is designed to demonstrate end-to-end cloud/backend/full-stack engineering skills:

- REST API with JWT authentication
- Async background processing (local thread in dev, AWS Lambda in production)
- Infrastructure as Code with Terraform
- Containerised local dev stack (Docker Compose + LocalStack)
- CI pipeline with linting, type checking, and 25+ tests

---

## Architecture

```mermaid
graph TD
    Browser["Browser (React + TypeScript)"]
    API["FastAPI Backend"]
    DB[(PostgreSQL)]
    S3[(AWS S3)]
    Worker["Lambda Worker\n(async processor)"]
    LocalStack["LocalStack\n(local S3 mock)"]

    Browser -->|REST / JWT| API
    API -->|SQLAlchemy| DB
    API -->|upload| S3
    API -->|invoke| Worker
    Worker -->|download| S3
    Worker -->|update status| API

    subgraph "Local Dev"
        LocalStack
    end

    subgraph "AWS Production"
        S3
        Worker
    end
```

### Data Flow

1. User authenticates → receives JWT
2. User uploads file → API validates, stores in S3, creates a DB record (`status=pending`)
3. API triggers the processor (local thread in dev, Lambda in production)
4. Processor downloads the file from S3, extracts text/metadata
5. DB record updated (`status=completed`, with word count, summary, extracted text)
6. Frontend polls every 3 seconds → renders results when ready

---

## Features

| Feature | Details |
|---|---|
| **Auth** | JWT register/login, bcrypt passwords |
| **Upload** | Drag-and-drop, progress bar, 50 MB limit |
| **Formats** | PDF, DOCX, TXT, PNG, JPG/JPEG |
| **Processing** | Text extraction, word count, language detection, summary |
| **Dashboard** | Stats cards, sortable table, real-time status polling |
| **Document detail** | Full extracted text, metadata, presigned S3 download |
| **AWS IaC** | S3 bucket, IAM roles, Lambda, CloudWatch logs (Terraform) |
| **Local mock** | LocalStack for S3, in-memory SQLite for tests |
| **CI/CD** | GitHub Actions: lint, type check, 25 tests, security scan |

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, Axios |
| **Backend** | FastAPI, SQLAlchemy 2, Alembic, Pydantic v2 |
| **Auth** | JWT (python-jose), bcrypt (passlib) |
| **Database** | PostgreSQL (prod) / SQLite (tests) |
| **Storage** | AWS S3 / LocalStack |
| **Processing** | PyPDF, python-docx, Pillow |
| **Worker** | AWS Lambda (Python 3.12) |
| **IaC** | Terraform ≥ 1.6 |
| **Containers** | Docker, Docker Compose |
| **CI/CD** | GitHub Actions, Trivy security scan |
| **Testing** | pytest, pytest-cov, httpx TestClient |
| **Linting** | ruff, mypy, ESLint, TypeScript strict mode |

---

## Project Structure

```
aws-document-intelligence-platform/
├── .github/workflows/      # CI pipeline (lint → test → build → security)
├── frontend/               # React + TypeScript + Vite
│   └── src/
│       ├── components/     # Reusable UI (StatusBadge, Navbar)
│       ├── pages/          # Auth, Dashboard, Document detail
│       ├── services/       # Axios API client
│       ├── hooks/          # useAuth
│       ├── types/          # TypeScript interfaces
│       └── utils/          # formatBytes, formatDate
├── backend/                # FastAPI application
│   ├── app/
│   │   ├── api/v1/         # REST endpoints (auth, documents)
│   │   ├── core/           # Config, DB, security
│   │   ├── models/         # SQLAlchemy ORM (User, Document)
│   │   ├── schemas/        # Pydantic request/response models
│   │   └── services/       # S3, document processor, auth
│   ├── tests/              # 25 unit + integration tests
│   └── alembic/            # Database migrations
├── worker/                 # Lambda-compatible document processor
│   ├── lambda_function.py  # AWS Lambda handler
│   └── processor.py        # Core processing logic
├── terraform/              # AWS infrastructure
│   ├── main.tf / variables.tf / outputs.tf
│   ├── s3.tf               # Bucket, versioning, encryption, lifecycle
│   ├── iam.tf              # Execution roles and policies
│   └── lambda.tf           # Function, S3 trigger, CloudWatch logs
├── scripts/
│   ├── seed_data.py        # Load sample data locally
│   └── localstack-init.sh  # Bootstrap LocalStack S3
├── docker-compose.yml      # Full local stack
├── Makefile                # Developer commands
└── .env.example            # Environment variable template
```

---

## Local Setup

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for frontend)
- Python 3.11+ (for backend without Docker)
- Make

### Quick Start (Docker)

```bash
# 1. Clone and enter the project
git clone https://github.com/Kylefan123/aws-document-intelligence-platform.git
cd aws-document-intelligence-platform

# 2. Copy environment template
cp .env.example .env
# Edit .env if needed (defaults work for local dev)

# 3. Start the full stack
make dev

# 4. (Optional) Load sample documents
make seed-docker
```

Open http://localhost:5173 in your browser.

### Backend Only (no Docker)

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements-dev.txt

# Create .env with USE_LOCAL_WORKER=true and a SQLite/local Postgres URL
cp ../.env.example .env

# Run migrations (needs Postgres running)
alembic upgrade head

# Start the API
uvicorn app.main:app --reload --port 8000
```

### Frontend Only

```bash
cd frontend
npm install
npm run dev
```

---

## Running Tests

```bash
cd backend
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# Run all 25 tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=app --cov-report=term-missing
```

---

## AWS Deployment

> **Warning:** These steps create AWS resources that may incur charges. Review pricing before deploying.

### 1. Package the Lambda worker

```bash
make lambda-package
# Produces lambda.zip in the project root
```

### 2. Configure Terraform

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values
```

### 3. Deploy infrastructure

```bash
make terraform-init
make terraform-plan   # review changes
make terraform-apply  # creates S3, IAM, Lambda
```

### 4. Configure backend for production

Update `.env.production`:

```dotenv
APP_ENV=production
USE_LOCAL_WORKER=false
AWS_S3_BUCKET_NAME=<your-bucket-from-terraform-output>
LAMBDA_FUNCTION_NAME=<lambda-name-from-terraform-output>
DATABASE_URL=postgresql+psycopg://user:pass@your-rds-host:5432/docdb
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `APP_ENV` | `development` or `production` | `development` |
| `APP_SECRET_KEY` | Random secret for session signing | *(required)* |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+psycopg://docuser:docpass@localhost:5432/docdb` |
| `JWT_SECRET_KEY` | JWT signing secret | *(required)* |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime | `60` |
| `AWS_ACCESS_KEY_ID` | AWS credentials | *(required for S3)* |
| `AWS_SECRET_ACCESS_KEY` | AWS credentials | *(required for S3)* |
| `AWS_DEFAULT_REGION` | AWS region | `us-east-1` |
| `AWS_S3_BUCKET_NAME` | S3 bucket for documents | *(required)* |
| `USE_LOCAL_WORKER` | Run processor in-process | `true` |
| `VITE_API_BASE_URL` | Backend URL for frontend | `http://localhost:8000` |

See `.env.example` for the full list.

---

## Screenshots

> *Screenshots will be added after first deployment.*

| Page | Description |
|---|---|
| Login / Register | Clean auth forms with validation |
| Dashboard | Stats cards + sortable document table |
| Upload Modal | Drag-and-drop with upload progress |
| Document Detail | Extracted text, summary, metadata |

---

## Resume Bullet Points

Use any of these when describing this project:

- **Designed and built** a full-stack document intelligence platform using FastAPI, React/TypeScript, PostgreSQL, and AWS S3, with end-to-end JWT authentication
- **Implemented asynchronous document processing** using a Lambda-compatible Python worker that extracts text, detects language, and generates summaries from PDF, DOCX, and image files
- **Provisioned AWS infrastructure** (S3, IAM, Lambda, CloudWatch) using Terraform, following least-privilege security principles
- **Containerised** the full local dev stack with Docker Compose and LocalStack, enabling AWS service emulation without cloud costs
- **Achieved 100% test pass rate** across 25 pytest unit and integration tests using SQLite in-memory database and mock dependencies
- **Built a responsive React dashboard** with real-time status polling, drag-and-drop file upload with progress bars, and presigned S3 download URLs
- **Configured GitHub Actions CI** with ruff linting, mypy type checking, test coverage reporting, and Trivy security scanning

---

## Future Improvements

- [ ] Amazon Textract integration for higher-accuracy OCR
- [ ] Full-text search with Elasticsearch or pgvector
- [ ] OpenAI/Bedrock summarisation and Q&A over documents
- [ ] Multi-file batch upload support
- [ ] Admin panel with user management
- [ ] AWS App Runner or ECS Fargate deployment
- [ ] SQS queue between API and Lambda for resilience
- [ ] Email notifications when processing completes
- [ ] Document sharing and collaboration

---

## License

MIT © Kyle Theodore
