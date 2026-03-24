"""
Main FastAPI Application
Personalized Medical AI System
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.logging import logger
from app.api.endpoints import router
from app.utils.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")
    
    # Initialize database
    try:
        await init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
    
    # Initialize services (lazy loading on first use)
    logger.info("Services will be initialized on first use")
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")
    
    try:
        await close_db()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Database shutdown error: {e}")
    
    logger.info("Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    ## Personalized Medical AI System
    
    A production-grade AI system for evidence-based medical treatment planning.
    
    ### Features
    - **Multi-modal data fusion**: EHR + Genomic data integration
    - **Hybrid LLM orchestration**: Ollama (local) + Gemini (cloud reasoning)
    - **RAG pipeline**: Retrieval-Augmented Generation with medical corpus
    - **6-step verification**: Chain-of-Retrieval hallucination prevention
    - **Evidence citations**: PubMed and clinical guideline references
    
    ### Endpoints
    - `POST /query` - Process medical AI query (full response)
    - `POST /query/simple` - Simplified query endpoint
    - `POST /ingest` - Ingest patient data and medical documents
    - `POST /ingest/sample` - Load sample data for testing
    - `GET /health` - Health check
    
    ### Performance Targets
    - Latency: < 3 seconds
    - Correctness: > 90%
    - Citation accuracy: > 95%
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router, tags=["Medical AI"])


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return {
        "error": "Internal server error",
        "detail": str(exc) if settings.debug else "An error occurred"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
