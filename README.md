# Personalized Medical AI System

A production-grade AI system for evidence-based personalized medical treatment planning.

## 🎯 Overview

This system combines:
- **Multi-modal data fusion** (EHR + Genomic data)
- **Hybrid LLM orchestration** (Ollama for speed + Gemini for reasoning)
- **Retrieval-Augmented Generation** (RAG) with medical corpus
- **6-step verification pipeline** (Chain-of-Retrieval)
- **Evidence-based citations** (PubMed references)

### Architecture

```
┌─────────────┐
│   FastAPI   │  ← REST API Layer
└──────┬──────┘
       │
┌──────▼──────────────────────────────────────┐
│        Query Service (Orchestrator)         │
└──────┬───────────────────┬──────────────────┘
       │                   │
┌──────▼────────┐   ┌──────▼──────────────┐
│  RAG Pipeline │   │ Verification (6-step)│
│  • Retrieve   │   │ • Extract claims     │
│  • Rerank     │   │ • Verify evidence    │
│  • Generate   │   │ • Check citations    │
└──────┬────────┘   └─────────────────────┘
       │
┌──────▼──────────────────────────────────────┐
│     Hybrid LLM Orchestrator                 │
│  ┌──────────┐         ┌──────────────┐     │
│  │  Ollama  │  <--->  │    Gemini    │     │
│  │ (Local)  │         │   (Cloud)    │     │
│  └──────────┘         └──────────────┘     │
└─────────────────────────────────────────────┘
       │
┌──────▼──────────────────────────────────────┐
│         Vector Store (FAISS)                │
│      + Medical Corpus (PubMed)              │
└─────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (recommended)
- PostgreSQL 15+
- Ollama (for local LLM)
- Gemini API key (optional, for cloud reasoning)

### Option 1: Docker Compose (Recommended)

1. **Clone and setup**
```bash
cd /media/yagaven_25/coding/Projects/Personalized_Medical_plan
cp .env.example .env
```

2. **Configure environment**
Edit `.env` and set:
```bash
GEMINI_API_KEY=your_actual_gemini_api_key
```

3. **Start services**
```bash
docker-compose up -d
```

This starts:
- PostgreSQL (port 5432)
- Ollama with Llama3 (port 11434)
- FastAPI app (port 8000)

4. **Verify health**
```bash
curl http://localhost:8000/health
```

5. **Load sample data**
```bash
curl -X POST http://localhost:8000/ingest/sample
```

### Option 2: Local Development

1. **Create virtual environment**
```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Setup PostgreSQL**
```bash
# Using Docker
docker run --name medai-postgres \
  -e POSTGRES_USER=medai \
  -e POSTGRES_PASSWORD=medai_password \
  -e POSTGRES_DB=medical_ai \
  -p 5432:5432 -d postgres:15-alpine
```

4. **Setup Ollama**
```bash
# Install Ollama: https://ollama.ai
ollama serve
ollama pull tinyllama
```

5. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

6. **Run application**
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

7. **Load sample data**
```bash
curl -X POST http://localhost:8000/ingest/sample
```

## 📡 API Usage

### 1. Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-03-20T15:00:00Z",
  "services": {
    "api": true,
    "ollama": true,
    "gemini": true,
    "database": true,
    "vector_store": true
  }
}
```

### 2. Process Medical Query (Full)

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT001",
    "query_text": "Recommend an optimal treatment plan for this patient with Type 2 diabetes considering their genetic risk factors",
    "query_type": "treatment",
    "include_citations": true,
    "enable_verification": true
  }'
```

Response:
```json
{
  "query_id": 1,
  "patient_id": "PT001",
  "response_text": "Based on the patient's clinical profile...",
  "confidence_score": 0.92,
  "llm_used": "gemini",
  "fallback_occurred": false,
  "verification_passed": true,
  "citations": [
    {
      "title": "Metformin in Type 2 Diabetes: A Comprehensive Review",
      "journal": "Diabetes Care",
      "year": 2022,
      "pubmed_id": "12345678",
      "url": "https://pubmed.ncbi.nlm.nih.gov/12345678/",
      "relevance_score": 0.95
    }
  ],
  "evidence": [...],
  "latency_ms": 2850
}
```

### 3. Simplified Query

```bash
curl -X POST http://localhost:8000/query/simple \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT001",
    "query_text": "What are the cardiovascular risk factors for this patient?",
    "query_type": "risk_assessment"
  }'
```

### 4. Ingest Patient Data

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "patients": [
      {
        "patient_id": "PT003",
        "age": 62,
        "gender": "Female",
        "diagnoses": ["hypertension", "hyperlipidemia"],
        "medications": ["lisinopril", "atorvastatin"],
        "vitals": {"bp_systolic": 145, "bp_diastolic": 90},
        "labs": {"ldl": 160, "hdl": 45},
        "polygenic_risk_scores": {"cardiovascular_disease": 0.72}
      }
    ]
  }'
```

### 5. Ingest Medical Documents

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "medical_documents": [
      {
        "document_id": "custom_001",
        "title": "Novel Treatment Approaches",
        "content": "Recent advances in personalized medicine...",
        "source": "journal",
        "year": 2024
      }
    ]
  }'
```

## 🧪 Testing

### Run Unit Tests

```bash
pytest tests/ -v
```

### Test Individual Components

```bash
# Test embedding service
pytest tests/test_services.py::test_embedding_service -v

# Test complexity assessment
pytest tests/test_services.py::test_complexity_assessment -v
```

### API Testing with Examples

```bash
# Test health
curl http://localhost:8000/health

# Load sample data
curl -X POST http://localhost:8000/ingest/sample

# Query for patient PT001
curl -X POST http://localhost:8000/query/simple \
  -H "Content-Type: application/json" \
  -d '{"patient_id": "PT001", "query_text": "Recommend treatment"}'
```

## 📊 System Components

### 1. Multi-Modal Embedding Service
- Combines EHR data (vitals, labs, diagnoses)
- Integrates genomic data (PRS, genetic markers)
- Creates unified embedding space
- **Model**: `all-MiniLM-L6-v2` (fast) or `PubMedBERT` (domain-specific)

### 2. Vector Store (FAISS)
- Stores medical corpus embeddings
- Performs semantic similarity search
- Implements re-ranking for precision
- **Corpus**: PubMed abstracts, clinical guidelines

### 3. Hybrid LLM Orchestration
- **Ollama** (local): Fast inference for simple queries
- **Gemini** (cloud): Deep reasoning for complex cases
- Automatic complexity assessment
- Fallback handling

### 4. RAG Pipeline
- Query expansion with medical terminology
- Semantic retrieval from medical corpus
- Context assembly with patient data
- Evidence-grounded generation

### 5. 6-Step Verification Pipeline
1. Extract verifiable claims
2. Categorize claims by type
3. Retrieve evidence for each claim
4. Verify against peer-reviewed sources
5. Check for contradictions
6. Generate safety summary

### 6. Citation Service
- Extracts citations from responses
- Links to PubMed/DOI
- Formats in APA style
- Tracks citation context

## 🔧 Configuration

Key settings in `.env`:

```bash
# LLM Configuration
OLLAMA_MODEL=tinyllama                    # or: meditron, mistral
GEMINI_MODEL=gemini-1.5-pro            # or: gemini-1.5-flash
LLM_COMPLEXITY_THRESHOLD=70            # 0-100 (higher = more Gemini)

# Embedding
EMBEDDING_MODEL=all-MiniLM-L6-v2       # Fast, general purpose
# EMBEDDING_MODEL=microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract  # Medical domain

# RAG
TOP_K_RETRIEVAL=10                     # Initial retrieval size
RERANK_TOP_K=5                         # Final context size
QUERY_EXPANSION=true                   # Expand queries with synonyms

# Verification
ENABLE_VERIFICATION=true               # 6-step pipeline
VERIFICATION_STEPS=6
MIN_CITATION_CONFIDENCE=0.8

# Performance
REQUEST_TIMEOUT=180                    # 3 minutes max
MAX_CONCURRENT_REQUESTS=50
```

## 📈 Performance Metrics

Target performance (per PRD/SRS):

| Metric | Target | Implementation |
|--------|--------|----------------|
| Latency | < 3s | Hybrid LLM + caching |
| Correctness | > 90% | Verification pipeline |
| Citation Accuracy | > 95% | RAG grounding |
| Harm Rate | < 0.5% | 6-step verification |

## 🏗️ Project Structure

```
Personalized_Medical_plan/
├── app/
│   ├── main.py                 # FastAPI application
│   ├── api/
│   │   └── endpoints.py        # API routes
│   ├── core/
│   │   ├── config.py           # Configuration
│   │   └── logging.py          # Logging setup
│   ├── models/
│   │   ├── database.py         # SQLAlchemy models
│   │   └── schemas.py          # Pydantic schemas
│   ├── services/
│   │   ├── embedding_service.py    # Multi-modal embeddings
│   │   ├── vector_store.py         # FAISS vector store
│   │   ├── ollama_client.py        # Ollama integration
│   │   ├── gemini_client.py        # Gemini integration
│   │   ├── llm_orchestrator.py     # Hybrid LLM routing
│   │   ├── rag_service.py          # RAG pipeline
│   │   ├── verification_service.py # 6-step verification
│   │   ├── citation_service.py     # Citation extraction
│   │   ├── query_service.py        # Main orchestrator
│   │   └── ingestion_service.py    # Data ingestion
│   └── utils/
│       └── database.py         # DB connection
├── tests/
│   ├── test_services.py        # Unit tests
│   └── conftest.py             # Test configuration
├── docker/
├── data/                       # Vector indices, corpus
├── logs/                       # Application logs
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🔒 Security & Safety

### Hallucination Prevention
- 6-step Chain-of-Retrieval verification
- Evidence grounding from PubMed
- Citation requirement for medical claims
- Confidence scoring

### Data Privacy
- No PHI logging
- Secure database encryption (configure in production)
- API authentication (implement for production)

### Error Handling
- Graceful LLM fallback
- Retry logic with exponential backoff
- Comprehensive error logging

## 📝 Next Steps

### For Production Deployment

1. **Security**
   - Add API authentication (JWT/OAuth)
   - Enable HTTPS/TLS
   - Implement rate limiting
   - Add audit logging

2. **Scalability**
   - Add Redis caching
   - Implement message queue (Celery)
   - Setup load balancer
   - Enable horizontal scaling

3. **Monitoring**
   - Add Prometheus metrics
   - Setup Grafana dashboards
   - Implement alerts
   - Add distributed tracing

4. **Medical Corpus**
   - Expand PubMed corpus
   - Add clinical guidelines (UpToDate, NICE)
   - Include drug databases (DrugBank)
   - Add medical ontologies (UMLS, SNOMED CT)

5. **Model Fine-tuning**
   - Fine-tune Meditron-70B
   - Train domain-specific embeddings
   - Implement model versioning
   - A/B testing framework

## 📚 References

- **PRD**: Product Requirements Document (PRD-AI-MODEL.txt)
- **SRS**: Software Requirements Specification (SRS-AI-MODEL.txt)
- **Ollama**: https://ollama.ai
- **Gemini API**: https://ai.google.dev/
- **FAISS**: https://github.com/facebookresearch/faiss
- **PubMed**: https://pubmed.ncbi.nlm.nih.gov/

## 📄 License

Proprietary - Medical AI System

## 🤝 Support

For issues or questions:
- Check logs: `./logs/app.log`
- Review health endpoint: `/health`
- Check service status: `docker-compose ps`

---

**Version**: 1.0.0  
**Built with**: FastAPI, Ollama, Gemini, FAISS, PostgreSQL  
**Powered by**: Evidence-based medicine + AI
