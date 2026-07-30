from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Attempt, Concept, ConceptMastery, Exercise, LearningSession
from app.routes.utils import exercise_to_read, session_to_read
from app.schemas import RecommendationRead, SessionRead
from app.services.mastery import INITIAL_MASTERY
from app.services.recommender import recommend_next

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


def get_session_or_404(db: Session, session_id: str) -> LearningSession:
    session = (
        db.query(LearningSession)
        .options(joinedload(LearningSession.mastery).joinedload(ConceptMastery.concept))
        .filter(LearningSession.id == session_id)
        .first()
    )
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


def build_recommendation(db: Session, session: LearningSession) -> RecommendationRead:
    concepts = db.query(Concept).filter(Concept.active.is_(True)).order_by(Concept.display_order).all()
    mastery_rows = (
        db.query(ConceptMastery)
        .options(joinedload(ConceptMastery.concept))
        .filter(ConceptMastery.session_id == session.id)
        .all()
    )
    exercises = db.query(Exercise).filter(Exercise.active_status.is_(True)).all()
    attempts = (
        db.query(Attempt)
        .options(joinedload(Attempt.exercise))
        .filter(Attempt.session_id == session.id)
        .order_by(Attempt.timestamp)
        .all()
    )
    recommendation = recommend_next(concepts, mastery_rows, exercises, attempts)
    return RecommendationRead(
        recommended_concept=recommendation.concept.id,
        recommended_concept_name=recommendation.concept.name,
        recommended_exercise=exercise_to_read(recommendation.exercise) if recommendation.exercise else None,
        explanation=recommendation.explanation,
        evidence=recommendation.evidence,
        mastery_score=recommendation.mastery.mastery_score,
    )


@router.post("", response_model=SessionRead)
def create_session(db: Session = Depends(get_db)) -> SessionRead:
    concepts = db.query(Concept).filter(Concept.active.is_(True)).order_by(Concept.display_order).all()
    session = LearningSession()
    db.add(session)
    db.flush()
    for concept in concepts:
        db.add(
            ConceptMastery(
                session_id=session.id,
                concept_id=concept.id,
                mastery_score=INITIAL_MASTERY,
            )
        )
    db.commit()
    db.refresh(session)
    return session_to_read(get_session_or_404(db, session.id))


@router.get("/{session_id}", response_model=SessionRead)
def get_session(session_id: str, db: Session = Depends(get_db)) -> SessionRead:
    return session_to_read(get_session_or_404(db, session_id))


@router.get("/{session_id}/next", response_model=RecommendationRead)
def get_next(session_id: str, db: Session = Depends(get_db)) -> RecommendationRead:
    session = get_session_or_404(db, session_id)
    return build_recommendation(db, session)
