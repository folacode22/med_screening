from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base


class ScreeningSession(Base):
    __tablename__ = "screening_sessions"
    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String, default="in_progress")
    outcome = Column(String, nullable=True)
    warning_detected = Column(Boolean, default=False)
    disclaimer_accepted = Column(Boolean, default=False)
    responses = relationship("ScreeningResponse", back_populates="session", cascade="all, delete-orphan")


class ScreeningResponse(Base):
    __tablename__ = "screening_responses"
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("screening_sessions.id"), nullable=False)
    question_key = Column(String, nullable=False)
    answer = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    session = relationship("ScreeningSession", back_populates="responses")
