from dataclasses import dataclass
from typing import Iterable, Optional

from app.models import Attempt, Concept, ConceptMastery, Exercise


@dataclass(frozen=True)
class Recommendation:
    concept: Concept
    mastery: ConceptMastery
    exercise: Optional[Exercise]
    explanation: str
    evidence: list[str]


def allowed_difficulties(mastery_score: float) -> set[int]:
    if mastery_score < 0.40:
        return {1}
    if mastery_score <= 0.70:
        return {1, 2}
    return {2}


def recommend_next(
    concepts: Iterable[Concept],
    mastery_rows: Iterable[ConceptMastery],
    exercises: Iterable[Exercise],
    attempts: Iterable[Attempt],
) -> Recommendation:
    active_concepts = {concept.id: concept for concept in concepts if concept.active}
    mastery_by_concept = {
        row.concept_id: row for row in mastery_rows if row.concept_id in active_concepts
    }
    completed_exercise_ids = {attempt.exercise_id for attempt in attempts}
    recent_attempts = list(attempts)[-6:]
    recent_practiced = {attempt.exercise.primary_concept for attempt in recent_attempts if attempt.exercise}
    recent_incorrect_concepts = {
        attempt.exercise.primary_concept
        for attempt in recent_attempts
        if attempt.exercise and not attempt.correctness
    }

    def concept_rank(row: ConceptMastery) -> tuple[float, int, int, int]:
        not_recent_bonus = 0 if row.concept_id not in recent_practiced else 1
        return (
            row.mastery_score,
            -row.recent_incorrect_count,
            not_recent_bonus,
            active_concepts[row.concept_id].display_order,
        )

    selected_mastery = sorted(mastery_by_concept.values(), key=concept_rank)[0]
    selected_concept = active_concepts[selected_mastery.concept_id]
    difficulties = allowed_difficulties(selected_mastery.mastery_score)
    active_exercises = [exercise for exercise in exercises if exercise.active_status]

    candidates = [
        exercise
        for exercise in active_exercises
        if exercise.primary_concept == selected_concept.id
        and exercise.id not in completed_exercise_ids
        and exercise.difficulty in difficulties
    ]
    if not candidates:
        candidates = [
            exercise
            for exercise in active_exercises
            if exercise.primary_concept == selected_concept.id
            and exercise.id not in completed_exercise_ids
        ]
    if not candidates:
        candidates = [
            exercise
            for exercise in active_exercises
            if exercise.id not in completed_exercise_ids
            and exercise.difficulty in difficulties
        ]
    if not candidates:
        candidates = [exercise for exercise in active_exercises if exercise.id not in completed_exercise_ids]

    selected_exercise = sorted(
        candidates,
        key=lambda exercise: (
            exercise.difficulty,
            exercise.primary_concept != selected_concept.id,
            exercise.id,
        ),
    )[0] if candidates else None

    difficulty_text = "easy" if difficulties == {1} else "easy or medium" if difficulties == {1, 2} else "medium"
    evidence = [
        f"Current estimate for {selected_concept.name}: {selected_mastery.mastery_score:.0%}.",
        f"Recent not-correct attempts for this concept: {selected_mastery.recent_incorrect_count}.",
        f"Based on this estimate, TraceTutor looks for {difficulty_text} uncompleted exercises.",
    ]
    explanation_parts = [
        f"{selected_concept.name} is recommended because it is one of the lower current estimates in this session"
    ]
    if selected_mastery.recent_incorrect_count > 0 or selected_concept.id in recent_incorrect_concepts:
        explanation_parts.append("recent evidence includes a not-correct attempt in this area")
    if selected_concept.id not in recent_practiced:
        evidence.append("This concept has not been practiced in the most recent attempts.")
        explanation_parts.append("it has not been practiced recently")
    if selected_exercise:
        evidence.append(
            f"{selected_exercise.title} is uncompleted and has difficulty {selected_exercise.difficulty}."
        )
        explanation = (
            f"{'; '.join(explanation_parts)}. The selected exercise is still uncompleted "
            "and fits the current difficulty guidance for more practice."
        )
    else:
        evidence.append("No uncompleted active exercise is available.")
        explanation = (
            f"Review {selected_concept.name} next because it is one of your lower current estimates, "
            "but the current item bank has no uncompleted exercise to assign."
        )

    return Recommendation(
        concept=selected_concept,
        mastery=selected_mastery,
        exercise=selected_exercise,
        explanation=explanation,
        evidence=evidence,
    )
