"""
Embedding Service
Multi-modal embedding generation for medical data
"""
from typing import List, Dict, Any, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from app.core.config import settings
from app.core.logging import logger


class EmbeddingService:
    """
    Service for generating embeddings from text and structured data
    Supports multi-modal fusion for EHR + genomic data
    """
    
    def __init__(self):
        self.model_name = settings.embedding_model
        self.embedding_dim = settings.embedding_dim
        self.batch_size = settings.batch_size
        self.model: Optional[SentenceTransformer] = None
        
    def load_model(self):
        """Load the embedding model"""
        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
    
    def encode_text(self, texts: List[str]) -> np.ndarray:
        """
        Encode text into embeddings
        
        Args:
            texts: List of text strings
            
        Returns:
            Numpy array of embeddings [N, embedding_dim]
        """
        if not self.model:
            self.load_model()
        
        try:
            embeddings = self.model.encode(
                texts,
                batch_size=self.batch_size,
                show_progress_bar=False,
                convert_to_numpy=True
            )
            return embeddings
        except Exception as e:
            logger.error(f"Failed to encode texts: {e}")
            raise
    
    def encode_patient_data(self, patient_data: Dict[str, Any]) -> np.ndarray:
        """
        Encode multi-modal patient data into unified embedding
        Implements cross-modal fusion as per SRS requirements
        
        Args:
            patient_data: Dictionary containing patient information
                {
                    "demographics": {...},
                    "vitals": {...},
                    "labs": {...},
                    "diagnoses": [...],
                    "medications": [...],
                    "polygenic_risk_scores": {...},
                    "medical_history": "...",
                }
        
        Returns:
            Unified embedding vector
        """
        # Create textual representation of structured data
        text_components = []
        
        # Demographics
        if "age" in patient_data and patient_data["age"]:
            text_components.append(f"Age: {patient_data['age']} years")
        if "gender" in patient_data and patient_data["gender"]:
            text_components.append(f"Gender: {patient_data['gender']}")
        
        # Vitals
        if "vitals" in patient_data and patient_data["vitals"]:
            vitals_text = ", ".join([f"{k}: {v}" for k, v in patient_data["vitals"].items()])
            text_components.append(f"Vitals: {vitals_text}")
        
        # Labs
        if "labs" in patient_data and patient_data["labs"]:
            labs_text = ", ".join([f"{k}: {v}" for k, v in patient_data["labs"].items()])
            text_components.append(f"Laboratory results: {labs_text}")
        
        # Diagnoses
        if "diagnoses" in patient_data and patient_data["diagnoses"]:
            diagnoses_text = ", ".join(patient_data["diagnoses"])
            text_components.append(f"Diagnoses: {diagnoses_text}")
        
        # Medications
        if "medications" in patient_data and patient_data["medications"]:
            meds_text = ", ".join(patient_data["medications"])
            text_components.append(f"Current medications: {meds_text}")
        
        # Genomic data (Polygenic Risk Scores)
        if "polygenic_risk_scores" in patient_data and patient_data["polygenic_risk_scores"]:
            prs_text = ", ".join([
                f"{condition} risk: {score:.2f}" 
                for condition, score in patient_data["polygenic_risk_scores"].items()
            ])
            text_components.append(f"Genetic risk factors: {prs_text}")
        
        # Genetic markers
        if "genetic_markers" in patient_data and patient_data["genetic_markers"]:
            markers_text = ", ".join([
                f"{marker}: {value}" 
                for marker, value in patient_data["genetic_markers"].items()
            ])
            text_components.append(f"Genetic markers: {markers_text}")
        
        # Medical history
        if "medical_history" in patient_data and patient_data["medical_history"]:
            text_components.append(f"Medical history: {patient_data['medical_history']}")
        
        # Family history
        if "family_history" in patient_data and patient_data["family_history"]:
            text_components.append(f"Family history: {patient_data['family_history']}")
        
        # Combine all components
        combined_text = ". ".join(text_components)
        
        if not combined_text:
            logger.warning("Empty patient data provided for embedding")
            return np.zeros(self.embedding_dim)
        
        # Generate embedding
        embedding = self.encode_text([combined_text])[0]
        
        logger.debug(f"Generated patient embedding with shape: {embedding.shape}")
        return embedding
    
    def encode_query(self, query: str, patient_context: Optional[Dict[str, Any]] = None) -> np.ndarray:
        """
        Encode query with optional patient context
        
        Args:
            query: Query text
            patient_context: Optional patient data for context-aware embedding
            
        Returns:
            Query embedding
        """
        if patient_context:
            # Create context-aware query
            patient_summary = self._create_patient_summary(patient_context)
            contextualized_query = f"{patient_summary}\n\nQuery: {query}"
            embedding = self.encode_text([contextualized_query])[0]
        else:
            embedding = self.encode_text([query])[0]
        
        return embedding
    
    def _create_patient_summary(self, patient_data: Dict[str, Any]) -> str:
        """Create a brief patient summary for context"""
        summary_parts = []
        
        if "age" in patient_data and patient_data["age"]:
            summary_parts.append(f"{patient_data['age']}-year-old")
        if "gender" in patient_data and patient_data["gender"]:
            summary_parts.append(patient_data["gender"])
        if "diagnoses" in patient_data and patient_data["diagnoses"]:
            summary_parts.append(f"with {', '.join(patient_data['diagnoses'][:3])}")
        
        return " ".join(summary_parts) if summary_parts else "Patient"
    
    def compute_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score [0, 1]
        """
        # Normalize vectors
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        # Cosine similarity
        similarity = np.dot(embedding1, embedding2) / (norm1 * norm2)
        
        # Clip to [0, 1]
        return float(np.clip(similarity, 0, 1))


# Global embedding service instance
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    """Get or create global embedding service instance"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
        _embedding_service.load_model()
    return _embedding_service
