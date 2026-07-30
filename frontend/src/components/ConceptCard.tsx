type Props = {
  conceptId?: string;
  concept: string;
  score: number;
  attempts?: number;
  correct?: number;
  recentIncorrect?: number;
  onPracticeConcept?: (conceptId: string) => void;
};

export function ConceptCard({
  conceptId,
  concept,
  score,
  attempts = 0,
  correct = 0,
  recentIncorrect = 0,
  onPracticeConcept,
}: Props) {
  const needsPractice = recentIncorrect > 0 || (attempts > 0 && score < 0.5);
  const statusText = needsPractice
    ? "Needs more practice"
    : attempts > 0
      ? "Recent evidence is steady"
      : "Not practiced yet";

  return (
    <article className="card">
      <div className="card-title">{concept}</div>
      <p className="meta">Current estimate for this session</p>
      <div className="mastery-row">
        <progress value={score} max={1} aria-label={`${concept} current estimate`} />
        <span>{Math.round(score * 100)}%</span>
      </div>
      <p className="meta">
        {attempts} attempts · {correct} correct · {recentIncorrect} recent not-correct
      </p>
      <p className={needsPractice ? "weak-indicator" : "status-indicator"}>{statusText}</p>
      {conceptId && onPracticeConcept && (
        <button className="secondary-button" type="button" onClick={() => onPracticeConcept(conceptId)}>
          Practice this concept
        </button>
      )}
    </article>
  );
}
