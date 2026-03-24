"""
LLM Orchestrator
Hybrid routing between Ollama (fast/local) and Gemini (complex reasoning)
"""
from typing import Dict, Any, Optional, List
from enum import Enum
import re
from app.core.config import settings
from app.core.logging import logger
from app.services.ollama_client import get_ollama_client
from app.services.gemini_client import get_gemini_client
from app.models.schemas import LLMProvider


class QueryComplexity(Enum):
    """Query complexity levels"""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


class LLMOrchestrator:
    """
    Orchestrates LLM selection based on query complexity
    
    Strategy:
    - Simple queries → Ollama (fast, local)
    - Complex reasoning → Gemini (powerful, cloud)
    - Automatic fallback handling
    """
    
    def __init__(self):
        self.ollama = get_ollama_client()
        self.gemini = get_gemini_client()
        self.use_hybrid = settings.use_hybrid_llm
        self.complexity_threshold = settings.llm_complexity_threshold
        self.fallback_to_gemini = settings.fallback_to_gemini
    
    def assess_complexity(self, query: str, patient_data: Optional[Dict[str, Any]] = None) -> int:
        """
        Assess query complexity (0-100)
        
        Factors:
        - Query length
        - Medical terminology density
        - Multi-modal data presence
        - Reasoning indicators
        
        Args:
            query: Query text
            patient_data: Optional patient context
            
        Returns:
            Complexity score (0-100)
        """
        score = 0
        
        # Base score from query length
        query_length = len(query.split())
        if query_length < 10:
            score += 10
        elif query_length < 30:
            score += 30
        else:
            score += 50
        
        # Complex medical terminology
        complex_terms = [
            'polygenic', 'genomic', 'pharmacogenomic', 'differential diagnosis',
            'pathophysiology', 'contraindication', 'comorbidity', 'prognosis',
            'treatment protocol', 'clinical trial', 'evidence-based',
            'risk stratification', 'biomarker', 'phenotype'
        ]
        
        query_lower = query.lower()
        medical_term_count = sum(1 for term in complex_terms if term in query_lower)
        score += min(medical_term_count * 10, 30)
        
        # Reasoning indicators
        reasoning_patterns = [
            r'\bwhy\b', r'\bhow\b', r'\bexplain\b', r'\bcompare\b',
            r'\banalyze\b', r'\bevaluate\b', r'\bdifferentiate\b',
            r'\bconsider\b', r'\brecommend\b'
        ]
        
        reasoning_count = sum(1 for pattern in reasoning_patterns if re.search(pattern, query_lower))
        score += min(reasoning_count * 5, 15)
        
        # Multi-modal data presence
        if patient_data:
            if patient_data.get('polygenic_risk_scores'):
                score += 15
            if patient_data.get('genetic_markers'):
                score += 10
            if len(patient_data.get('diagnoses', [])) > 2:
                score += 5
        
        # Cap at 100
        return min(score, 100)
    
    def select_provider(self, complexity_score: int) -> LLMProvider:
        """
        Select LLM provider based on complexity
        
        Args:
            complexity_score: Complexity score (0-100)
            
        Returns:
            Selected LLM provider
        """
        if not self.use_hybrid:
            # If hybrid disabled, prefer Ollama (local)
            return LLMProvider.OLLAMA
        
        if complexity_score >= self.complexity_threshold:
            logger.debug(f"Using Gemini for complex query (score: {complexity_score})")
            return LLMProvider.GEMINI
        else:
            logger.debug(f"Using Ollama for simple query (score: {complexity_score})")
            return LLMProvider.OLLAMA
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        patient_data: Optional[Dict[str, Any]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        force_provider: Optional[LLMProvider] = None
    ) -> Dict[str, Any]:
        """
        Generate completion with hybrid routing
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            patient_data: Optional patient context
            temperature: Sampling temperature
            max_tokens: Max tokens to generate
            force_provider: Force specific provider (bypass routing)
            
        Returns:
            Response dictionary with 'response', 'provider', 'tokens', 'fallback_occurred'
        """
        # Assess complexity
        complexity_score = self.assess_complexity(prompt, patient_data)
        
        # Select provider
        provider = force_provider or self.select_provider(complexity_score)
        
        fallback_occurred = False
        
        try:
            if provider == LLMProvider.OLLAMA:
                # Try Ollama first
                try:
                    response = await self.ollama.generate(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )
                    response['provider'] = LLMProvider.OLLAMA
                    response['complexity_score'] = complexity_score
                    response['fallback_occurred'] = False
                    return response
                
                except Exception as e:
                    logger.warning(f"Ollama failed: {e}")
                    
                    if self.fallback_to_gemini:
                        logger.info("Falling back to Gemini")
                        fallback_occurred = True
                        provider = LLMProvider.GEMINI
                    else:
                        raise
            
            if provider == LLMProvider.GEMINI:
                # Use Gemini
                response = await self.gemini.generate(
                    prompt=prompt,
                    system_instruction=system_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                response['provider'] = LLMProvider.GEMINI
                response['complexity_score'] = complexity_score
                response['fallback_occurred'] = fallback_occurred
                return response
        
        except Exception as e:
            logger.error(f"All LLM providers failed: {e}")
            raise
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        patient_data: Optional[Dict[str, Any]] = None,
        temperature: float = 0.7,
        force_provider: Optional[LLMProvider] = None
    ) -> Dict[str, Any]:
        """
        Chat-style interaction with hybrid routing
        
        Args:
            messages: List of message dicts
            patient_data: Optional patient context
            temperature: Sampling temperature
            force_provider: Force specific provider
            
        Returns:
            Response dictionary
        """
        # Get last user message for complexity assessment
        last_message = messages[-1]['content'] if messages else ""
        complexity_score = self.assess_complexity(last_message, patient_data)
        
        # Select provider
        provider = force_provider or self.select_provider(complexity_score)
        
        fallback_occurred = False
        
        try:
            if provider == LLMProvider.OLLAMA:
                try:
                    response = await self.ollama.chat(
                        messages=messages,
                        temperature=temperature
                    )
                    response['provider'] = LLMProvider.OLLAMA
                    response['complexity_score'] = complexity_score
                    response['fallback_occurred'] = False
                    return response
                
                except Exception as e:
                    logger.warning(f"Ollama chat failed: {e}")
                    
                    if self.fallback_to_gemini:
                        logger.info("Falling back to Gemini")
                        fallback_occurred = True
                        provider = LLMProvider.GEMINI
                    else:
                        raise
            
            if provider == LLMProvider.GEMINI:
                response = await self.gemini.chat(
                    messages=messages,
                    temperature=temperature
                )
                response['provider'] = LLMProvider.GEMINI
                response['complexity_score'] = complexity_score
                response['fallback_occurred'] = fallback_occurred
                return response
        
        except Exception as e:
            logger.error(f"All LLM providers failed in chat: {e}")
            raise
    
    async def check_availability(self) -> Dict[str, bool]:
        """
        Check which LLM providers are available
        
        Returns:
            Dictionary of provider availability
        """
        ollama_available = await self.ollama.check_health()
        gemini_available = await self.gemini.check_health()
        
        return {
            "ollama": ollama_available,
            "gemini": gemini_available,
            "any_available": ollama_available or gemini_available
        }


# Global orchestrator instance
_orchestrator: Optional[LLMOrchestrator] = None


def get_llm_orchestrator() -> LLMOrchestrator:
    """Get or create global LLM orchestrator instance"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = LLMOrchestrator()
    return _orchestrator
