from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Concept(Base):
    __tablename__ = "concepts"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    display_order = Column(Integer, nullable=False)
    active = Column(Boolean, default=True, nullable=False)


class Exercise(Base):
    __tablename__ = "exercises"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    prompt = Column(Text, nullable=False)
    code_snippet = Column(Text, nullable=False)
    exercise_type = Column(String, nullable=False, index=True)
    answer_choices = Column(JSON, nullable=False)
    correct_answer = Column(String, nullable=False)
    primary_concept = Column(String, ForeignKey("concepts.id"), nullable=False, index=True)
    secondary_concepts = Column(JSON, default=list, nullable=False)
    misconception_tags = Column(JSON, default=list, nullable=False)
    difficulty = Column(Integer, nullable=False, index=True)
    hints = Column(JSON, default=list, nullable=False)
    explanation = Column(Text, nullable=False)
    active_status = Column(Boolean, default=True, nullable=False, index=True)

    concept = relationship("Concept")


class LearningSession(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    started_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(String, default="active", nullable=False)
    total_attempts = Column(Integer, default=0, nullable=False)
    total_correct = Column(Integer, default=0, nullable=False)
    total_hints_used = Column(Integer, default=0, nullable=False)

    attempts = relationship("Attempt", back_populates="session")
    mastery = relationship("ConceptMastery", back_populates="session")


class Attempt(Base):
    __tablename__ = "attempts"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False, index=True)
    exercise_id = Column(String, ForeignKey("exercises.id"), nullable=False, index=True)
    selected_answer = Column(String, nullable=False)
    correctness = Column(Boolean, nullable=False)
    hints_used = Column(Integer, default=0, nullable=False)
    time_on_item_seconds = Column(Integer, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    mastery_delta = Column(Float, nullable=False)

    session = relationship("LearningSession", back_populates="attempts")
    exercise = relationship("Exercise")


class ConceptMastery(Base):
    __tablename__ = "concept_mastery"
    __table_args__ = (UniqueConstraint("session_id", "concept_id", name="uq_session_concept"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("sessions.id"), nullable=False, index=True)
    concept_id = Column(String, ForeignKey("concepts.id"), nullable=False, index=True)
    mastery_score = Column(Float, default=0.50, nullable=False)
    total_attempts = Column(Integer, default=0, nullable=False)
    correct_attempts = Column(Integer, default=0, nullable=False)
    recent_incorrect_count = Column(Integer, default=0, nullable=False)
    last_update = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    session = relationship("LearningSession", back_populates="mastery")
    concept = relationship("Concept")
