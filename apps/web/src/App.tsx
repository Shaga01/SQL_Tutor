import { useEffect, useState } from "react";
import { AssignmentPanel } from "./components/AssignmentPanel";
import { FeedbackPanel } from "./components/FeedbackPanel";
import { ProgressFocusCard } from "./components/ProgressFocusCard";
import { ChatTutorPage } from "./pages/ChatTutorPage";
import { SandboxPage } from "./pages/SandboxPage";
import { askTutor, getHealth, getHistory, getMastery, runSandbox, type SandboxResponse, type TutorResponse } from "./lib/api";

const DEFAULT_SCHEMA = `CREATE TABLE students(id INTEGER PRIMARY KEY, name TEXT, grade INTEGER);`;
const DEFAULT_SEED = `INSERT INTO students(name, grade) VALUES ('Ava', 90), ('Liam', 75), ('Noah', 82);`;

export function App() {
  const [assignment, setAssignment] = useState("List students with grade above 80.");
  const [schemaSql, setSchemaSql] = useState(DEFAULT_SCHEMA);
  const [seedSql, setSeedSql] = useState(DEFAULT_SEED);
  const [learnerSql, setLearnerSql] = useState("SELECT name FROM students WHERE grade > 80;");
  const [question, setQuestion] = useState("Can you explain WHERE vs HAVING with examples?");
  const [feedback, setFeedback] = useState<TutorResponse | null>(null);
  const [result, setResult] = useState<SandboxResponse | null>(null);
  const [mastery, setMastery] = useState<Record<string, number>>({});
  const [busy, setBusy] = useState(false);
  const [sandboxError, setSandboxError] = useState<string | null>(null);
  const [tutorError, setTutorError] = useState<string | null>(null);
  const [apiOnline, setApiOnline] = useState<boolean>(false);
  const [sessionId] = useState(`session-${Date.now()}`);
  const [chatHistory, setChatHistory] = useState<string[]>([]);

  const refreshMastery = async () => {
    const m = await getMastery();
    setMastery(m);
  };

  useEffect(() => {
    const ping = async () => {
      try {
        const ok = await getHealth();
        setApiOnline(ok);
        if (ok) {
          setTutorError(null);
          setSandboxError(null);
        }
      } catch {
        setApiOnline(false);
      }
    };
    ping();
    const timer = setInterval(ping, 5000);
    return () => clearInterval(timer);
  }, []);

  const onRun = async () => {
    setBusy(true);
    setSandboxError(null);
    try {
      const r = await runSandbox(schemaSql, seedSql, learnerSql);
      setResult(r);
      await refreshMastery();
    } catch (err) {
      setSandboxError(err instanceof Error ? err.message : "Sandbox request failed");
    } finally {
      setBusy(false);
    }
  };

  const onAsk = async () => {
    setBusy(true);
    setTutorError(null);
    const debugIntent = /\bdebug|error|fix|wrong|mistake|not working\b/i.test(question);
    try {
      const r = await askTutor({
        question,
        session_id: sessionId,
        assignment_context: assignment,
        schema_sql: schemaSql,
        seed_sql: seedSql,
        learner_sql: learnerSql,
        execution_error: debugIntent ? (result?.error ?? null) : null
      });
      setFeedback(r);
      if (r.corrected_sql && r.corrected_sql !== "-- Write your SQL query here") {
        setLearnerSql(r.corrected_sql);
      }
      await refreshMastery();
      const history = await getHistory(sessionId);
      setChatHistory(history);
    } catch (err) {
      setTutorError(err instanceof Error ? err.message : "Tutor request failed");
    } finally {
      setBusy(false);
    }
  };

  const onUseAndRun = async (sql: string) => {
    setLearnerSql(sql);
    setBusy(true);
    setSandboxError(null);
    try {
      const r = await runSandbox(schemaSql, seedSql, sql);
      setResult(r);
      await refreshMastery();
    } catch (err) {
      setSandboxError(err instanceof Error ? err.message : "Sandbox request failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="layout">
      <h1>SQL Tutor</h1>
      <p>Learn SQL via conversation, sandbox execution, and adaptive feedback.</p>
      <p><strong>API:</strong> {apiOnline ? "Online" : "Offline (start backend on port 8000)"}</p>
      {busy && <p>Working...</p>}
      <div className="grid">
        <AssignmentPanel
          assignment={assignment}
          setAssignment={setAssignment}
          schemaSql={schemaSql}
          setSchemaSql={setSchemaSql}
          seedSql={seedSql}
          setSeedSql={setSeedSql}
          learnerSql={learnerSql}
          setLearnerSql={setLearnerSql}
        />
        <SandboxPage result={result} onRun={onRun} disabled={busy || !apiOnline} error={sandboxError} />
        <ChatTutorPage
          question={question}
          setQuestion={setQuestion}
          onAsk={onAsk}
          disabled={busy || !apiOnline}
          history={chatHistory}
        />
        <FeedbackPanel feedback={feedback} error={tutorError} onUseAndRun={onUseAndRun} />
        <ProgressFocusCard mastery={mastery} />
      </div>
    </main>
  );
}
