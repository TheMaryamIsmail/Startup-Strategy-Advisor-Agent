"""FastAPI application factory and dependency initialization."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.agents.graph import StrategyWorkflowManager
from app.api.routes import router
from app.config import Settings, get_settings
from app.logging_config import setup_logging
from app.services.llm import LLMService
from app.services.memory import SessionMemoryStore
from app.services.rag import KnowledgeBaseRAG


def create_app(custom_settings: Settings | None = None) -> FastAPI:
    settings = custom_settings or get_settings()
    logger = setup_logging(log_level=settings.log_level, log_dir=settings.log_dir)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info("Starting %s (env=%s)", settings.app_name, settings.app_env)
        llm_service = LLMService(settings)
        rag_service = KnowledgeBaseRAG(settings)
        memory_store = SessionMemoryStore(settings.database_path)
        workflow_manager = StrategyWorkflowManager(llm_service=llm_service, rag_service=rag_service)

        app.state.settings = settings
        app.state.llm = llm_service
        app.state.rag = rag_service
        app.state.memory = memory_store
        app.state.workflow = workflow_manager
        logger.info("Backend initialized in '%s' mode", llm_service.active_mode)
        yield
        logger.info("Shutting down %s", settings.app_name)
        for handler in list(logger.handlers):
            handler.close()
            logger.removeHandler(handler)

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Production multi-agent AI Startup Strategy Advisor powered by LangGraph, FastAPI, FAISS RAG, and Google Gemini.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error on %s %s: %s", request.method, request.url.path, exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "error": str(exc)},
        )

    app.include_router(router)
    return app


app = create_app()
