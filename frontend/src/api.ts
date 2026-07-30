import type { AttemptResult, Dashboard, Exercise, Recommendation, SessionState } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `API request failed: ${response.status}`);
  }

  return response.json();
}

export function createSession(): Promise<SessionState> {
  return request<SessionState>("/sessions", { method: "POST" });
}

export function getSession(sessionId: string): Promise<SessionState> {
  return request<SessionState>(`/sessions/${sessionId}`);
}

export function getDashboard(sessionId: string): Promise<Dashboard> {
  return request<Dashboard>(`/sessions/${sessionId}/dashboard`);
}

export function getExercise(exerciseId: string): Promise<Exercise> {
  return request<Exercise>(`/exercises/${exerciseId}`);
}

export function listExercises(params?: { concept?: string }): Promise<Exercise[]> {
  const query = params?.concept ? `?concept=${encodeURIComponent(params.concept)}` : "";
  return request<Exercise[]>(`/exercises${query}`);
}

export function getRecommendation(sessionId: string): Promise<Recommendation> {
  return request<Recommendation>(`/sessions/${sessionId}/next`);
}

export function submitAttempt(args: {
  sessionId: string;
  exerciseId: string;
  selectedAnswer: string;
  hintsUsed: number;
  timeOnItemSeconds: number;
}): Promise<AttemptResult> {
  return request<AttemptResult>(`/sessions/${args.sessionId}/attempts`, {
    method: "POST",
    body: JSON.stringify({
      exercise_id: args.exerciseId,
      selected_answer: args.selectedAnswer,
      hints_used: args.hintsUsed,
      time_on_item_seconds: args.timeOnItemSeconds,
    }),
  });
}
