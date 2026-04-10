export type TutorResponse = {
  diagnosis: string;
  why: string;
  steps: string[];
  corrected_sql: string;
  validation_checklist: string[];
  concepts: string[];
  intent: string;
  confidence: number;
  follow_up_questions: string[];
  rubric_scores: Record<string, number>;
  overall_score: number;
};

export type SandboxResponse = {
  ok: boolean;
  columns: string[];
  rows: Array<Record<string, unknown>>;
  error: string | null;
  analysis: string[];
};

const API_BASE = "http://localhost:8000";

async function parseError(res: Response, fallback: string): Promise<Error> {
  try {
    const body = await res.json();
    const msg = typeof body?.detail === "string" ? body.detail : fallback;
    return new Error(msg);
  } catch {
    return new Error(fallback);
  }
}

export async function runSandbox(schemaSql: string, seedSql: string, querySql: string): Promise<SandboxResponse> {
  const res = await fetch(`${API_BASE}/sandbox/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ schema_sql: schemaSql, seed_sql: seedSql, query_sql: querySql })
  });
  if (!res.ok) throw await parseError(res, "Sandbox request failed");
  return res.json();
}

export async function askTutor(payload: {
  question: string;
  session_id?: string;
  assignment_context?: string;
  schema_sql?: string;
  seed_sql?: string;
  learner_sql?: string;
  execution_error?: string | null;
}): Promise<TutorResponse> {
  const res = await fetch(`${API_BASE}/chat/tutor`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw await parseError(res, "Tutor request failed");
  return res.json();
}

export async function getMastery(): Promise<Record<string, number>> {
  const res = await fetch(`${API_BASE}/chat/mastery`);
  if (!res.ok) throw await parseError(res, "Mastery request failed");
  return res.json();
}

export async function getHealth(): Promise<boolean> {
  const res = await fetch(`${API_BASE}/health`);
  return res.ok;
}

export async function getHistory(sessionId: string): Promise<string[]> {
  const res = await fetch(`${API_BASE}/chat/history/${encodeURIComponent(sessionId)}`);
  if (!res.ok) throw await parseError(res, "History request failed");
  return res.json();
}
