import type { SandboxResponse } from "../lib/api";

type Props = {
  result: SandboxResponse | null;
  onRun: () => void;
  disabled?: boolean;
  error?: string | null;
};

export function SandboxPage({ result, onRun, disabled, error }: Props) {
  return (
    <section className="card">
      <h2>SQL Sandbox</h2>
      <button onClick={onRun} disabled={disabled}>{disabled ? "Running..." : "Run SQL"}</button>
      {error && <p className="error"><strong>Request error:</strong> {error}</p>}
      {!result && <p>Run your SQL to view output and diagnostics.</p>}
      {result && (
        <>
          <p><strong>Status:</strong> {result.ok ? "Success" : "Error"}</p>
          {result.error && <p><strong>Error:</strong> {result.error}</p>}
          {result.analysis.length > 0 && (
            <>
              <h3>Analysis</h3>
              <ul>{result.analysis.map((a) => <li key={a}>{a}</li>)}</ul>
            </>
          )}
          {result.ok && result.rows.length > 0 && (
            <>
              <h3>Rows ({result.rows.length})</h3>
              <pre>{JSON.stringify(result.rows, null, 2)}</pre>
            </>
          )}
        </>
      )}
    </section>
  );
}
