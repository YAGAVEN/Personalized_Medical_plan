"""
RAG Service
Retrieval-Augmented Generation pipeline
"""
from typing import List, Dict, Any, Optional
from app.core.config import settings
from app.core.logging import logger
from app.services.vector_store import get_vector_store
from app.services.llm_orchestrator import get_llm_orchestrator
from app.services.prompts import PromptTemplates
from app.models.schemas import QueryType


class RAGService:
    """
    Retrieval-Augmented Generation service
    Implements multi-step RAG pipeline with query expansion
    """
    
    def __init__(self):
        self.vector_store = get_vector_store()
        self.llm = get_llm_orchestrator()
        self.prompts = PromptTemplates()
        self.query_expansion_enabled = settings.query_expansion
        self.top_k = settings.top_k_retrieval
        self.rerank_top_k = settings.rerank_top_k
    
    async def retrieve_context(
        self,
        query: str,
        patient_data: Optional[Dict[str, Any]] = None,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context from medical corpus
        
        Args:
            query: Search query
            patient_data: Optional patient context
            top_k: Number of results
            
        Returns:
            List of relevant documents
        """
        k = top_k or self.top_k
        
        # Query expansion
        if self.query_expansion_enabled:
            expanded_queries = await self._expand_query(query, patient_data)
            logger.debug(f"Expanded query into {len(expanded_queries)} variants")
        else:
            expanded_queries = [query]
        
        # Retrieve for each query variant
        all_results = []
        for exp_query in expanded_queries:
            results = self.vector_store.search_with_reranking(
                query=exp_query,
                top_k=k,
                rerank_top_k=self.rerank_top_k,
                patient_context=patient_data
            )
            all_results.extend(results)
        
        # Deduplicate by document ID
        seen_ids = set()
        unique_results = []
        for doc in all_results:
            doc_id = doc.get('document_id', doc.get('id'))
            if doc_id not in seen_ids:
                seen_ids.add(doc_id)
                unique_results.append(doc)
        
        # Sort by relevance and take top K
        unique_results.sort(key=lambda x: x.get('rerank_score', x.get('relevance_score', 0)), reverse=True)
        final_results = unique_results[:self.rerank_top_k]
        
        logger.info(f"Retrieved {len(final_results)} relevant documents")
        return final_results
    
    async def _expand_query(
        self,
        query: str,
        patient_data: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        Expand query with medical terminology and related concepts
        
        Args:
            query: Original query
            patient_data: Patient context
            
        Returns:
            List of expanded queries
        """
        # Include original query
        queries = [query]
        
        # Add patient-specific terms
        if patient_data:
            # Add diagnoses
            if patient_data.get('diagnoses'):
                for diagnosis in patient_data['diagnoses'][:2]:
                    queries.append(f"{query} {diagnosis}")
            
            # Add high-risk genetic factors
            if patient_data.get('polygenic_risk_scores'):
                high_risk = [
                    condition for condition, score in patient_data['polygenic_risk_scores'].items()
                    if score > 0.7
                ]
                for condition in high_risk[:1]:
                    queries.append(f"{query} {condition} genetic risk")
        
        # Medical synonyms and related terms (simplified)
        # In production, use medical ontologies like UMLS/MeSH
        synonym_expansions = []
        
        query_lower = query.lower()
        if 'diabetes' in query_lower:
            synonym_expansions.append(query.replace('diabetes', 'hyperglycemia'))
        if 'hypertension' in query_lower:
            synonym_expansions.append(query.replace('hypertension', 'high blood pressure'))
        if 'treatment' in query_lower:
            synonym_expansions.extend([
                query.replace('treatment', 'therapy'),
                query.replace('treatment', 'management')
            ])
        
        queries.extend(synonym_expansions[:2])
        
        # Limit total expansions
        return queries[:3]
    
    async def generate_response(
        self,
        query: str,
        query_type: QueryType,
        patient_data: Dict[str, Any],
        retrieved_context: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate response using LLM with retrieved context
        
        Args:
            query: User query
            query_type: Type of query
            patient_data: Patient information
            retrieved_context: Retrieved medical evidence
            
        Returns:
            LLM response with metadata
        """
        # Select appropriate prompt template
        if query_type == QueryType.TREATMENT:
            prompt = self.prompts.treatment_recommendation_prompt(
                query, patient_data, retrieved_context
            )
        elif query_type == QueryType.DIAGNOSIS:
            prompt = self.prompts.diagnosis_prompt(
                query, patient_data, retrieved_context
            )
        elif query_type == QueryType.RISK_ASSESSMENT:
            prompt = self.prompts.risk_assessment_prompt(
                query, patient_data, retrieved_context
            )
        else:
            # Default to treatment
            prompt = self.prompts.treatment_recommendation_prompt(
                query, patient_data, retrieved_context
            )
        
        # Get system prompt
        system_prompt = self.prompts.system_prompt_medical()
        
        # Generate with LLM
        logger.info(f"Generating {query_type.value} response")
        response = await self.llm.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            patient_data=patient_data,
            temperature=0.7
        )
        
        return response
    
    async def rag_pipeline(
        self,
        query: str,
        query_type: QueryType,
        patient_data: Dict[str, Any],
        top_k: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Full RAG pipeline: retrieve + generate
        
        Args:
            query: User query
            query_type: Query type
            patient_data: Patient information
            top_k: Number of documents to retrieve
            
        Returns:
            Complete RAG response with context and generation
        """
        # Step 1: Retrieve relevant context
        logger.info("RAG Step 1: Retrieving context")
        retrieved_context = await self.retrieve_context(query, patient_data, top_k)
        
        # Step 2: Generate response
        logger.info("RAG Step 2: Generating response")
        llm_response = await self.generate_response(
            query, query_type, patient_data, retrieved_context
        )
        
        # Combine results
        return {
            "response_text": llm_response.get("response", ""),
            "retrieved_context": retrieved_context,
            "llm_provider": llm_response.get("provider"),
            "tokens_used": llm_response.get("tokens", 0),
            "complexity_score": llm_response.get("complexity_score", 0),
            "fallback_occurred": llm_response.get("fallback_occurred", False)
        }


# Global RAG service instance
_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """Get or create global RAG service instance"""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service
