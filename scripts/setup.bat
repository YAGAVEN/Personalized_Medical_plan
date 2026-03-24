@echo off
REM Project Setup Script for Personalized Medical Plan (Windows)
echo Setting up Personalized Medical Plan project...

REM Backend setup
echo Setting up Backend (Python/FastAPI)...
cd backend
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
echo Backend dependencies installed!

REM Frontend setup
echo Setting up Frontend (Node.js/React)...
cd ..\frontend
npm install
echo Frontend dependencies installed!

echo Setup complete!
echo To run the project:
echo 1. Backend: cd backend && venv\Scripts\activate && python -m uvicorn app.main:app --reload
echo 2. Frontend: cd frontend && npm run dev
pause