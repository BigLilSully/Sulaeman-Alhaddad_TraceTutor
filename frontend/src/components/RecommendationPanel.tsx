import type { Recommendation } from "../types";

type Props = {
  recommendation: Recommendation | null;
  onStartRecommended: () => void;
};

export function RecommendationPanel({ recommendation, onStartRecommended }: Props) {
  if (!recommendation) {
    return <div className="panel">No practice recommendation yet.</div>;
  }

  return (
    <section className="panel highlight">
      <div className="section-heading">
        <div>
          <h2>Recommended next practice</h2>
          <p className="meta">
            Based on this session: {recommendation.recommended_concept_name} current estimate{" "}
            {Math.round(recommendation.mastery_score * 100)}%
          </p>
        </div>
        {recommendation.recommended_exercise && (
          <button className="primary-action" type="button" onClick={onStartRecommended}>Start recommended exercise</button>
        )}
      </div>
      <p>{recommendation.explanation}</p>
      {recommendation.recommended_exercise && (
        <p className="meta">Recommended exercise: {recommendation.recommended_exercise.title}</p>
      )}
      <h3>Why this recommendation?</h3>
      <ul className="evidence-list">
        {recommendation.evidence.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </section>
  );
}
