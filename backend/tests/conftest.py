"""Test configuration"""
import pytest


@pytest.fixture
def sample_patient_data():
    """Sample patient data fixture"""
    return {
        "patient_id": "TEST001",
        "age": 55,
        "gender": "Male",
        "diagnoses": ["type_2_diabetes"],
        "medications": ["metformin"],
        "vitals": {"heart_rate": 72, "bp_systolic": 130},
        "labs": {"glucose": 110, "hba1c": 6.5},
        "polygenic_risk_scores": {"diabetes": 0.75}
    }


@pytest.fixture
def sample_medical_document():
    """Sample medical document fixture"""
    return {
        "document_id": "test_doc_001",
        "title": "Metformin in Type 2 Diabetes",
        "content": "Metformin is first-line therapy for type 2 diabetes.",
        "source": "pubmed",
        "year": 2023
    }
