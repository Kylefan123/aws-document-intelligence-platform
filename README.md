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

> **Frontend build verified** with Node.js 26 / npm 11. TypeScript compiles cleanly with zero errors.
> Node.js 20+ is required — install from [nodejs.org](https://nodejs.org) or via `brew install node`.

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




# AWS Document Intelligence Platform

> Full-stack document processing platform that lets users register, upload files, store documents in S3-compatible object storage, process them asynchronously, and view extracted text, metadata, summaries, and document status in a clean React dashboard.

![CI](https://github.com/Kylefan123/aws-document-intelligence-platform/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)
![React](https://img.shields.io/badge/React-18-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6)
![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Overview

**DocIntel** is a production-style cloud application built to demonstrate full-stack software engineering, cloud architecture, asynchronous processing, infrastructure-as-code, and CI/CD.

Users can create an account, log in, upload documents, and monitor processing status from a web dashboard. Uploaded files are stored in S3-compatible storage, processed by a Lambda-compatible worker, and displayed with extracted text, word count, metadata, summary, and download/delete actions.

For local development, the project uses **Docker Compose** to run PostgreSQL, FastAPI, React, and LocalStack. LocalStack emulates AWS S3 locally, so the app can be developed and tested without a real AWS account. For production-style deployment, Terraform defines AWS resources including S3, IAM, Lambda, and CloudWatch.

---

## What This Demonstrates

This project demonstrates:

* Full-stack application development with **React, TypeScript, FastAPI, and PostgreSQL**
* Secure authentication using **JWT tokens and hashed passwords**
* Document upload, validation, storage, and processing workflows
* S3-compatible object storage using **LocalStack locally** and **AWS S3 in production architecture**
* Asynchronous document processing through a local background worker and Lambda-compatible worker design
* Infrastructure-as-code using **Terraform**
* Dockerized local development with multiple services
* CI/CD using **GitHub Actions**
* Backend testing, frontend builds, linting, type checking, and security scanning
* Clean, recruiter-friendly product UI with dashboard, upload modal, and document detail views

---

## Screenshots

> Add sanitized screenshots to the `screenshots/` folder using the filenames below. Do not include personal documents, real resumes, private emails, or school documents in public screenshots.

### Login Page

![Login Page](screenshots/login.png)

### Create Account Page

![Create Account Page](screenshots/create-account.png)

### Dashboard

![Dashboard](screenshots/dashboard.png)

### Upload Modal

![Upload Modal](screenshots/upload-modal.png)

### Document Detail Page

![Document Detail](screenshots/document-detail.png)

### FastAPI Swagger Docs

![API Docs](screenshots/api-docs.png)

### Docker Compose Services

![Docker Containers](screenshots/docker-containers.png)

### GitHub Actions CI

![GitHub Actions](screenshots/github-actions.png)

---

## Architecture

```mermaid
graph TD
    User["User Browser"] --> Frontend["React + TypeScript Frontend"]
    Frontend --> API["FastAPI Backend"]

    API --> Auth["JWT Auth + Password Hashing"]
    API --> DB[("PostgreSQL Database")]
    API --> Storage["S3-Compatible Object Storage"]
    API --> Processor["Async Document Processor"]

    Processor --> Storage
    Processor --> DB

    subgraph LocalDev["Local Development"]
        Docker["Docker Compose"]
        LocalStack["LocalStack S3 Mock"]
        Docker --> DB
        Docker --> API
        Docker --> Frontend
        Docker --> LocalStack
        Storage --> LocalStack
    end

    subgraph AWSReady["AWS Deployment Architecture"]
        S3["AWS S3"]
        Lambda["AWS Lambda Worker"]
        CloudWatch["CloudWatch Logs"]
        IAM["IAM Roles + Policies"]
        Terraform["Terraform IaC"]
        Terraform --> S3
        Terraform --> Lambda
        Terraform --> CloudWatch
        Terraform --> IAM
    end
```

---

## Request Flow

| Step | What Happens                                                             |
| ---- | ------------------------------------------------------------------------ |
| 1    | User registers or logs in and receives a JWT                             |
| 2    | User uploads a document through the React dashboard                      |
| 3    | FastAPI validates file type and size                                     |
| 4    | File is stored in S3-compatible object storage                           |
| 5    | A database record is created with `pending` status                       |
| 6    | A local worker or Lambda-compatible processor extracts text and metadata |
| 7    | Document status updates to `completed` or `failed`                       |
| 8    | Frontend polls the API and displays updated results                      |

---

## Features

| Feature                | Description                                                                           |
| ---------------------- | ------------------------------------------------------------------------------------- |
| User Authentication    | Register/login with JWT-based auth and hashed passwords                               |
| Document Upload        | Upload PDF, DOCX, TXT, PNG, JPG, and JPEG files                                       |
| File Validation        | Enforces supported file types and upload size limits                                  |
| Dashboard              | Shows total documents, completed documents, processing count, and total words         |
| Document Status        | Tracks pending, processing, completed, and failed states                              |
| Text Extraction        | Extracts text from supported documents                                                |
| Metadata Extraction    | Tracks file size, word count, language, upload date, and processed date               |
| Document Detail View   | Shows summary, extracted text, metadata, download, and delete actions                 |
| S3-Compatible Storage  | Uses LocalStack locally and AWS S3 in production architecture                         |
| Async Processing       | Uses a local background worker in development and Lambda-compatible worker logic      |
| API Documentation      | Interactive FastAPI Swagger docs at `/docs`                                           |
| Dockerized Development | Runs frontend, backend, database, and LocalStack through Docker Compose               |
| Infrastructure-as-Code | Terraform definitions for AWS S3, IAM, Lambda, and CloudWatch                         |
| CI/CD                  | GitHub Actions pipeline for backend tests, frontend build, linting, and security scan |

---

## Tech Stack

| Layer           | Technology                                                    |
| --------------- | ------------------------------------------------------------- |
| Frontend        | React 18, TypeScript, Vite, Tailwind CSS, Axios, React Router |
| Backend         | FastAPI, Python 3.11/3.12, SQLAlchemy, Alembic, Pydantic      |
| Authentication  | JWT, bcrypt/passlib                                           |
| Database        | PostgreSQL 16 for development, SQLite in-memory for tests     |
| Object Storage  | AWS S3 architecture, LocalStack for local S3 emulation        |
| Worker          | Lambda-compatible Python worker, local background processing  |
| Infrastructure  | Terraform                                                     |
| Containers      | Docker, Docker Compose                                        |
| Testing         | pytest, pytest-cov, httpx TestClient                          |
| Linting / Types | ruff, mypy, ESLint, TypeScript                                |
| CI/CD           | GitHub Actions                                                |

---

## Project Structure

```text
aws-document-intelligence-platform/
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── alembic/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements-dev.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── types/
│   │   └── utils/
│   ├── Dockerfile
│   └── package.json
│
├── worker/
│   ├── lambda_function.py
│   └── processor.py
│
├── terraform/
│   ├── main.tf
│   ├── s3.tf
│   ├── iam.tf
│   ├── lambda.tf
│   ├── variables.tf
│   └── outputs.tf
│
├── scripts/
│   ├── seed_data.py
│   └── localstack-init.sh
│
├── screenshots/
├── docker-compose.yml
├── Makefile
├── .env.example
└── README.md
```

---

## Local Setup

### Prerequisites

| Tool                | Purpose                                               |
| ------------------- | ----------------------------------------------------- |
| Docker Desktop      | Runs the local full-stack environment                 |
| Node.js 20+         | Required for frontend development/builds              |
| Python 3.11 or 3.12 | Required for local backend scripts and tests          |
| Make                | Convenience commands for Docker, tests, and Terraform |
| Git                 | Clone and version control                             |

---

## Run the Full Stack Locally

Clone the repository:

```bash
git clone https://github.com/Kylefan123/aws-document-intelligence-platform.git
cd aws-document-intelligence-platform
```

Copy the environment file:

```bash
cp .env.example .env
```

Start Docker Desktop, then run:

```bash
make dev
```

This starts:

| Service     | URL                          |
| ----------- | ---------------------------- |
| Frontend    | `http://localhost:5173`      |
| Backend API | `http://localhost:8000`      |
| API Docs    | `http://localhost:8000/docs` |
| LocalStack  | `http://localhost:4566`      |
| PostgreSQL  | `localhost:5432`             |

Keep this terminal running. It shows the live logs for the Docker Compose stack.

---

## Run Database Migrations

Open a second terminal tab from the project root and run:

```bash
make migrate
```

---

## Optional: Load Sample Data

You can either create an account manually in the UI or load demo users/documents.

To load sample data from the project root:

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cd ..
backend/.venv/bin/python scripts/seed_data.py
```

Demo login:

```text
Email: alice@example.com
Password: password123
```

Second demo user:

```text
Email: bob@example.com
Password: password123
```

---

## Create Your Own Local Account

You can also use the UI:

1. Open `http://localhost:5173`
2. Click **Create one**
3. Register with a demo email such as `demo@example.com`
4. Upload a sample PDF, TXT, DOCX, PNG, or JPG
5. View the extracted text and document metadata

For public screenshots, use fake/demo documents only.

---

## API Docs

FastAPI automatically exposes Swagger documentation at:

```text
http://localhost:8000/docs
```

The API includes endpoints for:

| Area      | Endpoints                                         |
| --------- | ------------------------------------------------- |
| Auth      | Register, login, current user                     |
| Documents | Upload, list, stats, detail, delete, download URL |
| Health    | Health check                                      |

---

## Running Tests

Backend tests use SQLite in-memory and mocked services, so they do not require a running PostgreSQL database or AWS account.

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest tests/ -v
```

Run with coverage:

```bash
pytest tests/ -v --cov=app --cov-report=term-missing
```

---

## Linting and Type Checking

Backend:

```bash
cd backend
ruff check app/ tests/
mypy app/ --ignore-missing-imports
```

Frontend:

```bash
cd frontend
npm install
npm run build
npm run lint
```

---

## Docker Commands

Start the full stack:

```bash
make dev
```

Start in detached mode:

```bash
make up
```

Stop services:

```bash
make down
```

View service status:

```bash
docker compose ps
```

View backend logs:

```bash
docker compose logs backend --tail=100
```

Clean Docker containers and volumes:

```bash
make clean-docker
```

---

## Environment Variables

The project uses `.env.example` as a template.

Important variables:

| Variable                | Purpose                                  |
| ----------------------- | ---------------------------------------- |
| `APP_ENV`               | Development or production environment    |
| `APP_SECRET_KEY`        | App secret key                           |
| `DATABASE_URL`          | SQLAlchemy database URL                  |
| `POSTGRES_USER`         | PostgreSQL username                      |
| `POSTGRES_PASSWORD`     | PostgreSQL password                      |
| `POSTGRES_DB`           | PostgreSQL database name                 |
| `JWT_SECRET_KEY`        | Secret used for JWT signing              |
| `AWS_ACCESS_KEY_ID`     | AWS access key or LocalStack placeholder |
| `AWS_SECRET_ACCESS_KEY` | AWS secret or LocalStack placeholder     |
| `AWS_DEFAULT_REGION`    | AWS region                               |
| `AWS_S3_BUCKET_NAME`    | S3 bucket name                           |
| `LAMBDA_FUNCTION_NAME`  | Lambda worker name                       |
| `USE_LOCAL_WORKER`      | Enables local background processing      |
| `VITE_API_BASE_URL`     | Frontend API base URL                    |

For local development, the default `.env.example` values are enough to run the app with Docker Compose.

---

## AWS Deployment Notes

This repository includes Terraform definitions for an AWS deployment architecture.

Terraform covers:

* S3 bucket
* Bucket encryption
* Bucket versioning
* IAM roles and policies
* Lambda worker
* CloudWatch logs
* S3-to-Lambda event configuration

Important: this project is **AWS-ready**, but this repository does not claim to be currently deployed to AWS unless a live deployment URL is added.

Do not run Terraform deployment commands unless you are ready to create real AWS resources and review possible costs.

Package the Lambda worker:

```bash
make lambda-package
```

Preview infrastructure:

```bash
make terraform-init
make terraform-plan
```

Apply infrastructure only after reviewing the plan:

```bash
make terraform-apply
```

Destroy AWS resources when finished:

```bash
make terraform-destroy
```

---

## Local Development vs AWS Deployment

| Area           | Local Development           | AWS Deployment Architecture            |
| -------------- | --------------------------- | -------------------------------------- |
| Frontend       | Vite dev server in Docker   | Static hosting or container deployment |
| Backend        | FastAPI container           | API service deployment                 |
| Database       | PostgreSQL Docker container | Managed PostgreSQL or equivalent       |
| Object Storage | LocalStack S3 mock          | AWS S3                                 |
| Worker         | Local background thread     | AWS Lambda-compatible worker           |
| Infrastructure | Docker Compose              | Terraform                              |
| Logs           | Docker logs                 | CloudWatch logs                        |

---

## CI/CD

The GitHub Actions pipeline validates the project through:

* Backend linting with ruff
* Backend type checking with mypy
* Backend tests with pytest
* Frontend install and build
* Frontend linting
* Security scan

This gives the repository a professional baseline for automated quality checks.

---

## Example Resume Bullets

* Built a full-stack document intelligence platform using React, TypeScript, FastAPI, PostgreSQL, Docker, and S3-compatible object storage to support document upload, asynchronous processing, metadata extraction, and dashboard visualization.
* Designed a cloud-ready architecture with LocalStack-based S3 emulation, Lambda-compatible document processing, Terraform infrastructure definitions, and GitHub Actions CI/CD.
* Implemented JWT authentication, document status tracking, file validation, extracted text rendering, and automated backend testing across unit and integration suites.

---

## Future Improvements

Planned or possible improvements:

* Deploy frontend and backend to a live cloud environment
* Add OCR support for scanned PDFs and images
* Add role-based access control
* Add document search and filtering
* Add background job queue with Celery, Redis, or SQS
* Add production database hosting
* Add observability dashboards and structured logging
* Add presigned upload support directly from the browser
* Add document classification and entity extraction
* Add pagination for large document collections

---

## Security Notes

This project follows basic security practices for a portfolio-grade application:

* Passwords are hashed before storage
* JWT tokens are used for authenticated API access
* Upload file types and sizes are validated
* Environment variables are separated from source code
* LocalStack is used for local AWS simulation
* Terraform IAM policies are separated from application code

Production deployments should additionally use:

* Strong secret management
* HTTPS everywhere
* Production-grade database credentials
* Private S3 buckets
* CORS restrictions
* Rate limiting
* Centralized monitoring and alerting

---

## License

This project is licensed under the MIT License.

