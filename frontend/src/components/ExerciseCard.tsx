import type { AttemptResult, Exercise } from "../types";

type Props = {
  exercise: Exercise;
  selectedAnswer: string;
  onSelectAnswer: (answer: string) => void;
  onSubmit: () => void;
  result: AttemptResult | null;
  submitting: boolean;
};

function typeLabel(type: string): string {
  return type.replace(/_/g, " ");
}

export function ExerciseCard({
  exercise,
  selectedAnswer,
  onSelectAnswer,
  onSubmit,
  result,
  submitting,
}: Props) {
  return (
    <section className="card exercise-card">
      <div className="section-heading">
        <div>
          <h1>{exercise.title}</h1>
          <p className="meta">
            {typeLabel(exercise.exercise_type)} · difficulty {exercise.difficulty}
          </p>
        </div>
      </div>
      <p className="exercise-prompt">{exercise.prompt}</p>
      <pre><code>{exercise.code_snippet}</code></pre>

      <fieldset className="choices" disabled={Boolean(result)}>
        <legend>Select one answer</legend>
        {exercise.answer_choices.map((choice) => (
          <label key={choice} className="choice">
            <input
              type="radio"
              name="answer"
              value={choice}
              checked={selectedAnswer === choice}
              disabled={Boolean(result)}
              onChange={() => onSelectAnswer(choice)}
            />
            <span>{choice}</span>
          </label>
        ))}
      </fieldset>

      <button className="primary-action" type="button" disabled={!selectedAnswer || Boolean(result) || submitting} onClick={onSubmit}>
        {submitting ? "Submitting..." : "Submit answer"}
      </button>

      {result && (
        <div className={result.correct ? "feedback correct" : "feedback incorrect"}>
          <h2>{result.correct ? "Feedback: correct" : "Feedback: not correct yet"}</h2>
          <p>{result.explanation}</p>
          <p>
            <strong>Current estimate for {result.affected_concept_name}:</strong>{" "}
            {Math.round(result.previous_mastery * 100)}% to {Math.round(result.updated_mastery * 100)}%
            {" "}({result.delta > 0 ? "+" : ""}{result.delta.toFixed(2)})
          </p>
          <p>{result.mastery_change_reason}</p>
        </div>
      )}
    </section>
  );
}
