type Props = {
  question: string;
  setQuestion: (v: string) => void;
  onAsk: () => void;
  disabled?: boolean;
  history: string[];
};

export function ChatTutorPage({ question, setQuestion, onAsk, disabled, history }: Props) {
  return (
    <section className="card">
      <h2>Chat Tutor</h2>
      <textarea
        rows={4}
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ask any SQL topic, or ask for help debugging your assignment query."
      />
      <button onClick={onAsk} disabled={disabled}>{disabled ? "Working..." : "Ask Tutor"}</button>
      {history.length > 0 && (
        <>
          <h3>Session Thread</h3>
          <div className="chatLog">
            {history.slice(-8).map((line, idx) => (
              <p key={`${line}-${idx}`}>{line}</p>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
