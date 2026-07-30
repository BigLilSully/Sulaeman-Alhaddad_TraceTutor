from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ConceptRead(BaseModel):
    id: str
    name: str
    description: str
    display_order: int
    active: bool


class ExerciseRead(BaseModel):
    id: str
    title: str
    prompt: str
    code_snippet: str
    exercise_type: str
    answer_choices: List[str]
    primary_concept: str
    secondary_concepts: List[str]
    misconception_tags: List[str]
    difficulty: int
    hints: List[str]
    active_status: bool


class ConceptMasteryRead(BaseModel):
    concept_id: str
    concept_name: str
    mastery_score: float
    total_attempts: int
    correct_attempts: int
    recent_incorrect_count: int
    last_update: datetime


class SessionRead(BaseModel):
    id: str
    started_at: datetime
    ended_at: Optional[datetime]
    status: str
    total_attempts: int
    total_correct: int
    total_hints_used: int
    mastery: List[ConceptMasteryRead]


class RecommendationRead(BaseModel):
    recommended_concept: str
    recommended_concept_name: str
    recommended_exercise: Optional[ExerciseRead]
    explanation: str
    evidence: List[str]
    mastery_score: float


class AttemptCreate(BaseModel):
    exercise_id: str
    selected_answer: str
    hints_used: int = Field(default=0, ge=0)
    time_on_item_seconds: Optional[int] = Field(default=None, ge=0)


class RecentAttemptRead(BaseModel):
    id: str
    exercise_id: str
    exercise_title: str
    selected_answer: str
    correct: bool
    hints_used: int
    time_on_item_seconds: Optional[int]
    timestamp: datetime
    primary_concept: str


class AttemptResultRead(BaseModel):
    correct: bool
    explanation: str
    affected_concept: str
    affected_concept_name: str
    previous_mastery: float
    updated_mastery: float
    delta: float
    mastery_change_reason: str
    recommended_next_concept: str
    recommendation_reason: str
    recommendation: RecommendationRead


class DashboardRead(BaseModel):
    session: SessionRead
    concept_mastery: List[ConceptMasteryRead]
    recent_attempts: List[RecentAttemptRead]
    recommendation: RecommendationRead
    suggested_next_exercise: Optional[ExerciseRead]


class HealthRead(BaseModel):
    status: str
    service: str
    version: str
