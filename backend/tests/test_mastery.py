from app.services.mastery import update_mastery_score


def test_correct_answer_increases_mastery():
    update = update_mastery_score(0.50, correct=True, hints_used=0)

    assert update.old_score == 0.50
    assert update.new_score == 0.62
    assert update.delta == 0.12
    assert "Correct with no hints" in update.reason


def test_incorrect_answer_decreases_mastery():
    update = update_mastery_score(0.50, correct=False, hints_used=0)

    assert update.new_score == 0.42
    assert update.delta == -0.08
    assert "Incorrect with no hints" in update.reason


def test_hints_reduce_correct_answer_gain():
    one_hint = update_mastery_score(0.50, correct=True, hints_used=1)
    two_hints = update_mastery_score(0.50, correct=True, hints_used=2)

    assert one_hint.delta == 0.08
    assert two_hints.delta == 0.04
    assert one_hint.delta < 0.12
    assert two_hints.delta < one_hint.delta


def test_score_clamping():
    high = update_mastery_score(0.96, correct=True, hints_used=0)
    low = update_mastery_score(0.02, correct=False, hints_used=0)

    assert high.new_score == 1.00
    assert high.delta == 0.04
    assert "clamped" in high.reason
    assert low.new_score == 0.00
    assert low.delta == -0.02
    assert "clamped" in low.reason
