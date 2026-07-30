from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Exercise
from app.routes.utils import exercise_to_read
from app.schemas import ExerciseRead

router = APIRouter(prefix="/api/exercises", tags=["exercises"])


@router.get("", response_model=List[ExerciseRead])
def list_exercises(
    concept: Optional[str] = Query(default=None),
    difficulty: Optional[int] = Query(default=None, ge=1, le=3),
    exercise_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> List[ExerciseRead]:
    query = db.query(Exercise).filter(Exercise.active_status.is_(True))
    if concept:
        query = query.filter(Exercise.primary_concept == concept)
    if difficulty:
        query = query.filter(Exercise.difficulty == difficulty)
    if exercise_type:
        query = query.filter(Exercise.exercise_type == exercise_type)
    exercises = query.order_by(Exercise.primary_concept, Exercise.difficulty, Exercise.id).all()
    return [exercise_to_read(exercise) for exercise in exercises]


@router.get("/{exercise_id}", response_model=ExerciseRead)
def get_exercise(exercise_id: str, db: Session = Depends(get_db)) -> ExerciseRead:
    exercise = db.get(Exercise, exercise_id)
    if exercise is None or not exercise.active_status:
        raise HTTPException(status_code=404, detail="Exercise not found")
    return exercise_to_read(exercise)
