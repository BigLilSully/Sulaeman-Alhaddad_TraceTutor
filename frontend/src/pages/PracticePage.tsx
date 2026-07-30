import { useEffect, useRef, useState } from "react";
import type { AttemptResult, Exercise } from "../types";
import { getExercise, submitAttempt } from "../api";
import { ExerciseCard } from "../components/ExerciseCard";
import { HintPanel } from "../components/HintPanel";
import { RecommendationPanel } from "../components/RecommendationPanel";

type Props = {
  sessionId: string;
  exerciseId: string;
  onBackToDashboard: () => void;
  onContinueWithExercise: (exerciseId: string) => void;
};

export function PracticePage({
  sessionId,
  exerciseId,
  onBackToDashboard,
  onContinueWithExercise,
}: Props) {
  const [exercise, setExercise] = useState<Exercise | null>(null);
  const [selectedAnswer, setSelectedAnswer] = useState("");
  const [hintsUsed, setHintsUsed] = useState(0);
  const [startedAt, setStartedAt] = useState(Date.now());
  const [result, setResult] = useState<AttemptResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const submitLocked = useRef(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    setExercise(null);
    setSelectedAnswer("");
    setHintsUsed(0);
    setResult(null);
    setStartedAt(Date.now());
    submitLocked.current = false;

    getExercise(exerciseId)
      .then((item) => {
        if (active) setExercise(item);
      })
      .catch(() => {
        if (active) setError("Could not load this exercise. Return to the dashboard and try again.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [exerciseId]);

  async function handleSubmit() {
    if (!exercise || result || submitLocked.current) return;
    submitLocked.current = true;
    setSubmitting(true);
    setError(null);
    try {
      const attemptResult = await submitAttempt({
        sessionId,
        exerciseId: exercise.id,
        selectedAnswer,
        hintsUsed,
        timeOnItemSeconds: Math.max(1, Math.round((Date.now() - startedAt) / 1000)),
      });
      setResult(attemptResult);
    } catch {
      setError("Could not submit the attempt. Check that the backend is running and try again.");
      submitLocked.current = false;
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return <main className="page"><p className="empty-state" aria-live="polite">Loading exercise...</p></main>;
  }

  if (!exercise) {
    return (
      <main className="page">
        <p className="error-text" role="alert">{error ?? "Exercise not found."}</p>
        <button type="button" onClick={onBackToDashboard}>Return to dashboard</button>
      </main>
    );
  }

  return (
    <main className="page two-column">
      <section>
        {error && <p className="error-text" role="alert">{error}</p>}
        <ExerciseCard
          exercise={exercise}
          selectedAnswer={selectedAnswer}
          onSelectAnswer={setSelectedAnswer}
          onSubmit={handleSubmit}
          result={result}
          submitting={submitting}
        />

        {result && (
          <div className="action-row">
            <button type="button" onClick={onBackToDashboard}>Return to dashboard and review progress</button>
            {result.recommendation.recommended_exercise && (
              <button className="primary-action" type="button" onClick={() => onContinueWithExercise(result.recommendation.recommended_exercise!.id)}>
                Continue to recommended exercise
              </button>
            )}
          </div>
        )}
      </section>

      <aside>
        <HintPanel
          hints={exercise.hints}
          hintsUsed={hintsUsed}
          disabled={Boolean(result)}
          onRevealHint={() => setHintsUsed((count) => Math.min(count + 1, exercise.hints.length))}
        />

        {result && (
          <RecommendationPanel
            recommendation={result.recommendation}
            onStartRecommended={() => {
              if (result.recommendation.recommended_exercise) {
                onContinueWithExercise(result.recommendation.recommended_exercise.id);
              }
            }}
          />
        )}
      </aside>
    </main>
  );
}
