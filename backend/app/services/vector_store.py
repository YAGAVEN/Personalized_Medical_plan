"""
Vector Store Service
FAISS-based vector storage and retrieval for RAG
"""
from typing import List, Dict, Any, Tuple, Optional
import numpy as np
import faiss
import json
import os
from pathlib import Path
from app.core.config import settings
from app.core.logging import logger
from app.services.embedding_service import get_embedding_service


class VectorStore:
    """
    FAISS-based vector store for semantic search
    Handles medical corpus indexing and retrieval
    """
    
    def __init__(self):
        self.index_path = settings.vector_index_path
        self.embedding_dim = settings.embedding_dim
        self.index: Optional[faiss.Index] = None
        self.documents: List[Dict[str, Any]] = []
        self.embedding_service = get_embedding_service()
        
        # Create index directory
        Path(self.index_path).mkdir(parents=True, exist_ok=True)
    
    def initialize_index(self, dimension: Optional[int] = None):
        """
        Initialize FAISS index
        
        Args:
            dimension: Embedding dimension (uses config default if not provided)
        """
        dim = dimension or self.embedding_dim
        
        # Use IndexFlatIP for inner product (cosine similarity after normalization)
        self.index = faiss.IndexFlatIP(dim)
        logger.info(f"Initialized FAISS index with dimension {dim}")
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """
        Add documents to the vector store
        
        Args:
            documents: List of document dictionaries with 'id', 'title', 'content', 'metadata'
        """
        if not self.index:
            self.initialize_index()
        
        if not documents:
            logger.warning("No documents to add")
            return
        
        logger.info(f"Adding {len(documents)} documents to vector store")
        
        # Extract text content for embedding
        texts = []
        for doc in documents:
            # Combine title and content for better retrieval
            title = doc.get('title', '')
            content = doc.get('content', '')
            abstract = doc.get('abstract', '')
            
            # Use abstract if available (more concise), otherwise full content
            text = f"{title}. {abstract if abstract else content[:1000]}"
            texts.append(text)
        
        # Generate embeddings
        embeddings = self.embedding_service.encode_text(texts)
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Add to index
        self.index.add(embeddings.astype('float32'))
        
        # Store documents
        self.documents.extend(documents)
        
        logger.info(f"Added {len(documents)} documents. Total documents: {len(self.documents)}")
    
    def search(
        self, 
        query: str, 
        top_k: Optional[int] = None,
        patient_context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant documents
        
        Args:
            query: Search query
            top_k: Number of results to return
            patient_context: Optional patient data for context-aware search
            
        Returns:
            List of relevant documents with scores
        """
        if not self.index or len(self.documents) == 0:
            logger.warning("Vector store is empty")
            return []
        
        k = top_k or settings.top_k_retrieval
        
        # Generate query embedding
        query_embedding = self.embedding_service.encode_query(query, patient_context)
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        
        # Normalize for cosine similarity
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding, min(k, len(self.documents)))
        
        # Prepare results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc['relevance_score'] = float(score)
                results.append(doc)
        
        logger.debug(f"Found {len(results)} relevant documents for query")
        return results
    
    def search_with_reranking(
        self,
        query: str,
        top_k: Optional[int] = None,
        rerank_top_k: Optional[int] = None,
        patient_context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search with two-stage retrieval and re-ranking
        
        Args:
            query: Search query
            top_k: Initial retrieval size
            rerank_top_k: Final number of results after re-ranking
            patient_context: Optional patient context
            
        Returns:
            Re-ranked list of documents
        """
        # Stage 1: Retrieve more candidates
        k = top_k or settings.top_k_retrieval
        candidates = self.search(query, k, patient_context)
        
        if not candidates:
            return []
        
        # Stage 2: Re-rank using more sophisticated scoring
        rerank_k = rerank_top_k or settings.rerank_top_k
        
        # Simple re-ranking: combine semantic similarity with keyword matching
        query_terms = set(query.lower().split())
        
        for doc in candidates:
            content = doc.get('content', '').lower()
            title = doc.get('title', '').lower()
            
            # Keyword overlap score
            content_terms = set(content.split())
            title_terms = set(title.split())
            
            content_overlap = len(query_terms & content_terms) / max(len(query_terms), 1)
            title_overlap = len(query_terms & title_terms) / max(len(query_terms), 1)
            
            # Combined score (70% semantic, 20% title match, 10% content match)
            doc['rerank_score'] = (
                0.7 * doc['relevance_score'] +
                0.2 * title_overlap +
                0.1 * content_overlap
            )
        
        # Sort by re-rank score
        candidates.sort(key=lambda x: x['rerank_score'], reverse=True)
        
        return candidates[:rerank_k]
    
    def save_index(self):
        """Save FAISS index and documents to disk"""
        if not self.index:
            logger.warning("No index to save")
            return
        
        try:
            # Save FAISS index
            index_file = os.path.join(self.index_path, "faiss.index")
            faiss.write_index(self.index, index_file)
            
            # Save documents
            docs_file = os.path.join(self.index_path, "documents.json")
            with open(docs_file, 'w', encoding='utf-8') as f:
                json.dump(self.documents, f, indent=2)
            
            logger.info(f"Saved index to {index_file}")
            logger.info(f"Saved {len(self.documents)} documents to {docs_file}")
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
            raise
    
    def load_index(self):
        """Load FAISS index and documents from disk"""
        try:
            index_file = os.path.join(self.index_path, "faiss.index")
            docs_file = os.path.join(self.index_path, "documents.json")
            
            if not os.path.exists(index_file) or not os.path.exists(docs_file):
                logger.warning("No saved index found")
                return False
            
            # Load FAISS index
            self.index = faiss.read_index(index_file)
            
            # Load documents
            with open(docs_file, 'r', encoding='utf-8') as f:
                self.documents = json.load(f)
            
            logger.info(f"Loaded index with {self.index.ntotal} vectors")
            logger.info(f"Loaded {len(self.documents)} documents")
            return True
        except Exception as e:
            logger.error(f"Failed to load index: {e}")
            return False
    
    def clear_index(self):
        """Clear the vector store"""
        self.initialize_index()
        self.documents = []
        logger.info("Cleared vector store")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        return {
            "total_documents": len(self.documents),
            "index_size": self.index.ntotal if self.index else 0,
            "embedding_dimension": self.embedding_dim,
            "index_path": self.index_path
        }


# Global vector store instance
_vector_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    """Get or create global vector store instance"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
        # Try to load existing index
        _vector_store.load_index()
        if not _vector_store.index:
            _vector_store.initialize_index()
    return _vector_store
