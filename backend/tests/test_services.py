"""
Basic unit tests for medical AI system
"""
import pytest
from app.services.embedding_service import EmbeddingService
from app.services.llm_orchestrator import LLMOrchestrator


def test_embedding_service():
    """Test embedding service"""
    service = EmbeddingService()
    service.load_model()
    
    # Test text encoding
    texts = ["diabetes treatment", "hypertension management"]
    embeddings = service.encode_text(texts)
    
    assert embeddings.shape[0] == 2
    assert embeddings.shape[1] == service.embedding_dim


def test_patient_data_embedding():
    """Test multi-modal patient embedding"""
    service = EmbeddingService()
    service.load_model()
    
    patient_data = {
        "age": 55,
        "gender": "Male",
        "diagnoses": ["type_2_diabetes"],
        "medications": ["metformin"],
        "polygenic_risk_scores": {"diabetes": 0.75}
    }
    
    embedding = service.encode_patient_data(patient_data)
    
    assert embedding.shape[0] == service.embedding_dim
    assert embedding.sum() != 0  # Not empty


def test_complexity_assessment():
    """Test query complexity assessment"""
    orchestrator = LLMOrchestrator()
    
    # Simple query
    simple_query = "What is diabetes?"
    score1 = orchestrator.assess_complexity(simple_query)
    
    # Complex query
    complex_query = "Analyze the pharmacogenomic implications of metformin therapy in a patient with polygenic risk score of 0.78 for type 2 diabetes, considering potential drug interactions and contraindications."
    score2 = orchestrator.assess_complexity(complex_query)
    
    assert score2 > score1  # Complex query should have higher score


@pytest.mark.asyncio
async def test_vector_similarity():
    """Test embedding similarity"""
    service = EmbeddingService()
    service.load_model()
    
    emb1 = service.encode_text(["diabetes treatment"])[0]
    emb2 = service.encode_text(["diabetes therapy"])[0]
    emb3 = service.encode_text(["cancer treatment"])[0]
    
    # Similar terms should have higher similarity
    sim_12 = service.compute_similarity(emb1, emb2)
    sim_13 = service.compute_similarity(emb1, emb3)
    
    assert sim_12 > sim_13


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
