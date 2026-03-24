#!/bin/bash

# Startup script for development

echo "Starting Personalized Medical AI System..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3.11 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and set GEMINI_API_KEY"
fi

# Create data directories
mkdir -p data/faiss_index logs

# Check PostgreSQL
echo ""
echo "Checking PostgreSQL..."
if ! docker ps | grep -q medai-postgres; then
    echo "Starting PostgreSQL..."
    docker run --name medai-postgres \
        -e POSTGRES_USER=medai \
        -e POSTGRES_PASSWORD=medai_password \
        -e POSTGRES_DB=medical_ai \
        -p 5432:5432 -d postgres:15-alpine
    
    echo "Waiting for PostgreSQL to be ready..."
    sleep 5
fi

# Check Ollama
echo ""
echo "Checking Ollama..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Ollama not running!"
    echo "Please start Ollama: ollama serve"
    echo "Then pull model: ollama pull tinyllama"
    read -p "Press enter when Ollama is ready..."
fi

# Start application
echo ""
echo "Starting FastAPI application..."
echo "API will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
