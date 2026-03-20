# API Usage Guide

## Complete API Reference with Examples

### Base URL
```
http://localhost:8000
```

---

## 1. Health Check

### Endpoint
```
GET /health
```

### Description
Check system health and service availability.

### Example Request
```bash
curl -X GET "http://localhost:8000/health"
```

### Example Response
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-03-20T15:00:00Z",
  "services": {
    "api": true,
    "ollama": true,
    "gemini": true,
    "database": true,
    "vector_store": true,
    "embedding": true
  }
}
```

---

## 2. Full Medical Query

### Endpoint
```
POST /query
```

### Description
Process comprehensive medical AI query with verification and citations.

### Request Body
```json
{
  "patient_id": "PT001",
  "query_text": "What treatment adjustments would you recommend for this patient with Type 2 diabetes and cardiovascular risk?",
  "query_type": "treatment",
  "include_citations": true,
  "enable_verification": true
}
```

### Example Request
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT001",
    "query_text": "What treatment adjustments would you recommend for this patient with Type 2 diabetes and cardiovascular risk?",
    "query_type": "treatment",
    "include_citations": true,
    "enable_verification": true
  }'
```

### Example Response
```json
{
  "query_id": 1,
  "patient_id": "PT001",
  "query_text": "What treatment adjustments would you recommend...",
  "response_text": "Based on the patient's clinical profile with Type 2 diabetes (HbA1c 6.5%), current metformin therapy, and polygenic risk score of 0.78 for diabetes and 0.65 for cardiovascular disease, I recommend the following evidence-based treatment plan:\n\n1. Continue Metformin 1000mg BID (first-line therapy per ADA 2023 guidelines)\n\n2. Consider adding SGLT2 inhibitor (e.g., empagliflozin 10mg daily):\n   - Reduces cardiovascular events in high-risk T2D patients\n   - Additional glycemic control benefit\n   - Supported by EMPA-REG OUTCOME trial\n\n3. Intensify statin therapy:\n   - Current atorvastatin may need dose adjustment\n   - Target LDL <70 mg/dL given high CV risk\n   - Consider high-intensity statin (atorvastatin 40-80mg)\n\n4. Blood pressure optimization:\n   - Target <130/80 mmHg for diabetes with CV risk\n   - Current 130/85 suggests need for adjustment\n\n5. Lifestyle interventions:\n   - Mediterranean diet (proven CV benefit)\n   - 150 minutes moderate exercise weekly\n   - Weight loss goal 5-10% if overweight\n\nMonitoring:\n- HbA1c every 3 months until stable\n- Lipid panel in 6-8 weeks after statin adjustment\n- Annual comprehensive metabolic panel\n- Annual dilated eye exam\n- Annual foot examination\n\nRed flags requiring immediate attention:\n- Chest pain, shortness of breath\n- Hypoglycemia symptoms\n- New-onset edema",
  "confidence_score": 0.92,
  "llm_used": "gemini",
  "fallback_occurred": false,
  "retrieved_chunks": [
    "Metformin in Type 2 Diabetes: A Comprehensive Review",
    "SGLT2 Inhibitors and Cardiovascular Outcomes",
    "ADA Standards of Care in Diabetes - 2023"
  ],
  "verification_passed": true,
  "verification_summary": {
    "total_claims": 8,
    "verified_claims": 7,
    "contradicted_claims": 0,
    "insufficient_evidence": 1,
    "verification_rate": 0.875,
    "critical_contradictions": 0,
    "safety_score": 0.875
  },
  "citations": [
    {
      "title": "Metformin in Type 2 Diabetes: A Comprehensive Review",
      "authors": "Smith J, Jones M",
      "journal": "Diabetes Care",
      "year": 2022,
      "doi": null,
      "pubmed_id": "12345678",
      "url": "https://pubmed.ncbi.nlm.nih.gov/12345678/",
      "relevance_score": 0.95,
      "citation_context": "Continue Metformin 1000mg BID as first-line therapy"
    },
    {
      "title": "SGLT2 Inhibitors and Cardiovascular Outcomes",
      "authors": "Johnson A, Williams R",
      "journal": "Circulation",
      "year": 2023,
      "pubmed_id": "23456789",
      "url": "https://pubmed.ncbi.nlm.nih.gov/23456789/",
      "relevance_score": 0.93,
      "citation_context": "Consider adding SGLT2 inhibitor for CV protection"
    }
  ],
  "evidence": [
    {
      "claim_text": "Metformin is first-line therapy for Type 2 diabetes",
      "verification_status": "verified",
      "confidence": 0.95,
      "supporting_sources": ["ADA Guidelines 2023"],
      "contradicting_sources": []
    }
  ],
  "latency_ms": 2850,
  "tokens_used": 450,
  "created_at": "2026-03-20T15:05:00Z"
}
```

---

## 3. Simplified Query

### Endpoint
```
POST /query/simple
```

### Description
Quick query endpoint with concise response.

### Request Body
```json
{
  "patient_id": "PT001",
  "query_text": "What is the cardiovascular disease risk?",
  "query_type": "risk_assessment"
}
```

### Example Request
```bash
curl -X POST "http://localhost:8000/query/simple" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT001",
    "query_text": "What is the cardiovascular disease risk?",
    "query_type": "risk_assessment"
  }'
```

### Example Response
```json
{
  "response": "This patient has a MODERATE-HIGH cardiovascular disease risk (estimated 10-year risk: 18-22%) based on:\n\n1. Clinical Risk Factors:\n   - Age 55 years\n   - Hypertension (BP 130/85)\n   - Hyperlipidemia (LDL 140)\n   - Type 2 diabetes\n   - Family history (father MI at 60)\n\n2. Polygenic Risk Score:\n   - CVD PRS: 0.65 (above population median)\n   - This adds ~5% relative risk increase\n\n3. Modifiable Factors:\n   - Current medications: metformin, atorvastatin (good)\n   - Smoking status: not documented\n   - Physical activity: needs assessment\n\nRecommendations:\n- Intensify statin therapy (target LDL <70)\n- Optimize BP (<130/80)\n- Consider SGLT2 inhibitor for additional CV protection\n- Lifestyle: Mediterranean diet, regular exercise\n- Aspirin 81mg daily (if not contraindicated)",
  "confidence": 0.89,
  "citations": [
    "Polygenic Risk Scores in Cardiovascular Disease Prediction (Circulation, 2023)",
    "ACC/AHA Cardiovascular Risk Assessment Guidelines (2019)"
  ],
  "verification_passed": true,
  "latency_ms": 2100
}
```

---

## 4. Data Ingestion

### Endpoint
```
POST /ingest
```

### Description
Ingest patient data and medical documents.

### Request Body - Patient Ingestion
```json
{
  "patients": [
    {
      "patient_id": "PT003",
      "age": 48,
      "gender": "Male",
      "vitals": {
        "heart_rate": 75,
        "bp_systolic": 138,
        "bp_diastolic": 88,
        "temperature": 37.0,
        "respiratory_rate": 16
      },
      "labs": {
        "glucose": 105,
        "hba1c": 5.9,
        "cholesterol": 220,
        "ldl": 145,
        "hdl": 48,
        "triglycerides": 180,
        "creatinine": 1.0
      },
      "medications": [
        "amlodipine 5mg daily",
        "metoprolol 25mg BID"
      ],
      "diagnoses": [
        "hypertension",
        "prediabetes"
      ],
      "polygenic_risk_scores": {
        "cardiovascular_disease": 0.68,
        "type_2_diabetes": 0.55,
        "stroke": 0.42
      },
      "genetic_markers": {
        "APOE": "e3/e3",
        "CYP2C19": "*1/*1"
      },
      "medical_history": "Diagnosed with hypertension 3 years ago. Family history of heart disease. Father had MI at age 62. No history of smoking. Occasional alcohol use.",
      "family_history": "Father: MI at 62, hypertension. Mother: Type 2 diabetes, alive at 70."
    }
  ]
}
```

### Example Request - Patient
```bash
curl -X POST "http://localhost:8000/ingest" \
  -H "Content-Type: application/json" \
  -d @patient_data.json
```

### Request Body - Document Ingestion
```json
{
  "medical_documents": [
    {
      "document_id": "custom_guideline_001",
      "title": "2024 Hypertension Management Guidelines",
      "content": "Updated guidelines for hypertension management recommend initial BP targets of <130/80 mmHg for most adults. First-line therapy includes ACE inhibitors, ARBs, calcium channel blockers, or thiazide diuretics. Combination therapy may be initiated in patients with stage 2 hypertension (BP ≥140/90). Lifestyle modifications remain cornerstone of management including DASH diet, sodium restriction to <2g/day, regular aerobic exercise, and weight loss if overweight.",
      "abstract": "Comprehensive guidelines for evidence-based hypertension management with focus on cardiovascular risk reduction.",
      "source": "clinical_guideline",
      "authors": "American College of Cardiology/American Heart Association",
      "journal": "Hypertension",
      "year": 2024,
      "topics": ["hypertension", "cardiovascular", "guidelines"],
      "mesh_terms": ["Hypertension", "Blood Pressure", "Antihypertensive Agents"]
    }
  ]
}
```

### Example Response
```json
{
  "patients_ingested": 1,
  "documents_ingested": 1,
  "embeddings_created": 1,
  "success": true,
  "message": "Successfully ingested 1 patients and 1 documents"
}
```

---

## 5. Load Sample Data

### Endpoint
```
POST /ingest/sample
```

### Description
Load pre-configured sample data for testing.

### Example Request
```bash
curl -X POST "http://localhost:8000/ingest/sample"
```

### Example Response
```json
{
  "patients_ingested": 2,
  "documents_ingested": 3,
  "embeddings_created": 3,
  "success": true,
  "message": "Successfully ingested 2 patients and 3 documents"
}
```

---

## Query Types

### `treatment`
For treatment recommendations and medication adjustments.

**Example queries:**
- "What treatment would you recommend?"
- "Should we adjust the medication?"
- "What are alternative treatment options?"

### `diagnosis`
For diagnostic assessment and differential diagnosis.

**Example queries:**
- "What is the most likely diagnosis?"
- "What should be included in the differential?"
- "What diagnostic tests are recommended?"

### `risk_assessment`
For risk stratification and prediction.

**Example queries:**
- "What is the cardiovascular disease risk?"
- "What is the probability of diabetes progression?"
- "How do genetic factors affect risk?"

### `medication_review`
For medication reviews and drug interactions.

**Example queries:**
- "Review current medications for interactions"
- "Are there any contraindications?"
- "What are the side effects?"

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Validation error",
  "detail": "Patient not found: PT999",
  "timestamp": "2026-03-20T15:00:00Z"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "detail": "LLM service unavailable",
  "timestamp": "2026-03-20T15:00:00Z"
}
```

### 503 Service Unavailable
```json
{
  "error": "Service unavailable",
  "detail": "Vector store not initialized",
  "timestamp": "2026-03-20T15:00:00Z"
}
```

---

## Rate Limits

Default configuration:
- 50 concurrent requests
- 180 second timeout per request
- No rate limiting (configure in production)

---

## Authentication

Current version: **No authentication** (development)

For production, implement:
- JWT tokens
- API keys
- OAuth 2.0

---

## Best Practices

1. **Always check health first**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Load sample data for testing**
   ```bash
   curl -X POST http://localhost:8000/ingest/sample
   ```

3. **Use simple endpoint for quick queries**
   ```bash
   # Faster, less verbose
   POST /query/simple
   ```

4. **Enable verification for critical queries**
   ```json
   {"enable_verification": true}
   ```

5. **Include citations for evidence tracking**
   ```json
   {"include_citations": true}
   ```

---

## Interactive Documentation

Visit: http://localhost:8000/docs

Features:
- Try out all endpoints
- See request/response schemas
- Authentication testing (when enabled)
- Download OpenAPI spec

---

## Example Scripts

All examples available in:
- `./docker/api_examples.sh` - Comprehensive test suite
- Interactive docs: `/docs`
- This guide

---

**API Version**: 1.0.0  
**Base URL**: http://localhost:8000  
**Documentation**: /docs  
**Health Check**: /health
