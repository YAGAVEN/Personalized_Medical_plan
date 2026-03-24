"""
Citation Service
Extract and format medical citations from responses
"""
from typing import List, Dict, Any, Optional
import re
from app.core.logging import logger
from app.models.schemas import CitationItem


class CitationService:
    """
    Service for extracting and formatting medical citations
    """
    
    def extract_citations(
        self,
        response_text: str,
        retrieved_context: List[Dict[str, Any]]
    ) -> List[CitationItem]:
        """
        Extract citations from response and context
        
        Args:
            response_text: Generated response text
            retrieved_context: Retrieved documents
            
        Returns:
            List of citation items
        """
        citations = []
        
        # Extract citations from retrieved context
        for doc in retrieved_context:
            citation = self._create_citation_from_document(doc, response_text)
            if citation:
                citations.append(citation)
        
        logger.info(f"Extracted {len(citations)} citations")
        return citations
    
    def _create_citation_from_document(
        self,
        document: Dict[str, Any],
        response_text: str
    ) -> Optional[CitationItem]:
        """
        Create citation from document
        """
        try:
            # Extract fields
            title = document.get('title', 'Unknown')
            authors = document.get('authors', '')
            journal = document.get('journal', '')
            year = document.get('year')
            doi = document.get('doi', '')
            pubmed_id = document.get('pubmed_id', '')
            relevance_score = document.get('rerank_score', document.get('relevance_score', 0.0))
            
            # Create URL
            url = ''
            if pubmed_id:
                url = f"https://pubmed.ncbi.nlm.nih.gov/{pubmed_id}/"
            elif doi:
                url = f"https://doi.org/{doi}"
            
            # Determine citation context (where in response this is relevant)
            citation_context = self._find_citation_context(title, response_text)
            
            return CitationItem(
                title=title,
                authors=authors,
                journal=journal,
                year=year,
                doi=doi,
                pubmed_id=pubmed_id,
                url=url,
                relevance_score=relevance_score,
                citation_context=citation_context
            )
        
        except Exception as e:
            logger.error(f"Failed to create citation: {e}")
            return None
    
    def _find_citation_context(self, title: str, response_text: str) -> str:
        """
        Find where in the response this citation is relevant
        """
        # Extract key terms from title
        title_terms = set(re.findall(r'\b\w{4,}\b', title.lower()))
        
        # Split response into sentences
        sentences = re.split(r'[.!?]+', response_text)
        
        # Find most relevant sentence
        best_match = ""
        best_score = 0
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            sentence_terms = set(re.findall(r'\b\w{4,}\b', sentence_lower))
            
            # Calculate overlap
            overlap = len(title_terms & sentence_terms)
            if overlap > best_score:
                best_score = overlap
                best_match = sentence.strip()
        
        return best_match if best_match else "General reference"
    
    def format_citations_apa(self, citations: List[CitationItem]) -> List[str]:
        """
        Format citations in APA style
        """
        formatted = []
        for citation in citations:
            parts = []
            
            if citation.authors:
                parts.append(citation.authors)
            
            if citation.year:
                parts.append(f"({citation.year})")
            
            if citation.title:
                parts.append(citation.title)
            
            if citation.journal:
                parts.append(f"{citation.journal}.")
            
            if citation.doi:
                parts.append(f"https://doi.org/{citation.doi}")
            elif citation.pubmed_id:
                parts.append(f"PMID: {citation.pubmed_id}")
            
            formatted.append(". ".join(parts))
        
        return formatted
    
    def format_citations_inline(self, citations: List[CitationItem]) -> str:
        """
        Format citations for inline display
        """
        if not citations:
            return "No citations available"
        
        lines = ["\n📚 References:\n"]
        for i, citation in enumerate(citations, 1):
            line = f"[{i}] {citation.title}"
            if citation.authors:
                line += f" - {citation.authors[:50]}..."
            if citation.journal and citation.year:
                line += f" ({citation.journal}, {citation.year})"
            if citation.pubmed_id:
                line += f" | PMID: {citation.pubmed_id}"
            if citation.url:
                line += f"\n    🔗 {citation.url}"
            lines.append(line)
        
        return "\n".join(lines)


# Global citation service instance
_citation_service: Optional[CitationService] = None


def get_citation_service() -> CitationService:
    """Get or create global citation service instance"""
    global _citation_service
    if _citation_service is None:
        _citation_service = CitationService()
    return _citation_service
