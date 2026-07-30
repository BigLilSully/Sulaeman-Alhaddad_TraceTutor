import type { Dashboard } from "../types";
import { ConceptCard } from "../components/ConceptCard";
import { RecommendationPanel } from "../components/RecommendationPanel";

type Props = {
  dashboard: Dashboard | null;
  loading: boolean;
  error: string | null;
  onCreateSession: () => void;
  onStartRecommended: () => void;
  onPracticeConcept: (conceptId: string) => void;
};

export function DashboardPage({
  dashboard,
  loading,
  error,
  onCreateSession,
  onStartRecommended,
  onPracticeConcept,
}: Props) {
  if (!dashboard) {
    return (
      <main className="page home">
        <section>
          <p className="eyebrow">TraceTutor</p>
          <h1>Practice reading, tracing, and debugging short Python programs.</h1>
          <p>
            Start an anonymous session to see current concept estimates, recent evidence, and the reason behind each
            practice recommendation.
          </p>
          <button className="primary-action" type="button" onClick={onCreateSession} disabled={loading}>
            {loading ? "Starting..." : "Start practice session"}
          </button>
          {error && <p className="error-text" role="alert">{error}</p>}
        </section>
      </main>
    );
  }

  const session = dashboard.session;
  const accuracy = session.total_attempts === 0
    ? 0
    : Math.round((session.total_correct / session.total_attempts) * 100);

  return (
    <main className="page">
      <div className="section-heading">
        <div>
          <p className="eyebrow">TraceTutor</p>
          <h1>Dashboard</h1>
          <p className="meta">Current estimates are practice signals from this session, not a test score.</p>
        </div>
        <div className="summary-strip">
          <span>{session.total_attempts} attempts</span>
          <span>{accuracy}% correct this session</span>
          <span>{session.total_hints_used} hints</span>
        </div>
      </div>

      {error && <p className="error-text" role="alert">{error}</p>}

      <RecommendationPanel
        recommendation={dashboard.recommendation}
        onStartRecommended={onStartRecommended}
      />

      <section>
        <h2>Current concept estimates</h2>
        <p className="meta">Use these as session-based practice signals, not validated knowledge scores.</p>
        <div className="grid">
          {dashboard.concept_mastery.map((row) => (
            <ConceptCard
              key={row.concept_id}
              conceptId={row.concept_id}
              concept={row.concept_name}
              score={row.mastery_score}
              attempts={row.total_attempts}
              correct={row.correct_attempts}
              recentIncorrect={row.recent_incorrect_count}
              onPracticeConcept={onPracticeConcept}
            />
          ))}
        </div>
      </section>

      <section className="two-column">
        <div>
          <h2>Recent activity</h2>
          {dashboard.recent_attempts.length === 0 ? (
            <p className="empty-state">No attempts yet. Start the recommended exercise to create recent evidence.</p>
          ) : (
            <div className="attempt-list">
              {dashboard.recent_attempts.map((attempt) => (
                <article key={attempt.id} className="card compact">
                  <strong>{attempt.exercise_title}</strong>
                  <p className="meta">
                    {attempt.correct ? "Correct" : "Not correct"} · selected {attempt.selected_answer} · hints opened {attempt.hints_used}
                  </p>
                </article>
              ))}
            </div>
          )}
        </div>

        <aside className="panel">
          <h2>Session summary</h2>
          <p>
            Based on this session: {session.total_attempts} attempts with {session.total_correct} correct responses.
          </p>
          <p>
            Recommended next concept: <strong>{dashboard.recommendation.recommended_concept_name}</strong>.
          </p>
          <p className="meta">{dashboard.recommendation.explanation}</p>
        </aside>
      </section>
    </main>
  );
}
