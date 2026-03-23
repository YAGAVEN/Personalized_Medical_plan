#!/bin/bash

# Project Setup Script for Personalized Medical Plan
echo "Setting up Personalized Medical Plan project..."

# Backend setup
echo "Setting up Backend (Python/FastAPI)..."
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
echo "Backend dependencies installed!"

# Frontend setup
echo "Setting up Frontend (Node.js/React)..."
cd ../frontend
npm install
echo "Frontend dependencies installed!"

echo "Setup complete!"
echo "To run the project:"
echo "1. Backend: cd backend && python -m uvicorn app.main:app --reload"
echo "2. Frontend: cd frontend && npm run dev"