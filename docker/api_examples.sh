#!/bin/bash

# API Examples - Test the Medical AI System

BASE_URL="http://localhost:8000"

echo "========================================="
echo "Medical AI System - API Examples"
echo "========================================="
echo ""

# 1. Health Check
echo "1. Health Check"
echo "---"
curl -s -X GET "$BASE_URL/health" | python3 -m json.tool
echo ""
echo ""

# 2. Load Sample Data
echo "2. Loading Sample Data"
echo "---"
curl -s -X POST "$BASE_URL/ingest/sample" | python3 -m json.tool
echo ""
echo ""

# 3. Simple Treatment Query
echo "3. Treatment Recommendation (Simple)"
echo "---"
curl -s -X POST "$BASE_URL/query/simple" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT001",
    "query_text": "What treatment adjustments would you recommend for this patient with Type 2 diabetes?",
    "query_type": "treatment",
    "include_citations": true,
    "enable_verification": true
  }' | python3 -m json.tool
echo ""
echo ""

# 4. Risk Assessment Query
echo "4. Risk Assessment"
echo "---"
curl -s -X POST "$BASE_URL/query/simple" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT001",
    "query_text": "What is this patient cardiovascular disease risk based on their polygenic risk score and clinical data?",
    "query_type": "risk_assessment"
  }' | python3 -m json.tool
echo ""
echo ""

# 5. Full Query with Verification
echo "5. Full Query (with verification and citations)"
echo "---"
curl -s -X POST "$BASE_URL/query" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PT002",
    "query_text": "Given the family history of breast cancer, what screening and prevention strategies would you recommend?",
    "query_type": "treatment",
    "include_citations": true,
    "enable_verification": true
  }' | python3 -m json.tool | head -50
echo ""
echo "... (truncated for brevity)"
echo ""

# 6. Ingest Custom Patient
echo "6. Ingest Custom Patient"
echo "---"
curl -s -X POST "$BASE_URL/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "patients": [
      {
        "patient_id": "PT999",
        "age": 48,
        "gender": "Male",
        "diagnoses": ["hypertension"],
        "medications": ["amlodipine"],
        "vitals": {"bp_systolic": 138, "bp_diastolic": 88},
        "labs": {"cholesterol": 220, "ldl": 145},
        "polygenic_risk_scores": {"cardiovascular_disease": 0.68}
      }
    ]
  }' | python3 -m json.tool
echo ""
echo ""

echo "========================================="
echo "Tests Complete!"
echo "========================================="
