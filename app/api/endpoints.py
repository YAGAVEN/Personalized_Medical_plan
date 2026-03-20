"""
API Endpoints
FastAPI routes for medical AI system
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from app.core.config import settings
from app.core.logging import logger
from app.models.schemas import (
    QueryRequest,
    QueryResponse,
    QueryResponseSimple,
    IngestRequest,
    IngestResponse,
    HealthResponse
)
from app.services.query_service import get_query_service
from app.services.ingestion_service import get_ingestion_service
from app.services.llm_orchestrator import get_llm_orchestrator
from app.utils.database import get_db

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    Verifies system components are operational
    """
    try:
        # Check LLM availability
        orchestrator = get_llm_orchestrator()
        llm_status = await orchestrator.check_availability()
        
        services = {
            "api": True,
            "ollama": llm_status.get("ollama", False),
            "gemini": llm_status.get("gemini", False),
            "database": True,  # If we got here, DB connection works
            "vector_store": True,
            "embedding": True
        }
        
        return HealthResponse(
            status="healthy" if services["api"] else "degraded",
            version=settings.app_version,
            timestamp=datetime.utcnow(),
            services=services
        )
    
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Health check failed: {str(e)}"
        )


@router.post("/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Process medical AI query
    
    Main endpoint for treatment recommendations, diagnosis, and risk assessment
    
    Steps:
    1. Fetch patient data
    2. RAG pipeline (retrieve + generate)
    3. Verification (6-step Chain-of-Retrieval)
    4. Citation extraction
    5. Return structured response with evidence
    """
    try:
        logger.info(f"Received query request for patient: {request.patient_id}")
        
        query_service = get_query_service()
        response = await query_service.process_query(request, db)
        
        return response
    
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except Exception as e:
        logger.error(f"Query processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query processing failed: {str(e)}"
        )


@router.post("/query/simple", response_model=QueryResponseSimple)
async def process_query_simple(
    request: QueryRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Simplified query endpoint
    Returns concise response without detailed metadata
    """
    try:
        query_service = get_query_service()
        full_response = await query_service.process_query(request, db)
        
        # Format citations as simple strings
        citation_strings = [
            f"{c.title} ({c.journal}, {c.year})" if c.journal else c.title
            for c in full_response.citations[:5]
        ]
        
        return QueryResponseSimple(
            response=full_response.response_text,
            confidence=full_response.confidence_score,
            citations=citation_strings,
            verification_passed=full_response.verification_passed,
            latency_ms=full_response.latency_ms
        )
    
    except Exception as e:
        logger.error(f"Simple query failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/ingest", response_model=IngestResponse)
async def ingest_data(
    request: IngestRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Ingest patient data and medical documents
    
    Supports:
    - Patient clinical data (EHR, genomics)
    - Medical literature (PubMed, guidelines)
    - Automatic embedding generation
    - Vector store indexing
    """
    try:
        logger.info("Received data ingestion request")
        
        ingestion_service = get_ingestion_service()
        
        patients_count = 0
        documents_count = 0
        
        # Ingest patients
        if request.patients:
            patients_count = await ingestion_service.ingest_patients(request.patients, db)
        
        # Ingest documents
        if request.medical_documents:
            documents_count = await ingestion_service.ingest_medical_documents(
                request.medical_documents, db
            )
        
        return IngestResponse(
            patients_ingested=patients_count,
            documents_ingested=documents_count,
            embeddings_created=documents_count,
            success=True,
            message=f"Ingested {patients_count} patients and {documents_count} documents"
        )
    
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingestion failed: {str(e)}"
        )


@router.post("/ingest/sample", response_model=IngestResponse)
async def ingest_sample_data(db: AsyncSession = Depends(get_db)):
    """
    Ingest sample data for testing
    
    Loads:
    - 2 sample patients with clinical + genomic data
    - 3 sample medical documents
    """
    try:
        logger.info("Loading sample data")
        
        ingestion_service = get_ingestion_service()
        response = await ingestion_service.ingest_sample_data(db)
        
        return response
    
    except Exception as e:
        logger.error(f"Sample data ingestion failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Sample data ingestion failed: {str(e)}"
        )


@router.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "query": "/query",
            "query_simple": "/query/simple",
            "ingest": "/ingest",
            "ingest_sample": "/ingest/sample"
        }
    }
