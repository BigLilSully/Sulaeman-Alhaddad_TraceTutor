from app.models import Attempt
from app.routes.attempts import submit_attempt
from app.routes.dashboard import get_dashboard
from app.routes.exercises import get_exercise, list_exercises
from app.routes.sessions import create_session
from app.schemas import AttemptCreate


def test_session_creation_initializes_four_mastery_scores(db_session):
    session = create_session(db_session)

    assert len(session.mastery) == 4
    assert {row.mastery_score for row in session.mastery} == {0.5}


def test_exercise_response_does_not_expose_correct_answer(db_session):
    exercise = get_exercise("var-001", db_session)
    data = exercise.model_dump()

    assert data["id"] == "var-001"
    assert len(data["hints"]) >= 2
    assert "correct_answer" not in data
    assert "explanation" not in data


def test_exercise_filters(db_session):
    exercises = list_exercises(concept="loops", difficulty=1, exercise_type=None, db=db_session)

    assert exercises
    assert all(item.primary_concept == "loops" for item in exercises)
    assert all(item.difficulty == 1 for item in exercises)


def test_seeded_item_bank_has_six_exercises_per_concept(db_session):
    exercises = list_exercises(concept=None, difficulty=None, exercise_type=None, db=db_session)
    counts = {}
    for exercise in exercises:
        counts[exercise.primary_concept] = counts.get(exercise.primary_concept, 0) + 1
        assert len(exercise.hints) >= 2

    assert len(exercises) == 24
    assert counts == {
        "variables_types": 6,
        "conditionals": 6,
        "loops": 6,
        "functions_lists": 6,
    }


def test_attempt_persistence(db_session):
    session_id = create_session(db_session).id

    result = submit_attempt(
        session_id,
        AttemptCreate(
            exercise_id="var-001",
            selected_answer="5",
            hints_used=0,
            time_on_item_seconds=25,
        ),
        db_session,
    )

    assert result.correct is True
    assert result.previous_mastery == 0.5
    assert result.updated_mastery == 0.62
    assert result.affected_concept == "variables_types"
    assert db_session.query(Attempt).filter_by(session_id=session_id).count() == 1


def test_dashboard_output(db_session):
    session_id = create_session(db_session).id
    submit_attempt(
        session_id,
        AttemptCreate(
            exercise_id="cond-003",
            selected_answer="The numbers must be strings",
            hints_used=1,
            time_on_item_seconds=40,
        ),
        db_session,
    )

    dashboard = get_dashboard(session_id, db_session)

    assert len(dashboard.concept_mastery) == 4
    assert len(dashboard.recent_attempts) == 1
    assert dashboard.recent_attempts[0].correct is False
    assert dashboard.recommendation.recommended_concept
    assert dashboard.suggested_next_exercise is not None
