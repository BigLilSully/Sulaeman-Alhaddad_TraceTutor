from app.models import Attempt, Concept, ConceptMastery, Exercise, LearningSession
from app.services.recommender import recommend_next


def _create_session_with_mastery(db_session, scores):
    session = LearningSession()
    db_session.add(session)
    db_session.flush()
    concepts = db_session.query(Concept).order_by(Concept.display_order).all()
    for concept in concepts:
        db_session.add(
            ConceptMastery(
                session_id=session.id,
                concept_id=concept.id,
                mastery_score=scores.get(concept.id, 0.50),
            )
        )
    db_session.commit()
    return session


def _recommend(db_session, session):
    concepts = db_session.query(Concept).all()
    mastery_rows = db_session.query(ConceptMastery).filter_by(session_id=session.id).all()
    exercises = db_session.query(Exercise).all()
    attempts = db_session.query(Attempt).filter_by(session_id=session.id).all()
    return recommend_next(concepts, mastery_rows, exercises, attempts)


def test_recommendation_selects_low_mastery_concept(db_session):
    session = _create_session_with_mastery(
        db_session,
        {
            "variables_types": 0.65,
            "conditionals": 0.55,
            "loops": 0.30,
            "functions_lists": 0.60,
        },
    )

    recommendation = _recommend(db_session, session)

    assert recommendation.concept.id == "loops"
    assert recommendation.mastery.mastery_score == 0.30
    assert recommendation.exercise.primary_concept == "loops"


def test_completed_exercises_are_avoided(db_session):
    session = _create_session_with_mastery(
        db_session,
        {
            "variables_types": 0.65,
            "conditionals": 0.55,
            "loops": 0.30,
            "functions_lists": 0.60,
        },
    )
    db_session.add(
        Attempt(
            session_id=session.id,
            exercise_id="loop-001",
            selected_answer="6",
            correctness=True,
            hints_used=0,
            mastery_delta=0.12,
        )
    )
    db_session.commit()

    recommendation = _recommend(db_session, session)

    assert recommendation.concept.id == "loops"
    assert recommendation.exercise.id != "loop-001"


def test_recommendation_has_readable_reasons(db_session):
    session = _create_session_with_mastery(db_session, {"conditionals": 0.35})

    recommendation = _recommend(db_session, session)

    assert "lower current estimates" in recommendation.explanation
    assert any("Current estimate" in item for item in recommendation.evidence)
