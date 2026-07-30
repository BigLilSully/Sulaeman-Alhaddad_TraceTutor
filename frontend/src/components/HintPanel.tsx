type Props = {
  hints: string[];
  hintsUsed: number;
  disabled: boolean;
  onRevealHint: () => void;
};

export function HintPanel({ hints, hintsUsed, disabled, onRevealHint }: Props) {
  const visibleHints = hints.slice(0, hintsUsed);

  return (
    <section className="panel">
      <h2>Hints</h2>
      <p className="meta">
        Open hints one at a time when you want support. Hints guide your tracing without giving the answer.
      </p>
      <p className="meta">Hint use is included in the visible estimate change after you submit.</p>
      {visibleHints.length === 0 ? (
        <p className="empty-state">No hints opened yet. Try the item first, or open a hint if you are stuck.</p>
      ) : (
        <ol className="hint-list">
          {visibleHints.map((hint, index) => (
            <li key={hint}>
              <strong>Hint {index + 1}</strong>: {hint.replace(/^Hint \d+:\s*/, "")}
            </li>
          ))}
        </ol>
      )}
      {hintsUsed < hints.length ? (
        <button type="button" onClick={onRevealHint} disabled={disabled}>
          Reveal hint {hintsUsed + 1}
        </button>
      ) : (
        <p className="meta">All available hints are open.</p>
      )}
    </section>
  );
}
