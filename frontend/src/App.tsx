import { useState } from "react";
import { createSession, getDashboard, listExercises } from "./api";
import type { Dashboard } from "./types";
import { DashboardPage } from "./pages/DashboardPage";
import { PracticePage } from "./pages/PracticePage";
import "./styles.css";

type View = "dashboard" | "practice";

export default function App() {
  const [view, setView] = useState<View>("dashboard");
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [activeExerciseId, setActiveExerciseId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function refreshDashboard(sessionId: string) {
    const updatedDashboard = await getDashboard(sessionId);
    setDashboard(updatedDashboard);
  }

  async function handleCreateSession() {
    setLoading(true);
    setError(null);
    try {
      const session = await createSession();
      await refreshDashboard(session.id);
    } catch {
      setError("Could not start a session. Make sure the backend is running at http://localhost:8000.");
    } finally {
      setLoading(false);
    }
  }

  function handleStartRecommended() {
    const exerciseId = dashboard?.recommendation.recommended_exercise?.id;
    if (!exerciseId) return;
    setActiveExerciseId(exerciseId);
    setView("practice");
  }

  async function handlePracticeConcept(conceptId: string) {
    setLoading(true);
    setError(null);
    try {
      const exercises = await listExercises({ concept: conceptId });
      const exercise = exercises[0];
      if (!exercise) {
        setError("No active exercise is available for that concept.");
        return;
      }
      setActiveExerciseId(exercise.id);
      setView("practice");
    } catch {
      setError("Could not load exercises for that concept.");
    } finally {
      setLoading(false);
    }
  }

  async function handleBackToDashboard() {
    if (dashboard) {
      setLoading(true);
      setError(null);
      try {
        await refreshDashboard(dashboard.session.id);
      } catch {
        setError("Could not refresh the dashboard.");
      } finally {
        setLoading(false);
      }
    }
    setView("dashboard");
  }

  function handleContinueWithExercise(exerciseId: string) {
    setActiveExerciseId(exerciseId);
    setView("practice");
  }

  if (view === "practice" && dashboard && activeExerciseId) {
    return (
      <PracticePage
        sessionId={dashboard.session.id}
        exerciseId={activeExerciseId}
        onBackToDashboard={handleBackToDashboard}
        onContinueWithExercise={handleContinueWithExercise}
      />
    );
  }

  return (
    <DashboardPage
      dashboard={dashboard}
      loading={loading}
      error={error}
      onCreateSession={handleCreateSession}
      onStartRecommended={handleStartRecommended}
      onPracticeConcept={handlePracticeConcept}
    />
  );
}
