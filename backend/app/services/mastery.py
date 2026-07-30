from dataclasses import dataclass


INITIAL_MASTERY = 0.50
MIN_MASTERY = 0.00
MAX_MASTERY = 1.00


@dataclass(frozen=True)
class MasteryUpdate:
    old_score: float
    new_score: float
    delta: float
    reason: str


def clamp_score(score: float) -> float:
    return max(MIN_MASTERY, min(MAX_MASTERY, round(score, 4)))


def mastery_delta(correct: bool, hints_used: int) -> tuple[float, str]:
    if correct and hints_used == 0:
        return 0.12, "Correct with no hints: strong independent evidence, so the current estimate increases by 0.12."
    if correct and hints_used == 1:
        return 0.08, "Correct with one hint: positive evidence with some support, so the current estimate increases by 0.08."
    if correct:
        return 0.04, "Correct with two or more hints: supported success, so the current estimate increases by 0.04."
    if hints_used == 0:
        return -0.08, "Incorrect with no hints: the concept needs review, so the current estimate decreases by 0.08."
    return -0.04, "Incorrect after hints: the concept needs review, but hint use softens the estimate decrease to 0.04."


def update_mastery_score(old_score: float, correct: bool, hints_used: int) -> MasteryUpdate:
    delta, reason = mastery_delta(correct=correct, hints_used=hints_used)
    new_score = clamp_score(old_score + delta)
    actual_delta = round(new_score - old_score, 4)
    if actual_delta != delta:
        reason = f"{reason} The final score was clamped to stay between 0.00 and 1.00."
    return MasteryUpdate(
        old_score=old_score,
        new_score=new_score,
        delta=actual_delta,
        reason=reason,
    )
