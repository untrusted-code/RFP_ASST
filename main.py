"""
RFP Assistant - Main FastAPI Application

This is the entry point for the RFP Assistant backend API.

Features:
- RESTful API for RFP processing
- Q&A library management
- Document upload and processing
- Question extraction and matching
- CORS enabled for frontend integration
"""

import logging
from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from database import engine, Base

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# LIFESPAN CONTEXT MANAGER
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.

    Startup:
    - Create database tables if they don't exist
    - Validate configuration
    - Initialize services

    Shutdown:
    - Clean up resources
    - Close connections
    """
    # Startup
    logger.info("🚀 Starting RFP Assistant API...")

    # Create database tables
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created/verified")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise

    # Log configuration
    logger.info(f"📝 Environment: {settings.environment}")
    logger.info(f"🗄️  Database: Connected")
    logger.info(f"🤖 Default LLM Provider: {settings.default_llm_provider}")
    logger.info(f"📁 Upload directory: {settings.upload_dir}")
    logger.info(f"📁 Export directory: {settings.export_dir}")

    yield

    # Shutdown
    logger.info("👋 Shutting down RFP Assistant API...")


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="RFP Assistant API",
    description="""
    **RFP Assistant** helps you efficiently respond to Request for Proposals (RFPs) 
    by automatically extracting questions and matching them to your Q&A library.

    ## Features

    * **Document Processing**: Upload RFPs in DOCX, PDF, XLSX, or TXT format
    * **Question Extraction**: AI-powered question extraction using OpenAI/Anthropic
    * **Smart Matching**: Automatic matching to Q&A library with confidence scores
    * **Review Workflow**: Edit and approve answers before export
    * **Q&A Library**: Manage your organization's knowledge base

    ## Workflow

    1. Upload an RFP document
    2. System extracts questions automatically
    3. Matches questions to Q&A library
    4. Review and edit answers
    5. Export completed RFP

    ## Authentication

    Currently no authentication required (Phase 0).
    Future phases will include user authentication and role-based access control.
    """,
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# ============================================================================
# CORS MIDDLEWARE
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/", tags=["Root"])
async def root() -> Dict[str, str]:
    """
    Root endpoint - API information.

    Returns:
        Dict with API name, version, and documentation links
    """
    return {
        "name": "RFP Assistant API",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc"
    }


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    from sqlalchemy import text

    health_status = {
        "status": "healthy",
        "api": "running",
        "environment": settings.environment
    }

    try:
        from database import get_db
        db = next(get_db())
        db.execute(text("SELECT 1"))
        db.close()
        health_status["database"] = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        health_status["database"] = "disconnected"
        health_status["status"] = "unhealthy"

    # Build API keys status as a comma-separated string
    api_keys_status = []
    if settings.openai_api_key and settings.openai_api_key != "":
        api_keys_status.append("openai")
    if settings.anthropic_api_key and settings.anthropic_api_key != "":
        api_keys_status.append("anthropic")

    health_status["llm_providers"] = ", ".join(api_keys_status) if api_keys_status else "none_configured"

    return health_status


# ============================================================================
# IMPORT AND INCLUDE ROUTERS
# ============================================================================

# Note: API routers will be imported here once they are created
# For now, we have the basic app structure ready

# Example of how routers will be added:
# from api import rfp_router, qa_library_router
# app.include_router(rfp_router, prefix="/api/rfp", tags=["RFP"])
# app.include_router(qa_library_router, prefix="/api/qa-library", tags=["Q&A Library"])


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Global exception handler for unhandled errors.

    Args:
        request: The request that caused the exception
        exc: The exception that was raised

    Returns:
        JSON response with error details
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.is_development else "An unexpected error occurred"
        }
    )


# ============================================================================
# STARTUP MESSAGE
# ============================================================================

logger.info("✅ FastAPI application initialized")
logger.info(f"📚 API Documentation available at: /docs")
logger.info(f"🔍 Alternative docs at: /redoc")

# ============================================================================
# MAIN (for direct execution)
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    logger.info(f"🚀 Starting server on {settings.host}:{settings.port}")

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.is_development,
        log_level=settings.log_level.lower()
    )