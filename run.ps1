Write-Host "Starting AI/ML Candidate Screening System..." -ForegroundColor Green

# Ingest Knowledge Base if needed
Write-Host "Checking Knowledge Base vector store..." -ForegroundColor Yellow
cd backend
.\venv\Scripts\python.exe ingest_knowledge_base.py
cd ..

# Start Backend
Write-Host "Starting Backend API on http://localhost:8000 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; .\venv\Scripts\activate; uvicorn main:app --reload"

# Start Frontend
Write-Host "Starting Frontend App on http://localhost:5173 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev"

Write-Host "Servers are starting in separate windows." -ForegroundColor Green
Write-Host "Backend API: http://localhost:8000"
Write-Host "Frontend App: http://localhost:5173"

