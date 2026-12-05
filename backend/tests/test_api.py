from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base, get_db
from app.questions import QUESTIONS

eng = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
Base.metadata.create_all(eng)
TestSession = sessionmaker(bind=eng)


def override():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override
c = TestClient(app)


def run(answers):
    sid = c.post("/api/v1/sessions", json={"disclaimer_accepted": True}).json()["id"]
    for q in QUESTIONS:
        default = "2" if q["type"] == "text" else "no"
        r = c.post(f"/api/v1/sessions/{sid}/responses", json={"question_key": q["key"], "answer": answers.get(q["key"], default)})
        assert r.status_code == 201
    return sid, c.post(f"/api/v1/sessions/{sid}/screen")


def test_health():
    assert c.get("/health").json() == {"status": "ok"}


def test_questions():
    assert any(q["key"] == "fever" for q in c.get("/api/v1/questions").json())


def test_disclaimer_required():
    assert c.post("/api/v1/sessions", json={"disclaimer_accepted": False}).status_code == 400


def test_testing_recommended():
    _, r = run({"fever": "yes"})
    assert r.json()["outcome"] == "testing_recommended"


def test_urgent_on_warning_sign():
    _, r = run({"convulsions": "yes"})
    assert r.json()["outcome"] == "urgent_referral" and r.json()["warning_detected"]


def test_incomplete_and_completed_rejected():
    sid = c.post("/api/v1/sessions", json={"disclaimer_accepted": True}).json()["id"]
    assert c.post(f"/api/v1/sessions/{sid}/screen").status_code == 400
    sid2, _ = run({})
    assert c.post(f"/api/v1/sessions/{sid2}/screen").status_code == 400
    assert c.post(f"/api/v1/sessions/{sid2}/responses", json={"question_key": "fever", "answer": "yes"}).status_code == 400


def test_invalid_inputs():
    sid = c.post("/api/v1/sessions", json={"disclaimer_accepted": True}).json()["id"]
    assert c.post(f"/api/v1/sessions/{sid}/responses", json={"question_key": "xyz", "answer": "yes"}).status_code == 400
    assert c.post(f"/api/v1/sessions/{sid}/responses", json={"question_key": "fever", "answer": "maybe"}).status_code == 400
    assert c.get("/api/v1/sessions/9999").status_code == 404
