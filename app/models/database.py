"""
Database Models
SQLAlchemy models for patient data, queries, and citations
"""
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Patient(Base):
    """Patient information and clinical data"""
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String(100), unique=True, nullable=False, index=True)
    age = Column(Integer)
    gender = Column(String(20))
    
    # Clinical data (structured EHR)
    vitals = Column(JSON, default={})  # {"heart_rate": 72, "bp_systolic": 120, ...}
    labs = Column(JSON, default={})    # {"glucose": 95, "cholesterol": 180, ...}
    medications = Column(JSON, default=[])  # ["metformin", "lisinopril"]
    diagnoses = Column(JSON, default=[])    # ["type_2_diabetes", "hypertension"]
    
    # Genomic data
    polygenic_risk_scores = Column(JSON, default={})  # {"diabetes": 0.75, "cvd": 0.62}
    genetic_markers = Column(JSON, default={})  # {"HLA-B*5701": "positive"}
    
    # History
    medical_history = Column(Text)
    family_history = Column(Text)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    queries = relationship("Query", back_populates="patient")


class Query(Base):
    """AI queries and treatment recommendations"""
    __tablename__ = "queries"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    
    # Query details
    query_text = Column(Text, nullable=False)
    query_type = Column(String(50))  # "treatment", "diagnosis", "risk_assessment"
    complexity_score = Column(Float)  # 0-100
    
    # LLM routing
    llm_used = Column(String(50))  # "ollama", "gemini"
    fallback_occurred = Column(Boolean, default=False)
    
    # Response
    response_text = Column(Text)
    confidence_score = Column(Float)
    
    # RAG context
    retrieved_chunks = Column(JSON, default=[])
    context_used = Column(Text)
    
    # Verification
    verification_passed = Column(Boolean, default=False)
    verification_results = Column(JSON, default={})
    
    # Performance
    latency_ms = Column(Float)
    tokens_used = Column(Integer)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="queries")
    citations = relationship("Citation", back_populates="query")
    evidence = relationship("Evidence", back_populates="query")


class Citation(Base):
    """Medical literature citations"""
    __tablename__ = "citations"
    
    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("queries.id"), nullable=False)
    
    # Citation details
    title = Column(String(500))
    authors = Column(Text)
    journal = Column(String(200))
    year = Column(Integer)
    doi = Column(String(200))
    pubmed_id = Column(String(50), index=True)
    url = Column(String(500))
    
    # Relevance
    relevance_score = Column(Float)
    citation_context = Column(Text)  # Where/why this was cited
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    query = relationship("Query", back_populates="citations")


class Evidence(Base):
    """Evidence verification records"""
    __tablename__ = "evidence"
    
    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("queries.id"), nullable=False)
    
    # Claim
    claim_text = Column(Text, nullable=False)
    claim_type = Column(String(50))  # "treatment", "diagnosis", "risk_factor"
    
    # Verification
    verification_step = Column(Integer)  # 1-6
    verification_status = Column(String(20))  # "verified", "contradicted", "insufficient"
    confidence = Column(Float)
    
    # Supporting evidence
    supporting_sources = Column(JSON, default=[])
    contradicting_sources = Column(JSON, default=[])
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    query = relationship("Query", back_populates="evidence")


class MedicalCorpus(Base):
    """Medical literature corpus for RAG"""
    __tablename__ = "medical_corpus"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Document details
    document_id = Column(String(100), unique=True, index=True)
    title = Column(String(500))
    content = Column(Text, nullable=False)
    abstract = Column(Text)
    
    # Metadata
    source = Column(String(50))  # "pubmed", "clinical_guideline"
    pubmed_id = Column(String(50), index=True)
    doi = Column(String(200))
    authors = Column(Text)
    journal = Column(String(200))
    year = Column(Integer)
    
    # Indexing
    embedding_indexed = Column(Boolean, default=False)
    last_indexed = Column(DateTime)
    
    # Classification
    topics = Column(JSON, default=[])  # ["diabetes", "cardiovascular"]
    mesh_terms = Column(JSON, default=[])  # Medical Subject Headings
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
