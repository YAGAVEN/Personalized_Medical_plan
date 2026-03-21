"""
Verification Service
Chain-of-Retrieval 6-step verification pipeline
Minimizes hallucinations through evidence-based validation
"""
from typing import List, Dict, Any, Tuple, Optional
import re
from app.core.config import settings
from app.core.logging import logger
from app.services.vector_store import get_vector_store
from app.services.llm_orchestrator import get_llm_orchestrator
from app.services.prompts import PromptTemplates
from app.models.schemas import VerificationStatus


class VerificationService:
    """
    6-step verification pipeline for medical claims
    Implements Chain-of-Retrieval as specified in PRD
    """
    
    def __init__(self):
        self.vector_store = get_vector_store()
        self.llm = get_llm_orchestrator()
        self.prompts = PromptTemplates()
        self.enabled = settings.enable_verification
        self.num_steps = settings.verification_steps
        self.min_confidence = settings.min_citation_confidence
    
    async def verify_response(
        self,
        response_text: str,
        query_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Verify medical response through 6-step pipeline
        
        Args:
            response_text: Generated response to verify
            query_context: Context including query and patient data
            
        Returns:
            Verification results with evidence
        """
        if not self.enabled:
            logger.info("Verification disabled")
            return {
                "verified": True,
                "verification_passed": True,
                "steps_completed": 0,
                "claims": [],
                "evidence": []
            }
        
        logger.info("Starting 6-step verification pipeline")
        
        # Step 1: Extract claims
        claims = await self._extract_claims(response_text)
        logger.info(f"Step 1: Extracted {len(claims)} claims")
        
        # Step 2: Categorize claims
        categorized_claims = await self._categorize_claims(claims)
        logger.info(f"Step 2: Categorized claims")
        
        # Step 3: Retrieve evidence for each claim
        evidence_by_claim = {}
        for claim in categorized_claims:
            evidence = await self._retrieve_evidence_for_claim(claim)
            evidence_by_claim[claim['id']] = evidence
        logger.info(f"Step 3: Retrieved evidence for all claims")
        
        # Step 4: Verify each claim against evidence
        verification_results = []
        for claim in categorized_claims:
            evidence = evidence_by_claim[claim['id']]
            result = await self._verify_claim(claim, evidence)
            verification_results.append(result)
        logger.info(f"Step 4: Verified all claims")
        
        # Step 5: Check for contradictions
        contradictions = await self._check_contradictions(verification_results)
        logger.info(f"Step 5: Found {len(contradictions)} contradictions")
        
        # Step 6: Generate verification summary
        summary = await self._generate_verification_summary(
            verification_results,
            contradictions
        )
        logger.info(f"Step 6: Generated verification summary")
        
        # Determine if verification passed
        verified_count = sum(
            1 for r in verification_results 
            if r['status'] == VerificationStatus.VERIFIED
        )
        total_claims = len(verification_results)
        verification_rate = verified_count / total_claims if total_claims > 0 else 0
        
        # Pass if > 80% of claims are verified and no critical contradictions
        critical_contradictions = [
            c for c in contradictions 
            if c.get('severity') == 'critical'
        ]
        
        passed = (verification_rate >= 0.8 and len(critical_contradictions) == 0)
        
        return {
            "verified": passed,
            "verification_passed": passed,
            "verification_rate": verification_rate,
            "steps_completed": 6,
            "claims": categorized_claims,
            "verification_results": verification_results,
            "contradictions": contradictions,
            "summary": summary,
            "evidence": list(evidence_by_claim.values())
        }
    
    async def _extract_claims(self, text: str) -> List[str]:
        """
        Step 1: Extract verifiable claims from text
        """
        # Simple sentence splitting (in production, use spaCy/stanza)
        sentences = re.split(r'[.!?]+', text)
        
        # Filter for medical claims (sentences with medical keywords)
        medical_keywords = [
            'treatment', 'therapy', 'medication', 'drug', 'diagnosis',
            'risk', 'recommend', 'should', 'evidence', 'study', 'clinical',
            'patient', 'disease', 'condition', 'symptom', 'test'
        ]
        
        claims = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:  # Skip very short sentences
                continue
            
            # Check if contains medical keywords
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in medical_keywords):
                claims.append(sentence)
        
        return claims[:10]  # Limit to top 10 claims
    
    async def _categorize_claims(self, claims: List[str]) -> List[Dict[str, Any]]:
        """
        Step 2: Categorize claims by type
        """
        categorized = []
        for i, claim in enumerate(claims):
            claim_lower = claim.lower()
            
            # Simple rule-based categorization
            if any(word in claim_lower for word in ['treat', 'therapy', 'medication', 'drug']):
                claim_type = 'treatment'
            elif any(word in claim_lower for word in ['diagnos', 'condition', 'disease']):
                claim_type = 'diagnosis'
            elif any(word in claim_lower for word in ['risk', 'probability', 'chance']):
                claim_type = 'risk_factor'
            elif any(word in claim_lower for word in ['test', 'screen', 'monitor']):
                claim_type = 'diagnostic_test'
            else:
                claim_type = 'general'
            
            categorized.append({
                'id': i,
                'text': claim,
                'type': claim_type
            })
        
        return categorized
    
    async def _retrieve_evidence_for_claim(self, claim: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Step 3: Retrieve supporting evidence for claim
        """
        claim_text = claim['text']
        
        # Search for relevant evidence
        evidence = self.vector_store.search_with_reranking(
            query=claim_text,
            top_k=10,
            rerank_top_k=3
        )
        
        return evidence
    
    async def _verify_claim(
        self,
        claim: Dict[str, Any],
        evidence: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Step 4: Verify claim against evidence
        """
        if not evidence:
            return {
                'claim_id': claim['id'],
                'claim_text': claim['text'],
                'status': VerificationStatus.INSUFFICIENT,
                'confidence': 0.0,
                'reasoning': 'No evidence found'
            }
        
        # Use LLM to verify
        verification_prompt = self.prompts.verification_prompt(
            claim['text'],
            evidence
        )
        
        try:
            response = await self.llm.generate(
                prompt=verification_prompt,
                temperature=0.3  # Lower temperature for verification
            )
            
            response_text = response.get('response', '').lower()
            
            # Parse verification result
            if 'verified' in response_text and 'contradicted' not in response_text:
                status = VerificationStatus.VERIFIED
                confidence = 0.9
            elif 'contradicted' in response_text:
                status = VerificationStatus.CONTRADICTED
                confidence = 0.8
            else:
                status = VerificationStatus.INSUFFICIENT
                confidence = 0.5
            
            return {
                'claim_id': claim['id'],
                'claim_text': claim['text'],
                'claim_type': claim['type'],
                'status': status,
                'confidence': confidence,
                'reasoning': response_text[:200],
                'evidence_count': len(evidence)
            }
        
        except Exception as e:
            logger.error(f"Verification failed for claim: {e}")
            return {
                'claim_id': claim['id'],
                'claim_text': claim['text'],
                'status': VerificationStatus.INSUFFICIENT,
                'confidence': 0.0,
                'reasoning': f'Verification error: {str(e)}'
            }
    
    async def _check_contradictions(
        self,
        verification_results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Step 5: Check for contradictions between claims
        """
        contradictions = []
        
        # Find contradicted claims
        contradicted = [
            r for r in verification_results 
            if r['status'] == VerificationStatus.CONTRADICTED
        ]
        
        for result in contradicted:
            # Determine severity based on claim type
            severity = 'critical' if result['claim_type'] in ['treatment', 'diagnosis'] else 'moderate'
            
            contradictions.append({
                'claim_id': result['claim_id'],
                'claim_text': result['claim_text'],
                'severity': severity,
                'reasoning': result['reasoning']
            })
        
        return contradictions
    
    async def _generate_verification_summary(
        self,
        verification_results: List[Dict[str, Any]],
        contradictions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Step 6: Generate verification summary
        """
        total = len(verification_results)
        verified = sum(1 for r in verification_results if r['status'] == VerificationStatus.VERIFIED)
        contradicted = sum(1 for r in verification_results if r['status'] == VerificationStatus.CONTRADICTED)
        insufficient = sum(1 for r in verification_results if r['status'] == VerificationStatus.INSUFFICIENT)
        
        return {
            'total_claims': total,
            'verified_claims': verified,
            'contradicted_claims': contradicted,
            'insufficient_evidence': insufficient,
            'verification_rate': verified / total if total > 0 else 0,
            'critical_contradictions': len([c for c in contradictions if c.get('severity') == 'critical']),
            'safety_score': (verified - contradicted * 2) / total if total > 0 else 0
        }


# Global verification service instance
_verification_service: Optional[VerificationService] = None


def get_verification_service() -> VerificationService:
    """Get or create global verification service instance"""
    global _verification_service
    if _verification_service is None:
        _verification_service = VerificationService()
    return _verification_service
