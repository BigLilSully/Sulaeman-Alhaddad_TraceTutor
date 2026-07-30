from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Attempt, ConceptMastery, Exercise
from app.routes.sessions import build_recommendation, get_session_or_404
from app.schemas import AttemptCreate, AttemptResultRead
from app.services.mastery import update_mastery_score

router = APIRouter(prefix="/api/sessions/{session_id}/attempts", tags=["attempts"])


@router.post("", response_model=AttemptResultRead)
def submit_attempt(
    session_id: str,
    payload: AttemptCreate,
    db: Session = Depends(get_db),
) -> AttemptResultRead:
    session = get_session_or_404(db, session_id)
    exercise = db.get(Exercise, payload.exercise_id)
    if exercise is None or not exercise.active_status:
        raise HTTPException(status_code=404, detail="Exercise not found")

    mastery = (
        db.query(ConceptMastery)
        .options(joinedload(ConceptMastery.concept))
        .filter(
            ConceptMastery.session_id == session.id,
            ConceptMastery.concept_id == exercise.primary_concept,
        )
        .first()
    )
    if mastery is None:
        raise HTTPException(status_code=500, detail="Concept mastery not initialized")

    correct = payload.selected_answer == exercise.correct_answer
    mastery_update = update_mastery_score(mastery.mastery_score, correct, payload.hints_used)

    mastery.mastery_score = mastery_update.new_score
    mastery.total_attempts += 1
    mastery.correct_attempts += 1 if correct else 0
    mastery.recent_incorrect_count = 0 if correct else mastery.recent_incorrect_count + 1
    mastery.last_update = datetime.now(timezone.utc)

    session.total_attempts += 1
    session.total_correct += 1 if correct else 0
    session.total_hints_used += payload.hints_used

    attempt = Attempt(
        session_id=session.id,
        exercise_id=exercise.id,
        selected_answer=payload.selected_answer,
        correctness=correct,
        hints_used=payload.hints_used,
        time_on_item_seconds=payload.time_on_item_seconds,
        mastery_delta=mastery_update.delta,
    )
    db.add(attempt)
    db.commit()
    db.refresh(session)

    recommendation = build_recommendation(db, session)
    return AttemptResultRead(
        correct=correct,
        explanation=exercise.explanation,
        affected_concept=exercise.primary_concept,
        affected_concept_name=mastery.concept.name,
        previous_mastery=mastery_update.old_score,
        updated_mastery=mastery_update.new_score,
        delta=mastery_update.delta,
        mastery_change_reason=mastery_update.reason,
        recommended_next_concept=recommendation.recommended_concept,
        recommendation_reason=recommendation.explanation,
        recommendation=recommendation,
    )
