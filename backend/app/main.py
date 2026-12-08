import os
from datetime import datetime
from typing import Literal
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from . import models
from .database import Base, engine, get_db
from .questions import QUESTIONS, QUESTION_MAP
from .engine import screen

Base.metadata.create_all(bind=engine)
app = FastAPI(title="LASU Malaria and Febrile Disease Screening API")
# Comma-separated list, e.g. "https://your-app.vercel.app". Set ALLOWED_ORIGINS on Render.
ORIGINS = [o.strip().rstrip("/") for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["*"], allow_headers=["*"])


@app.get("/")
def root():
    return {"service": "LASU screening API", "docs": "/docs", "health": "/health"}


class SessionCreate(BaseModel):
    disclaimer_accepted: bool


class ResponseIn(BaseModel):
    question_key: str
    answer: str


def get_session_or_404(db: Session, session_id: int):
    s = db.get(models.ScreeningSession, session_id)
    if not s:
        raise HTTPException(404, "Session not found")
    return s


def session_out(s):
    return {"id": s.id, "status": s.status, "outcome": s.outcome, "warning_detected": s.warning_detected,
            "disclaimer_accepted": s.disclaimer_accepted, "created_at": s.created_at,
            "completed_at": s.completed_at,
            "responses": [{"question_key": r.question_key, "answer": r.answer} for r in s.responses]}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/questions")
def questions():
    return QUESTIONS


@app.post("/api/v1/sessions", status_code=201)
def create_session(body: SessionCreate, db: Session = Depends(get_db)):
    if not body.disclaimer_accepted:
        raise HTTPException(400, "Disclaimer must be accepted before starting")
    s = models.ScreeningSession(disclaimer_accepted=True)
    db.add(s); db.commit(); db.refresh(s)
    return session_out(s)


@app.post("/api/v1/sessions/{session_id}/responses", status_code=201)
def add_response(session_id: int, body: ResponseIn, db: Session = Depends(get_db)):
    s = get_session_or_404(db, session_id)
    if s.status != "in_progress":
        raise HTTPException(400, "Session already completed")
    q = QUESTION_MAP.get(body.question_key)
    if not q:
        raise HTTPException(400, "Unknown question key")
    ans = body.answer.strip()
    if q["type"] == "yesno":
        ans = ans.lower()
        if ans not in ("yes", "no"):
            raise HTTPException(400, "Answer must be yes or no")
    elif not ans or len(ans) > 100:
        raise HTTPException(400, "Invalid text answer")
    existing = next((r for r in s.responses if r.question_key == body.question_key), None)
    if existing:
        existing.answer = ans
    else:
        db.add(models.ScreeningResponse(session_id=s.id, question_key=body.question_key, answer=ans))
    db.commit()
    return {"saved": True, "question_key": body.question_key}


@app.post("/api/v1/sessions/{session_id}/screen")
def screen_session(session_id: int, db: Session = Depends(get_db)):
    s = get_session_or_404(db, session_id)
    if s.status == "completed":
        raise HTTPException(400, "Session already completed")
    answers = {r.question_key: r.answer for r in s.responses}
    missing = [q["key"] for q in QUESTIONS if q["key"] not in answers]
    if missing:
        raise HTTPException(400, f"Unanswered questions: {', '.join(missing)}")
    result = screen(answers)
    s.status, s.outcome = "completed", result["outcome"]
    s.warning_detected = result["warning_detected"]
    s.completed_at = datetime.utcnow()
    db.commit()
    return {"session_id": s.id, "status": s.status, **result}


@app.get("/api/v1/sessions/{session_id}")
def get_session(session_id: int, db: Session = Depends(get_db)):
    return session_out(get_session_or_404(db, session_id))
