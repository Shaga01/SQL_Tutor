type Props = {
  mastery: Record<string, number>;
};

export function ProgressFocusCard({ mastery }: Props) {
  const sorted = Object.entries(mastery).sort((a, b) => a[1] - b[1]);
  const weakest = sorted.slice(0, 3);
  const weakestTotal = weakest.reduce((sum, [, score]) => sum + score, 0);

  return (
    <section className="card">
      <h2>Learning Focus</h2>
      {sorted.length === 0 ? (
        <p>No interactions yet. Start chatting or run SQL to build your profile.</p>
      ) : (
        <>
          <p>Weakest concepts first:</p>
          <ul>
            {weakest.map(([concept, score]) => {
              const normalized = weakestTotal > 0 ? (score / weakestTotal) * 100 : 0;
              return <li key={concept}>{concept}: {Math.round(normalized)}%</li>;
            })}
          </ul>
        </>
      )}
    </section>
  );
}
