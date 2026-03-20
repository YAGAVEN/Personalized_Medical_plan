"""
Pydantic Schemas
Request/Response validation models
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class QueryType(str, Enum):
    """Query types"""
    TREATMENT = "treatment"
    DIAGNOSIS = "diagnosis"
    RISK_ASSESSMENT = "risk_assessment"
    MEDICATION_REVIEW = "medication_review"


class LLMProvider(str, Enum):
    """LLM providers"""
    OLLAMA = "ollama"
    GEMINI = "gemini"


class VerificationStatus(str, Enum):
    """Verification statuses"""
    VERIFIED = "verified"
    CONTRADICTED = "contradicted"
    INSUFFICIENT = "insufficient"
    PENDING = "pending"


# Patient Schemas
class PatientBase(BaseModel):
    """Base patient schema"""
    patient_id: str
    age: Optional[int] = None
    gender: Optional[str] = None
    vitals: Optional[Dict[str, float]] = {}
    labs: Optional[Dict[str, float]] = {}
    medications: Optional[List[str]] = []
    diagnoses: Optional[List[str]] = []
    polygenic_risk_scores: Optional[Dict[str, float]] = {}
    genetic_markers: Optional[Dict[str, str]] = {}
    medical_history: Optional[str] = None
    family_history: Optional[str] = None


class PatientCreate(PatientBase):
    """Create patient request"""
    pass


class PatientResponse(PatientBase):
    """Patient response"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Query Schemas
class QueryRequest(BaseModel):
    """AI query request"""
    patient_id: str
    query_text: str
    query_type: QueryType = QueryType.TREATMENT
    include_citations: bool = True
    enable_verification: bool = True
    
    @validator('query_text')
    def validate_query_text(cls, v):
        if not v or len(v.strip()) < 10:
            raise ValueError("Query text must be at least 10 characters")
        return v


class CitationItem(BaseModel):
    """Citation information"""
    title: str
    authors: Optional[str] = None
    journal: Optional[str] = None
    year: Optional[int] = None
    doi: Optional[str] = None
    pubmed_id: Optional[str] = None
    url: Optional[str] = None
    relevance_score: float
    citation_context: str


class EvidenceItem(BaseModel):
    """Evidence verification item"""
    claim_text: str
    verification_status: VerificationStatus
    confidence: float
    supporting_sources: List[str] = []
    contradicting_sources: List[str] = []


class QueryResponse(BaseModel):
    """AI query response"""
    query_id: int
    patient_id: str
    query_text: str
    response_text: str
    confidence_score: float
    llm_used: LLMProvider
    fallback_occurred: bool
    
    # RAG information
    retrieved_chunks: List[str] = []
    
    # Verification
    verification_passed: bool
    verification_summary: Dict[str, Any] = {}
    
    # Citations
    citations: List[CitationItem] = []
    
    # Evidence
    evidence: List[EvidenceItem] = []
    
    # Performance
    latency_ms: float
    tokens_used: Optional[int] = None
    
    # Metadata
    created_at: datetime


class QueryResponseSimple(BaseModel):
    """Simplified query response"""
    response: str
    confidence: float
    citations: List[str] = []
    verification_passed: bool
    latency_ms: float


# Ingest Schemas
class IngestRequest(BaseModel):
    """Data ingestion request"""
    patients: Optional[List[PatientCreate]] = []
    medical_documents: Optional[List[Dict[str, Any]]] = []


class IngestResponse(BaseModel):
    """Data ingestion response"""
    patients_ingested: int
    documents_ingested: int
    embeddings_created: int
    success: bool
    message: str


# Health Check
class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime
    services: Dict[str, bool]
    
    
# Error Response
class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
