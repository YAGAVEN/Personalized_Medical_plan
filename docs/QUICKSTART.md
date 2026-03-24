# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Docker and Docker Compose installed
- 8GB RAM minimum
- 10GB disk space

### Step 1: Clone & Setup (1 min)

```bash
cd /media/yagaven_25/coding/Projects/Personalized_Medical_plan
cp .env.example .env
```

**Optional**: Edit `.env` to add your Gemini API key
```bash
# Open .env and set:
GEMINI_API_KEY=your_actual_api_key_here
```

### Step 2: Start Services (2 min)

```bash
docker-compose up -d
```

This starts:
- PostgreSQL database
- Ollama with Llama3
- FastAPI application

Wait for Ollama to download the model (first time only):
```bash
docker-compose logs -f ollama
# Wait until you see: "successfully loaded model"
```

### Step 3: Verify Health (30 sec)

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "services": {
    "api": true,
    "ollama": true,
    "database": true
  }
}
```

### Step 4: Load Sample Data (30 sec)

```bash
curl -X POST http://localhost:8000/ingest/sample
```

Expected response:
```json
{
  "patients_ingested": 2,
  "documents_ingested": 3,
  "success": true
}
```

### Step 5: Run Your First Query (1 min)

```bash
curl -X POST http://localhost:8000/query/simple \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT001",
    "query_text": "What treatment would you recommend for this patient with Type 2 diabetes considering their genetic risk factors?",
    "query_type": "treatment"
  }' | python3 -m json.tool
```

Expected response:
```json
{
  "response": "Based on the patient's clinical profile with Type 2 diabetes and polygenic risk score of 0.78, I recommend:\n\n1. Continue metformin as first-line therapy...",
  "confidence": 0.89,
  "citations": [
    "Metformin in Type 2 Diabetes: A Comprehensive Review (Diabetes Care, 2022)"
  ],
  "verification_passed": true,
  "latency_ms": 2450
}
```

## 🎯 What's Next?

### Explore the API
Open interactive docs: http://localhost:8000/docs

### Try Different Query Types

**Risk Assessment:**
```bash
curl -X POST http://localhost:8000/query/simple \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT001",
    "query_text": "What is the cardiovascular disease risk?",
    "query_type": "risk_assessment"
  }'
```

**Diagnosis:**
```bash
curl -X POST http://localhost:8000/query/simple \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT002",
    "query_text": "What screening would you recommend given the family history?",
    "query_type": "diagnosis"
  }'
```

### Add Your Own Patient

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "patients": [{
      "patient_id": "PT_YOUR_ID",
      "age": 45,
      "gender": "Female",
      "diagnoses": ["hypertension"],
      "medications": ["lisinopril"],
      "polygenic_risk_scores": {"cardiovascular_disease": 0.65}
    }]
  }'
```

### Check Logs

```bash
# Application logs
docker-compose logs -f app

# All services
docker-compose logs -f
```

## 🛠️ Troubleshooting

### Port Already in Use
```bash
# Change ports in docker-compose.yml
# Then restart:
docker-compose down
docker-compose up -d
```

### Ollama Not Loading
```bash
# Check Ollama logs
docker-compose logs ollama

# Manually pull model
docker-compose exec ollama ollama pull tinyllama
```

### Database Issues
```bash
# Reset database
docker-compose down -v
docker-compose up -d
curl -X POST http://localhost:8000/ingest/sample
```

### Out of Memory
```bash
# Check resource usage
docker stats

# Reduce workers in .env:
WORKERS=2
```

## 📊 Performance Tips

1. **Use Gemini for complex queries**: Set `GEMINI_API_KEY` for better reasoning
2. **Adjust complexity threshold**: Lower = more Ollama (faster), Higher = more Gemini (better)
3. **Cache results**: Add Redis for repeated queries
4. **Scale horizontally**: Run multiple app containers

## 🎓 Learn More

- [Full README](README.md) - Complete documentation
- [Architecture](ARCHITECTURE.md) - System design
- [API Docs](http://localhost:8000/docs) - Interactive API explorer
- [PRD](PRD-AI-MODEL.txt) - Product requirements
- [SRS](SRS-AI-MODEL.txt) - Technical specifications

## 🤝 Need Help?

1. Check the logs: `docker-compose logs -f`
2. Verify health: `curl http://localhost:8000/health`
3. Review configuration: `cat .env`
4. Check services: `docker-compose ps`

---

**Success!** You now have a production-grade medical AI system running locally! 🎉
