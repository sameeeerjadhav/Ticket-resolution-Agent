"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api import auth, chat, dashboard, evaluation, knowledge, tickets
from app.core.config import settings
from app.database.seed import run_seed
from app.database.session import SessionLocal, init_db
from app.utils.logging import setup_logging

setup_logging("DEBUG" if settings.debug else "INFO")
logger = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit])


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.ensure_directories()
    init_db()
    if settings.app_env != "test":
        try:
            run_seed()
        except Exception:  # noqa: BLE001
            logger.exception("Seed failed; continuing startup")
        try:
            from app.services.knowledge_service import KnowledgeService

            db = SessionLocal()
            try:
                result = KnowledgeService(db).seed_knowledge_base()
                logger.info("Knowledge seed result: %s", result)
            finally:
                db.close()
        except Exception:  # noqa: BLE001
            logger.exception(
                "Knowledge base indexing skipped/failed; upload docs via API later"
            )
    logger.info("Application started (%s)", settings.app_env)
    yield
    logger.info("Application shutdown")


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "AI-powered Support Ticket Resolution Agent with RAG, tool calling, "
        "escalation workflows, and evaluation."
    ),
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(tickets.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(knowledge.router, prefix="/api")
app.include_router(evaluation.router, prefix="/api")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):  # noqa: ARG001
    logger.exception("Unhandled error")
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )


@app.get("/health")
@limiter.limit("30/minute")
def health(request: Request) -> dict:  # noqa: ARG001
    return {
        "status": "ok",
        "app": settings.app_name,
        "env": settings.app_env,
        "gemini_configured": bool(settings.gemini_api_key),
    }


@app.get("/")
def root() -> dict:
    return {
        "message": settings.app_name,
        "docs": "/docs",
        "health": "/health",
    }
