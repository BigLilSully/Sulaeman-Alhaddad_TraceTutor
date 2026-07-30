export type ConceptMastery = {
  concept_id: string;
  concept_name: string;
  mastery_score: number;
  total_attempts: number;
  correct_attempts: number;
  recent_incorrect_count: number;
  last_update: string;
};

export type Exercise = {
  id: string;
  title: string;
  prompt: string;
  code_snippet: string;
  exercise_type: string;
  answer_choices: string[];
  primary_concept: string;
  secondary_concepts: string[];
  misconception_tags: string[];
  difficulty: number;
  hints: string[];
  active_status: boolean;
};

export type SessionState = {
  id: string;
  started_at: string;
  ended_at: string | null;
  status: string;
  total_attempts: number;
  total_correct: number;
  total_hints_used: number;
  mastery: ConceptMastery[];
};

export type Recommendation = {
  recommended_concept: string;
  recommended_concept_name: string;
  recommended_exercise: Exercise | null;
  explanation: string;
  evidence: string[];
  mastery_score: number;
};

export type RecentAttempt = {
  id: string;
  exercise_id: string;
  exercise_title: string;
  selected_answer: string;
  correct: boolean;
  hints_used: number;
  time_on_item_seconds: number | null;
  timestamp: string;
  primary_concept: string;
};

export type AttemptResult = {
  correct: boolean;
  explanation: string;
  affected_concept: string;
  affected_concept_name: string;
  previous_mastery: number;
  updated_mastery: number;
  delta: number;
  mastery_change_reason: string;
  recommended_next_concept: string;
  recommendation_reason: string;
  recommendation: Recommendation;
};

export type Dashboard = {
  session: SessionState;
  concept_mastery: ConceptMastery[];
  recent_attempts: RecentAttempt[];
  recommendation: Recommendation;
  suggested_next_exercise: Exercise | null;
};
