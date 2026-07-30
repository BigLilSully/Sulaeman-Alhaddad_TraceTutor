from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Attempt
from app.routes.sessions import build_recommendation, get_session_or_404
from app.routes.utils import attempt_to_recent_read, mastery_to_read, session_to_read
from app.schemas import DashboardRead

router = APIRouter(prefix="/api/sessions/{session_id}/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardRead)
def get_dashboard(session_id: str, db: Session = Depends(get_db)) -> DashboardRead:
    session = get_session_or_404(db, session_id)
    recommendation = build_recommendation(db, session)
    recent_attempts = (
        db.query(Attempt)
        .options(joinedload(Attempt.exercise))
        .filter(Attempt.session_id == session.id)
        .order_by(Attempt.timestamp.desc())
        .limit(5)
        .all()
    )
    sorted_mastery = sorted(session.mastery, key=lambda row: row.concept.display_order)
    return DashboardRead(
        session=session_to_read(session),
        concept_mastery=[mastery_to_read(row) for row in sorted_mastery],
        recent_attempts=[attempt_to_recent_read(attempt) for attempt in recent_attempts],
        recommendation=recommendation,
        suggested_next_exercise=recommendation.recommended_exercise,
    )
