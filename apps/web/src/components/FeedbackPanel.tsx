import type { TutorResponse } from "../lib/api";

type Props = {
  feedback: TutorResponse | null;
  error: string | null;
  onUseAndRun: (sql: string) => void;
};

export function FeedbackPanel({ feedback, error, onUseAndRun }: Props) {
  if (!feedback) {
    return (
      <section className="card">
        <h2>Tutor Feedback</h2>
        {error && <p className="error"><strong>Request error:</strong> {error}</p>}
        <p>Ask the tutor to get diagnosis and guided fixes.</p>
      </section>
    );
  }

  return (
    <section className="card">
      <h2>Tutor Feedback</h2>
      {error && <p className="error"><strong>Request error:</strong> {error}</p>}
      <p><strong>Intent:</strong> {feedback.intent}</p>
      <p><strong>Confidence:</strong> {Math.round(feedback.confidence * 100)}%</p>
      <p><strong>Overall Score:</strong> {feedback.overall_score}/100</p>
      <h3>Rubric Scores</h3>
      <ul>{Object.entries(feedback.rubric_scores).map(([k, v]) => <li key={k}>{k}: {v}</li>)}</ul>
      <p><strong>Diagnosis:</strong> {feedback.diagnosis}</p>
      <p><strong>Why:</strong> {feedback.why}</p>
      <p><strong>Corrected SQL:</strong></p>
      <pre>{feedback.corrected_sql}</pre>
      {feedback.corrected_sql.startsWith("SELECT") && (
        <button onClick={() => onUseAndRun(feedback.corrected_sql)}>Use This SQL And Run</button>
      )}
      <h3>Step-by-step</h3>
      <ul>{feedback.steps.map((s) => <li key={s}>{s}</li>)}</ul>
      <h3>Validation Checklist</h3>
      <ul>{feedback.validation_checklist.map((s) => <li key={s}>{s}</li>)}</ul>
      {feedback.follow_up_questions.length > 0 && (
        <>
          <h3>Follow-up Questions</h3>
          <ul>{feedback.follow_up_questions.map((q) => <li key={q}>{q}</li>)}</ul>
        </>
      )}
    </section>
  );
}
