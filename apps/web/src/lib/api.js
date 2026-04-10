const API_BASE = "http://localhost:8000";
async function parseError(res, fallback) {
    try {
        const body = await res.json();
        const msg = typeof body?.detail === "string" ? body.detail : fallback;
        return new Error(msg);
    }
    catch {
        return new Error(fallback);
    }
}
export async function runSandbox(schemaSql, seedSql, querySql) {
    const res = await fetch(`${API_BASE}/sandbox/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ schema_sql: schemaSql, seed_sql: seedSql, query_sql: querySql })
    });
    if (!res.ok)
        throw await parseError(res, "Sandbox request failed");
    return res.json();
}
export async function askTutor(payload) {
    const res = await fetch(`${API_BASE}/chat/tutor`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });
    if (!res.ok)
        throw await parseError(res, "Tutor request failed");
    return res.json();
}
export async function getMastery() {
    const res = await fetch(`${API_BASE}/chat/mastery`);
    if (!res.ok)
        throw await parseError(res, "Mastery request failed");
    return res.json();
}
export async function getHealth() {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
}
export async function getHistory(sessionId) {
    const res = await fetch(`${API_BASE}/chat/history/${encodeURIComponent(sessionId)}`);
    if (!res.ok)
        throw await parseError(res, "History request failed");
    return res.json();
}
