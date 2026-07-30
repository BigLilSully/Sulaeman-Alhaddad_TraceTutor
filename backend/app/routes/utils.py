from app.models import Attempt, ConceptMastery, Exercise, LearningSession
from app.schemas import (
    ConceptMasteryRead,
    ExerciseRead,
    RecentAttemptRead,
    SessionRead,
)


def exercise_to_read(exercise: Exercise) -> ExerciseRead:
    return ExerciseRead(
        id=exercise.id,
        title=exercise.title,
        prompt=exercise.prompt,
        code_snippet=exercise.code_snippet,
        exercise_type=exercise.exercise_type,
        answer_choices=exercise.answer_choices,
        primary_concept=exercise.primary_concept,
        secondary_concepts=exercise.secondary_concepts,
        misconception_tags=exercise.misconception_tags,
        difficulty=exercise.difficulty,
        hints=exercise.hints,
        active_status=exercise.active_status,
    )


def mastery_to_read(row: ConceptMastery) -> ConceptMasteryRead:
    return ConceptMasteryRead(
        concept_id=row.concept_id,
        concept_name=row.concept.name,
        mastery_score=row.mastery_score,
        total_attempts=row.total_attempts,
        correct_attempts=row.correct_attempts,
        recent_incorrect_count=row.recent_incorrect_count,
        last_update=row.last_update,
    )


def session_to_read(session: LearningSession) -> SessionRead:
    sorted_mastery = sorted(session.mastery, key=lambda row: row.concept.display_order)
    return SessionRead(
        id=session.id,
        started_at=session.started_at,
        ended_at=session.ended_at,
        status=session.status,
        total_attempts=session.total_attempts,
        total_correct=session.total_correct,
        total_hints_used=session.total_hints_used,
        mastery=[mastery_to_read(row) for row in sorted_mastery],
    )


def attempt_to_recent_read(attempt: Attempt) -> RecentAttemptRead:
    return RecentAttemptRead(
        id=attempt.id,
        exercise_id=attempt.exercise_id,
        exercise_title=attempt.exercise.title,
        selected_answer=attempt.selected_answer,
        correct=attempt.correctness,
        hints_used=attempt.hints_used,
        time_on_item_seconds=attempt.time_on_item_seconds,
        timestamp=attempt.timestamp,
        primary_concept=attempt.exercise.primary_concept,
    )
