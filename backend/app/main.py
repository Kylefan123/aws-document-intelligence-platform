from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Tables are managed by Alembic (`make migrate`).
    # In local dev without Docker, run: alembic upgrade head
    yield


app = FastAPI(
    title="AWS Document Intelligence Platform",
    description=(
        "Upload documents, store them in S3, process them asynchronously, "
        "and extract text/metadata using a Lambda-compatible worker."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "environment": settings.app_env}
