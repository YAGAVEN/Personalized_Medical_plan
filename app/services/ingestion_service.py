"""
Ingestion Service
Handle data ingestion for patients and medical corpus
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.logging import logger
from app.models.database import Patient, MedicalCorpus
from app.models.schemas import PatientCreate, IngestResponse
from app.services.vector_store import get_vector_store
from app.services.embedding_service import get_embedding_service


class IngestionService:
    """
    Service for ingesting patient data and medical documents
    """
    
    def __init__(self):
        self.vector_store = get_vector_store()
        self.embedding_service = get_embedding_service()
    
    async def ingest_patients(
        self,
        patients: List[PatientCreate],
        db: AsyncSession
    ) -> int:
        """
        Ingest patient data
        
        Args:
            patients: List of patient data
            db: Database session
            
        Returns:
            Number of patients ingested
        """
        ingested_count = 0
        
        for patient_data in patients:
            try:
                # Check if patient exists
                result = await db.execute(
                    select(Patient).where(Patient.patient_id == patient_data.patient_id)
                )
                existing = result.scalar_one_or_none()
                
                if existing:
                    # Update existing patient
                    for key, value in patient_data.dict(exclude_unset=True).items():
                        setattr(existing, key, value)
                    logger.info(f"Updated patient: {patient_data.patient_id}")
                else:
                    # Create new patient
                    patient = Patient(**patient_data.dict())
                    db.add(patient)
                    logger.info(f"Created patient: {patient_data.patient_id}")
                
                ingested_count += 1
            
            except Exception as e:
                logger.error(f"Failed to ingest patient {patient_data.patient_id}: {e}")
        
        await db.commit()
        logger.info(f"Ingested {ingested_count} patients")
        return ingested_count
    
    async def ingest_medical_documents(
        self,
        documents: List[Dict[str, Any]],
        db: AsyncSession
    ) -> int:
        """
        Ingest medical documents into corpus and vector store
        
        Args:
            documents: List of document dictionaries
            db: Database session
            
        Returns:
            Number of documents ingested
        """
        ingested_count = 0
        documents_for_indexing = []
        
        for doc_data in documents:
            try:
                document_id = doc_data.get('document_id', f"doc_{ingested_count}")
                
                # Check if document exists
                result = await db.execute(
                    select(MedicalCorpus).where(MedicalCorpus.document_id == document_id)
                )
                existing = result.scalar_one_or_none()
                
                if existing:
                    logger.info(f"Document already exists: {document_id}")
                    continue
                
                # Create medical corpus entry
                corpus_entry = MedicalCorpus(
                    document_id=document_id,
                    title=doc_data.get('title', ''),
                    content=doc_data.get('content', ''),
                    abstract=doc_data.get('abstract', ''),
                    source=doc_data.get('source', 'unknown'),
                    pubmed_id=doc_data.get('pubmed_id'),
                    doi=doc_data.get('doi'),
                    authors=doc_data.get('authors'),
                    journal=doc_data.get('journal'),
                    year=doc_data.get('year'),
                    topics=doc_data.get('topics', []),
                    mesh_terms=doc_data.get('mesh_terms', []),
                    embedding_indexed=False
                )
                
                db.add(corpus_entry)
                documents_for_indexing.append(doc_data)
                ingested_count += 1
            
            except Exception as e:
                logger.error(f"Failed to ingest document: {e}")
        
        await db.commit()
        
        # Add to vector store
        if documents_for_indexing:
            logger.info(f"Adding {len(documents_for_indexing)} documents to vector store")
            self.vector_store.add_documents(documents_for_indexing)
            
            # Mark as indexed in database
            for doc_data in documents_for_indexing:
                document_id = doc_data.get('document_id')
                result = await db.execute(
                    select(MedicalCorpus).where(MedicalCorpus.document_id == document_id)
                )
                corpus_entry = result.scalar_one_or_none()
                if corpus_entry:
                    corpus_entry.embedding_indexed = True
            
            await db.commit()
            
            # Save vector store
            self.vector_store.save_index()
        
        logger.info(f"Ingested {ingested_count} medical documents")
        return ingested_count
    
    async def ingest_sample_data(self, db: AsyncSession) -> IngestResponse:
        """
        Ingest sample data for testing
        
        Returns:
            Ingestion response
        """
        # Sample patient data
        sample_patients = [
            PatientCreate(
                patient_id="PT001",
                age=55,
                gender="Male",
                vitals={"heart_rate": 72, "bp_systolic": 130, "bp_diastolic": 85},
                labs={"glucose": 110, "hba1c": 6.5, "ldl": 140},
                medications=["metformin", "atorvastatin"],
                diagnoses=["type_2_diabetes", "hypertension"],
                polygenic_risk_scores={"diabetes": 0.78, "cardiovascular_disease": 0.65},
                genetic_markers={"HLA-B*5701": "negative"},
                medical_history="Diagnosed with Type 2 diabetes 5 years ago. Well-controlled with metformin.",
                family_history="Father had MI at age 60. Mother has Type 2 diabetes."
            ),
            PatientCreate(
                patient_id="PT002",
                age=42,
                gender="Female",
                vitals={"heart_rate": 68, "bp_systolic": 118, "bp_diastolic": 78},
                labs={"glucose": 95, "cholesterol": 180},
                medications=[],
                diagnoses=[],
                polygenic_risk_scores={"breast_cancer": 0.45, "alzheimers": 0.30},
                medical_history="No significant medical history",
                family_history="Mother had breast cancer at age 55"
            )
        ]
        
        # Sample medical documents
        sample_documents = [
            {
                "document_id": "pubmed_001",
                "title": "Metformin in Type 2 Diabetes: A Comprehensive Review",
                "content": "Metformin is the first-line therapy for type 2 diabetes mellitus. It works by reducing hepatic glucose production and improving insulin sensitivity. Studies have shown that metformin reduces cardiovascular events in diabetic patients.",
                "abstract": "Metformin remains the cornerstone of type 2 diabetes treatment with proven cardiovascular benefits.",
                "source": "pubmed",
                "pubmed_id": "12345678",
                "authors": "Smith J, Jones M",
                "journal": "Diabetes Care",
                "year": 2022,
                "topics": ["diabetes", "metformin", "cardiovascular"]
            },
            {
                "document_id": "pubmed_002",
                "title": "Polygenic Risk Scores in Cardiovascular Disease Prediction",
                "content": "Polygenic risk scores (PRS) combine genetic variants to predict cardiovascular disease risk. Recent studies show PRS can identify high-risk individuals before clinical symptoms appear, enabling early intervention.",
                "abstract": "PRS improves cardiovascular risk stratification beyond traditional risk factors.",
                "source": "pubmed",
                "pubmed_id": "23456789",
                "authors": "Johnson A, Williams R",
                "journal": "Circulation",
                "year": 2023,
                "topics": ["genomics", "cardiovascular", "risk_prediction"]
            },
            {
                "document_id": "guideline_001",
                "title": "ADA Standards of Care in Diabetes - 2023",
                "content": "The American Diabetes Association recommends metformin as first-line therapy for type 2 diabetes unless contraindicated. Target HbA1c should be individualized but generally <7% for most adults. Consider SGLT2 inhibitors or GLP-1 agonists for patients with cardiovascular disease.",
                "abstract": "Comprehensive diabetes management guidelines from the ADA.",
                "source": "clinical_guideline",
                "authors": "American Diabetes Association",
                "journal": "Diabetes Care",
                "year": 2023,
                "topics": ["diabetes", "guidelines", "treatment"]
            }
        ]
        
        # Ingest
        patients_count = await self.ingest_patients(sample_patients, db)
        documents_count = await self.ingest_medical_documents(sample_documents, db)
        
        return IngestResponse(
            patients_ingested=patients_count,
            documents_ingested=documents_count,
            embeddings_created=documents_count,
            success=True,
            message=f"Successfully ingested {patients_count} patients and {documents_count} documents"
        )


# Global ingestion service instance
_ingestion_service: Optional[IngestionService] = None


def get_ingestion_service() -> IngestionService:
    """Get or create global ingestion service instance"""
    global _ingestion_service
    if _ingestion_service is None:
        _ingestion_service = IngestionService()
    return _ingestion_service
