# System Architecture Diagram

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      CLIENT APPLICATIONS                        │
│              (Web UI / CLI / External Systems)                  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTPS/REST
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FASTAPI API LAYER                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  /query  │  │ /ingest  │  │ /health  │  │  /docs   │       │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────────┘       │
└───────┼─────────────┼─────────────┼──────────────────────────────┘
        │             │             │
        ▼             ▼             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  QUERY SERVICE (Orchestrator)                   │
│  - Request validation                                           │
│  - Patient data retrieval                                       │
│  - Workflow coordination                                        │
│  - Response assembly                                            │
│  - Database persistence                                         │
└────┬──────────────────┬──────────────────┬──────────────────────┘
     │                  │                  │
     ▼                  ▼                  ▼
┌──────────┐   ┌────────────────┐   ┌─────────────┐
│   RAG    │   │  VERIFICATION  │   │  CITATION   │
│ PIPELINE │   │    SERVICE     │   │  SERVICE    │
└────┬─────┘   └───────┬────────┘   └──────┬──────┘
     │                 │                    │
     │                 │                    │
     ▼                 ▼                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    CORE SERVICES LAYER                          │
│                                                                 │
│  ┌──────────────────┐        ┌──────────────────────┐         │
│  │  LLM Orchestrator│        │  Embedding Service   │         │
│  │                  │        │  • Multi-modal       │         │
│  │  Complexity      │        │  • Text + Genomic    │         │
│  │  Assessment      │        │  • Sentence Trans.   │         │
│  │                  │        └──────────────────────┘         │
│  │  ┌─────────┐    │                                          │
│  │  │ Ollama  │    │        ┌──────────────────────┐         │
│  │  │ (Local) │◄───┼───────►│   Vector Store       │         │
│  │  └─────────┘    │        │   (FAISS)            │         │
│  │                 │        │                      │         │
│  │  ┌─────────┐    │        │  • Indexing          │         │
│  │  │ Gemini  │    │        │  • Similarity Search │         │
│  │  │ (Cloud) │◄───┼───────►│  • Re-ranking        │         │
│  │  └─────────┘    │        └──────────────────────┘         │
│  └──────────────────┘                                          │
└─────────────────────────────────────────────────────────────────┘
     │                                │
     ▼                                ▼
┌─────────────────┐          ┌───────────────────┐
│  POSTGRESQL DB  │          │  MEDICAL CORPUS   │
│  • Patients     │          │  • PubMed         │
│  • Queries      │          │  • Guidelines     │
│  • Citations    │          │  • Research       │
│  • Evidence     │          └───────────────────┘
└─────────────────┘
```

## Data Flow: Medical Query Processing

```
1. CLIENT REQUEST
   │
   ├─► POST /query
   │   {
   │     "patient_id": "PT001",
   │     "query_text": "Recommend treatment...",
   │     "query_type": "treatment"
   │   }
   │
   ▼
2. QUERY SERVICE
   │
   ├─► Fetch patient data (DB)
   │   • Demographics
   │   • Clinical data (EHR)
   │   • Genomic data (PRS)
   │
   ▼
3. RAG PIPELINE
   │
   ├─► a) Query Expansion
   │      • Medical synonyms
   │      • Patient-specific terms
   │
   ├─► b) Embedding Generation
   │      • Encode query + patient context
   │      • Multi-modal fusion
   │
   ├─► c) Vector Search
   │      • Semantic similarity (FAISS)
   │      • Retrieve top-K documents
   │      • Re-rank by relevance
   │
   ├─► d) Context Assembly
   │      • Combine patient + evidence
   │      • Format for LLM
   │
   ├─► e) LLM Generation
   │      • Complexity assessment
   │      • Route to Ollama/Gemini
   │      • Generate response
   │
   ▼
4. VERIFICATION (6-Step Chain-of-Retrieval)
   │
   ├─► Step 1: Extract claims
   ├─► Step 2: Categorize claims
   ├─► Step 3: Retrieve evidence
   ├─► Step 4: Verify each claim
   ├─► Step 5: Check contradictions
   └─► Step 6: Generate summary
   │
   ▼
5. CITATION SERVICE
   │
   ├─► Extract from retrieved docs
   ├─► Link to PubMed/DOI
   └─► Format citations
   │
   ▼
6. DATABASE PERSISTENCE
   │
   ├─► Save query
   ├─► Save citations
   └─► Save evidence
   │
   ▼
7. RESPONSE ASSEMBLY
   │
   └─► {
       "response_text": "...",
       "confidence_score": 0.92,
       "citations": [...],
       "verification_passed": true,
       "latency_ms": 2850
     }
```

## Component Interaction: Hybrid LLM

```
Query Input
    │
    ▼
┌─────────────────────────┐
│  Complexity Assessment  │
│  • Query length        │
│  • Medical terminology │
│  • Reasoning indicators│
│  • Multi-modal data    │
│                        │
│  Score: 0-100          │
└──────────┬──────────────┘
           │
           ├─────────────────┬──────────────────┐
           │                 │                  │
    Score < 70          Score >= 70         Fallback
           │                 │                  │
           ▼                 ▼                  │
    ┌──────────┐      ┌──────────┐            │
    │  OLLAMA  │      │  GEMINI  │            │
    │  (Fast)  │      │ (Smart)  │            │
    │          │      │          │            │
    │ Llama3   │      │ Gemini   │            │
    │ Local    │      │ 1.5-Pro  │            │
    └────┬─────┘      └────┬─────┘            │
         │                 │                  │
         ├─────────────────┤                  │
         │                 │                  │
    Error/Timeout?    Success?                │
         │                 │                  │
         └─────────────────┴──────────────────┘
                           │
                           ▼
                    Response Ready
```

## Security & Data Privacy

```
┌─────────────────────────────────────────────┐
│            SECURITY LAYERS                  │
├─────────────────────────────────────────────┤
│  1. API Layer                               │
│     • HTTPS/TLS (production)                │
│     • Rate limiting                         │
│     • Authentication (JWT)                  │
│     • Request validation                    │
├─────────────────────────────────────────────┤
│  2. Application Layer                       │
│     • Input sanitization                    │
│     • SQL injection prevention              │
│     • Error message sanitization            │
│     • No PHI in logs                        │
├─────────────────────────────────────────────┤
│  3. Data Layer                              │
│     • Database encryption at rest           │
│     • Encrypted backups                     │
│     • Access control (RBAC)                 │
│     • Audit logging                         │
├─────────────────────────────────────────────┤
│  4. AI Safety                               │
│     • Hallucination prevention              │
│     • 6-step verification                   │
│     • Citation requirements                 │
│     • Confidence scoring                    │
└─────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌───────────────────────────────────────────────────────────┐
│                     PRODUCTION                            │
├───────────────────────────────────────────────────────────┤
│                                                           │
│  ┌─────────────┐        ┌──────────────┐                │
│  │   NGINX     │────────│ Load Balancer│                │
│  │ (Reverse    │        │              │                │
│  │  Proxy)     │        └───────┬──────┘                │
│  └─────────────┘                │                        │
│                                  │                        │
│  ┌───────────────────────────────┼──────────────────┐   │
│  │         Application Servers    │                  │   │
│  │  ┌──────────────┐  ┌──────────▼───────┐          │   │
│  │  │  FastAPI 1   │  │  FastAPI 2       │  ...     │   │
│  │  │  (Container) │  │  (Container)     │          │   │
│  │  └──────────────┘  └──────────────────┘          │   │
│  └──────────────────────────────────────────────────┘   │
│                                                           │
│  ┌──────────────────────────────────────────────────┐   │
│  │         Background Services                      │   │
│  │  ┌──────────┐   ┌──────────┐   ┌──────────┐    │   │
│  │  │  Ollama  │   │   Redis  │   │  Celery  │    │   │
│  │  │  Cluster │   │  (Cache) │   │ (Tasks)  │    │   │
│  │  └──────────┘   └──────────┘   └──────────┘    │   │
│  └──────────────────────────────────────────────────┘   │
│                                                           │
│  ┌──────────────────────────────────────────────────┐   │
│  │         Data Layer                               │   │
│  │  ┌─────────────┐         ┌──────────────┐       │   │
│  │  │ PostgreSQL  │         │  FAISS Index │       │   │
│  │  │   Primary   │────────►│  (S3/Volume) │       │   │
│  │  └─────────────┘         └──────────────┘       │   │
│  │  ┌─────────────┐                                │   │
│  │  │ PostgreSQL  │                                │   │
│  │  │   Replica   │                                │   │
│  │  └─────────────┘                                │   │
│  └──────────────────────────────────────────────────┘   │
│                                                           │
│  ┌──────────────────────────────────────────────────┐   │
│  │         Monitoring                               │   │
│  │  ┌───────────┐  ┌──────────┐  ┌────────────┐   │   │
│  │  │Prometheus │  │ Grafana  │  │   Sentry   │   │   │
│  │  └───────────┘  └──────────┘  └────────────┘   │   │
│  └──────────────────────────────────────────────────┘   │
└───────────────────────────────────────────────────────────┘
```

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **API Framework** | FastAPI | High-performance async API |
| **Local LLM** | Ollama + Llama3 | Fast local inference |
| **Cloud LLM** | Google Gemini | Complex reasoning |
| **Embeddings** | SentenceTransformers | Text→Vector encoding |
| **Vector DB** | FAISS | Similarity search |
| **Database** | PostgreSQL | Structured data storage |
| **Async** | asyncio + httpx | Non-blocking I/O |
| **Container** | Docker | Isolated deployment |
| **Orchestration** | Docker Compose | Multi-service management |
| **Validation** | Pydantic | Type-safe schemas |
| **Logging** | Loguru | Structured logging |
| **Testing** | pytest | Unit/integration tests |

---

**Legend:**
- `───►` : Data flow
- `◄───►` : Bidirectional communication
- `│` : Component hierarchy
- `┌─┐` : Service/component boundary
