# LASU Malaria and Febrile Disease Screening Chatbot

React (Vite) + FastAPI + SQLite. Rule-based preliminary guidance only. NOT a diagnostic tool.

## Run (two terminals)

Backend:
    cd backend
    python -m venv .venv
    .venv\Scripts\activate        (Windows)   |   source .venv/bin/activate (Mac/Linux)
    pip install -r requirements.txt
    uvicorn app.main:app --reload --port 8000
    (API docs: http://127.0.0.1:8000/docs)

Frontend:
    cd frontend
    npm install
    npm run dev
    (open http://localhost:5173)

Tests (from backend folder): python -m pytest -q
