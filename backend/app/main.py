"""FastAPI application entry point for the Multi-Agent AI Workflow Orchestrator."""

import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.api.routes import router as api_router

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    settings = get_settings()
    logger.info(
        "app_starting",
        host=settings.host,
        port=settings.port,
        cache_enabled=settings.cache_enabled,
    )

    if not settings.openai_api_key:
        logger.warning("openai_api_key_missing", msg="Set OPENAI_API_KEY in .env")
    if not settings.tavily_api_key:
        logger.warning("tavily_api_key_missing", msg="Set TAVILY_API_KEY in .env for web search")

    yield

    logger.info("app_shutting_down")


app = FastAPI(
    title="Multi-Agent AI Workflow Orchestrator",
    description="A multi-agent state machine using LangGraph with 6 specialized nodes and 12 conditional routing edges.",
    version="1.0.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "service": "agent-orchestrator"}
