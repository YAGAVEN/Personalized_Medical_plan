"""
Query Service
Main orchestration service for medical AI queries
Coordinates RAG, verification, and citation extraction
"""
from typing import Dict, Any, Optional
import time
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.logging import logger
from app.models.database import Patient, Query as QueryDB, Citation as CitationDB, Evidence as EvidenceDB
from app.models.schemas import (
    QueryRequest, QueryResponse, QueryType, LLMProvider,
    CitationItem, EvidenceItem, VerificationStatus
)
from app.services.rag_service import get_rag_service
from app.services.verification_service import get_verification_service
from app.services.citation_service import get_citation_service


class QueryService:
    """
    Main service for processing medical AI queries
    Orchestrates: RAG → LLM → Verification → Citation
    """
    
    def __init__(self):
        self.rag_service = get_rag_service()
        self.verification_service = get_verification_service()
        self.citation_service = get_citation_service()
    
    async def process_query(
        self,
        request: QueryRequest,
        db: AsyncSession
    ) -> QueryResponse:
        """
        Process medical query end-to-end
        
        Args:
            request: Query request
            db: Database session
            
        Returns:
            Complete query response
        """
        start_time = time.time()
        
        logger.info(f"Processing query for patient: {request.patient_id}")
        logger.info(f"Query type: {request.query_type}")
        
        # Step 1: Fetch patient data
        patient = await self._get_patient(db, request.patient_id)
        if not patient:
            raise ValueError(f"Patient not found: {request.patient_id}")
        
        patient_data = self._patient_to_dict(patient)
        
        # Step 2: RAG pipeline (retrieve + generate)
        logger.info("Step 1: RAG Pipeline")
        rag_result = await self.rag_service.rag_pipeline(
            query=request.query_text,
            query_type=request.query_type,
            patient_data=patient_data
        )
        
        response_text = rag_result['response_text']
        retrieved_context = rag_result['retrieved_context']
        llm_provider = rag_result['llm_provider']
        tokens_used = rag_result['tokens_used']
        fallback_occurred = rag_result['fallback_occurred']
        complexity_score = rag_result['complexity_score']
        
        # Step 3: Verification (if enabled)
        logger.info("Step 2: Verification Pipeline")
        verification_result = None
        if request.enable_verification:
            verification_result = await self.verification_service.verify_response(
                response_text=response_text,
                query_context={
                    'query': request.query_text,
                    'patient_data': patient_data
                }
            )
        else:
            verification_result = {
                'verified': True,
                'verification_passed': True,
                'verification_results': [],
                'summary': {}
            }
        
        verification_passed = verification_result['verification_passed']
        
        # Step 4: Extract citations
        logger.info("Step 3: Citation Extraction")
        citations = []
        if request.include_citations:
            citations = self.citation_service.extract_citations(
                response_text=response_text,
                retrieved_context=retrieved_context
            )
        
        # Step 5: Format evidence items
        evidence_items = []
        if verification_result.get('verification_results'):
            for vr in verification_result['verification_results']:
                evidence_items.append(EvidenceItem(
                    claim_text=vr['claim_text'],
                    verification_status=vr['status'],
                    confidence=vr['confidence'],
                    supporting_sources=[],
                    contradicting_sources=[]
                ))
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        
        # Step 6: Save to database
        logger.info("Step 4: Saving to database")
        query_db = await self._save_query(
            db=db,
            patient=patient,
            request=request,
            response_text=response_text,
            retrieved_context=retrieved_context,
            llm_provider=llm_provider,
            tokens_used=tokens_used,
            fallback_occurred=fallback_occurred,
            complexity_score=complexity_score,
            verification_passed=verification_passed,
            verification_result=verification_result,
            citations=citations,
            evidence_items=evidence_items,
            latency_ms=latency_ms
        )
        
        # Prepare response
        response = QueryResponse(
            query_id=query_db.id,
            patient_id=request.patient_id,
            query_text=request.query_text,
            response_text=response_text,
            confidence_score=self._calculate_confidence(verification_result, len(citations)),
            llm_used=llm_provider,
            fallback_occurred=fallback_occurred,
            retrieved_chunks=[doc.get('title', '') for doc in retrieved_context[:5]],
            verification_passed=verification_passed,
            verification_summary=verification_result.get('summary', {}),
            citations=citations[:10],  # Limit to top 10
            evidence=evidence_items[:10],
            latency_ms=latency_ms,
            tokens_used=tokens_used,
            created_at=datetime.utcnow()
        )
        
        logger.info(f"Query processed successfully in {latency_ms:.2f}ms")
        return response
    
    async def _get_patient(self, db: AsyncSession, patient_id: str) -> Optional[Patient]:
        """Fetch patient from database"""
        result = await db.execute(
            select(Patient).where(Patient.patient_id == patient_id)
        )
        return result.scalar_one_or_none()
    
    def _patient_to_dict(self, patient: Patient) -> Dict[str, Any]:
        """Convert patient model to dictionary"""
        return {
            'patient_id': patient.patient_id,
            'age': patient.age,
            'gender': patient.gender,
            'vitals': patient.vitals or {},
            'labs': patient.labs or {},
            'medications': patient.medications or [],
            'diagnoses': patient.diagnoses or [],
            'polygenic_risk_scores': patient.polygenic_risk_scores or {},
            'genetic_markers': patient.genetic_markers or {},
            'medical_history': patient.medical_history,
            'family_history': patient.family_history
        }
    
    async def _save_query(
        self,
        db: AsyncSession,
        patient: Patient,
        request: QueryRequest,
        response_text: str,
        retrieved_context: list,
        llm_provider: LLMProvider,
        tokens_used: int,
        fallback_occurred: bool,
        complexity_score: float,
        verification_passed: bool,
        verification_result: dict,
        citations: list,
        evidence_items: list,
        latency_ms: float
    ) -> QueryDB:
        """Save query and related data to database"""
        
        # Create query record
        query_db = QueryDB(
            patient_id=patient.id,
            query_text=request.query_text,
            query_type=request.query_type.value,
            complexity_score=complexity_score,
            llm_used=llm_provider.value,
            fallback_occurred=fallback_occurred,
            response_text=response_text,
            confidence_score=self._calculate_confidence(verification_result, len(citations)),
            retrieved_chunks=[doc.get('title', '') for doc in retrieved_context],
            context_used=str(retrieved_context)[:5000],  # Truncate
            verification_passed=verification_passed,
            verification_results=verification_result,
            latency_ms=latency_ms,
            tokens_used=tokens_used
        )
        
        db.add(query_db)
        await db.flush()  # Get query ID
        
        # Save citations
        for citation in citations[:10]:
            citation_db = CitationDB(
                query_id=query_db.id,
                title=citation.title,
                authors=citation.authors,
                journal=citation.journal,
                year=citation.year,
                doi=citation.doi,
                pubmed_id=citation.pubmed_id,
                url=citation.url,
                relevance_score=citation.relevance_score,
                citation_context=citation.citation_context
            )
            db.add(citation_db)
        
        # Save evidence
        for i, evidence in enumerate(evidence_items[:10]):
            evidence_db = EvidenceDB(
                query_id=query_db.id,
                claim_text=evidence.claim_text,
                verification_step=i + 1,
                verification_status=evidence.verification_status.value,
                confidence=evidence.confidence,
                supporting_sources=evidence.supporting_sources,
                contradicting_sources=evidence.contradicting_sources
            )
            db.add(evidence_db)
        
        await db.commit()
        await db.refresh(query_db)
        
        return query_db
    
    def _calculate_confidence(self, verification_result: dict, citation_count: int) -> float:
        """
        Calculate overall confidence score
        
        Factors:
        - Verification rate
        - Number of citations
        - Safety score
        """
        if not verification_result:
            return 0.5
        
        summary = verification_result.get('summary', {})
        verification_rate = summary.get('verification_rate', 0.5)
        safety_score = summary.get('safety_score', 0.5)
        
        # Citation bonus
        citation_bonus = min(citation_count / 10, 0.2)
        
        # Combined confidence
        confidence = (verification_rate * 0.6 + safety_score * 0.3 + citation_bonus)
        
        return min(max(confidence, 0.0), 1.0)


# Global query service instance
_query_service: Optional[QueryService] = None


def get_query_service() -> QueryService:
    """Get or create global query service instance"""
    global _query_service
    if _query_service is None:
        _query_service = QueryService()
    return _query_service
