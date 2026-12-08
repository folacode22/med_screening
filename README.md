# LASU Malaria and Febrile Disease Screening Chatbot

React (Vite) + FastAPI + SQLite/Postgres. Rule-based preliminary guidance only. NOT a diagnostic tool.

## Deploy

Push this folder to GitHub (repo root = this folder, containing `backend/` and `frontend/`).

### 1. Backend on Render
1. Render > New > Web Service > connect the GitHub repo (or New > Blueprint to use `render.yaml`).
2. Settings: Root Directory `backend`, Build `pip install -r requirements.txt`,
   Start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, Health Check Path `/health`.
3. Environment: `PYTHON_VERSION=3.12.7`. Add `ALLOWED_ORIGINS` after step 2 below.
4. Deploy, then open `https://<your-service>.onrender.com/docs` to confirm it works.

Data note: the free Render disk is wiped on every redeploy/restart, so SQLite data is lost.
For persistent data create a Render Postgres database and set `DATABASE_URL` to its Internal URL.

### 2. Frontend on Vercel
1. Vercel > Add New Project > import the same repo. Root Directory `frontend` (Vite is auto-detected).
2. Environment Variable: `VITE_API_URL` = your Render URL (no trailing slash).
3. Deploy. Copy the Vercel URL.

### 3. Connect them
Back on Render, set `ALLOWED_ORIGINS` = your Vercel URL (no trailing slash), e.g. `https://your-app.vercel.app`.
Use commas for more than one. Render redeploys automatically. Redeploy Vercel after changing `VITE_API_URL`.

Free Render servers sleep after ~15 minutes idle; the first request can take up to a minute (the app retries and shows a message).

## Run locally (optional)
Backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000`
Frontend: `cd frontend && npm install && npm run dev` (open http://localhost:5173)
Tests: `cd backend && python -m pytest -q`
