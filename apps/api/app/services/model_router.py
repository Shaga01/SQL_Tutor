from dataclasses import dataclass, field
from typing import Optional
import re
import os
import json
import urllib.request
import urllib.error


@dataclass
class ModelDraft:
    intent: str
    confidence: float
    diagnosis: str
    why: str
    corrected_sql: str
    follow_up_questions: list[str]
    source: str = "rules"  # "ollama" | "rules"


def _extract_first_table(schema_sql: str) -> tuple[str, list[str]]:
    table_match = re.search(
        r"create\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*?)\)\s*;",
        schema_sql,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not table_match:
        return "table_name", []
    table = table_match.group(1)
    body = table_match.group(2)
    cols: list[str] = []
    for line in body.split(","):
        tokens = line.strip().split()
        if tokens:
            col = tokens[0].strip().strip('"').strip("'")
            if col.lower() not in {"primary", "foreign", "constraint"}:
                cols.append(col)
    return table, cols


def _schema_digest(schema_sql: str) -> str:
    """Short human-readable summary of tables/columns for the model prompt."""
    if not (schema_sql or "").strip():
        return "(no schema provided)"
    tables = re.findall(
        r"create\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*?)\)\s*;",
        schema_sql,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not tables:
        return schema_sql.strip()[:4000]
    lines: list[str] = []
    for name, body in tables:
        cols: list[str] = []
        for part in body.split(","):
            t = part.strip().split()
            if t:
                c = t[0].strip().strip('"').strip("'")
                if c.lower() not in {"primary", "foreign", "constraint", "unique"}:
                    cols.append(c)
        lines.append(f"- Table `{name}`: columns {', '.join(cols) if cols else '(parse columns from schema)'}")
    return "\n".join(lines)


def _extract_json_block(text: str) -> dict:
    if not text:
        return {}
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        return {}
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return {}


def _sanitize_sql(sql: str) -> str:
    cleaned = re.sub(r"--.*?$", "", sql or "", flags=re.MULTILINE).strip()
    return cleaned if cleaned.endswith(";") else f"{cleaned};" if cleaned else ""


def _infer_where_clause(assignment_context: str, columns: list[str]) -> str:
    context = (assignment_context or "").lower()
    number_match = re.search(r"(\d+)", context)
    has_above = bool(re.search(r"\babove\b|\bgreater than\b|\bmore than\b|>\s*\d+", context))
    has_below = bool(re.search(r"\bbelow\b|\bless than\b|<\s*\d+", context))
    if not number_match:
        return ""

    value = number_match.group(1)
    preferred_cols = ["grade", "score", "marks", "age", "salary", "amount"]
    target_col = next((c for c in columns if c.lower() in preferred_cols), columns[0] if columns else "")
    if not target_col:
        return ""
    if has_above:
        return f" WHERE {target_col} > {value}"
    if has_below:
        return f" WHERE {target_col} < {value}"
    return ""


def _infer_goal_sql(question: str, table_name: str, columns: list[str]) -> str:
    q = (question or "").lower()
    if table_name == "table_name" or not columns:
        return ""

    numeric_priority = ["grade", "score", "marks", "amount", "salary", "age"]
    numeric_col = next((c for c in columns if c.lower() in numeric_priority), columns[-1])
    name_col = next((c for c in columns if c.lower() in {"name", "student_name", "full_name"}), None)

    asks_highest = bool(re.search(r"\b(highest|max|maximum|top)\b", q))
    asks_lowest = bool(re.search(r"\b(lowest|min|minimum|bottom)\b", q))
    asks_all = bool(re.search(r"\b(all|list|show)\b", q))

    if asks_highest:
        if name_col:
            return f"SELECT {name_col}, {numeric_col} FROM {table_name} ORDER BY {numeric_col} DESC LIMIT 1;"
        return f"SELECT MAX({numeric_col}) AS max_{numeric_col} FROM {table_name};"
    if asks_lowest:
        if name_col:
            return f"SELECT {name_col}, {numeric_col} FROM {table_name} ORDER BY {numeric_col} ASC LIMIT 1;"
        return f"SELECT MIN({numeric_col}) AS min_{numeric_col} FROM {table_name};"
    if asks_all:
        return f"SELECT * FROM {table_name};"
    return ""


def _goal_alignment_issue(question: str, sql: str) -> str:
    """
    Detect likely mismatch between explicit user goal and generated SQL.
    This does not rewrite SQL directly; it triggers a model self-repair step.
    """
    q = (question or "").lower()
    s = (sql or "").lower()
    if not s.strip().startswith("select"):
        return ""

    asks_highest = bool(re.search(r"\b(highest|max|maximum|top)\b", q))
    asks_lowest = bool(re.search(r"\b(lowest|min|minimum|bottom)\b", q))

    if asks_highest:
        has_extreme_pattern = (
            (" order by " in s and " desc" in s and " limit 1" in s)
            or ("max(" in s)
        )
        has_threshold_filter = bool(re.search(r"\bwhere\b[\s\S]*?(>=|>|<=|<)\s*\d+", s))
        if has_threshold_filter:
            return "Query uses threshold filtering for a highest/max question."
        if not has_extreme_pattern:
            return "Query does not implement highest/max logic."

    if asks_lowest:
        has_extreme_pattern = (
            (" order by " in s and " asc" in s and " limit 1" in s)
            or ("min(" in s)
        )
        has_threshold_filter = bool(re.search(r"\bwhere\b[\s\S]*?(>=|>|<=|<)\s*\d+", s))
        if has_threshold_filter:
            return "Query uses threshold filtering for a lowest/min question."
        if not has_extreme_pattern:
            return "Query does not implement lowest/min logic."

    return ""


def _ollama_timeout() -> int:
    try:
        return max(15, int(os.getenv("OLLAMA_TIMEOUT", "90")))
    except ValueError:
        return 90


def _ollama_post(url: str, body: dict) -> Optional[dict]:
    timeout = _ollama_timeout()
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None


def _parse_ollama_response_payload(payload: Optional[dict]) -> dict:
    if not payload:
        return {}
    # /api/chat
    msg = payload.get("message") or {}
    if isinstance(msg, dict) and msg.get("content"):
        data = _extract_json_block(str(msg["content"]))
        if data:
            return data
    # /api/generate
    raw = payload.get("response", "")
    return _extract_json_block(str(raw))


def _draft_from_json(data: dict) -> Optional[ModelDraft]:
    if not isinstance(data, dict):
        return None

    intent = data.get("intent", "improve_query")
    if intent not in {"learn_concept", "debug_query", "generate_query", "explain_result", "improve_query"}:
        intent = "improve_query"

    corrected_sql = _sanitize_sql(str(data.get("corrected_sql", "")).strip())
    if not corrected_sql:
        corrected_sql = "-- Model could not draft SQL."
    follow = data.get("follow_up_questions", [])
    if not isinstance(follow, list):
        follow = []

    try:
        confidence = float(data.get("confidence", 0.72))
    except (TypeError, ValueError):
        confidence = 0.72
    confidence = max(0.35, min(0.98, confidence))

    return ModelDraft(
        intent=intent,
        confidence=confidence,
        diagnosis=str(data.get("diagnosis", "Generated model-based feedback.")),
        why=str(data.get("why", "Response generated from question, schema, and assignment context.")),
        corrected_sql=corrected_sql,
        follow_up_questions=[str(x) for x in follow][:4],
        source="ollama",
    )


def _build_tutor_prompt(
    question: str,
    learner_sql: str,
    execution_error: Optional[str],
    schema_sql: str,
    assignment_context: str,
    repair_context: Optional[str] = None,
) -> str:
    digest = _schema_digest(schema_sql)
    repair = f"\n\nREPAIR TASK: Previous SQL failed. Fix it.\n{repair_context}\n" if repair_context else ""

    return f"""You are an expert SQLite tutor. Answer ONLY with a single JSON object (no markdown, no code fences).

Required JSON keys exactly:
"intent", "confidence", "diagnosis", "why", "corrected_sql", "follow_up_questions"

intent: one of learn_concept, debug_query, generate_query, explain_result, improve_query
confidence: number 0.35-0.98 (lower if guessing)
diagnosis: one short sentence
why: 2-4 sentences; teach, do not hand-wave
corrected_sql: ONE valid SQLite statement when SQL is needed. Use ONLY tables/columns from the schema digest. SELECT-only for student queries unless the question explicitly needs INSERT/UPDATE (rare). End with semicolon. No comments inside SQL.
follow_up_questions: array of 0-3 short strings

Rules:
- Use ONLY identifiers that exist in the schema below. Never invent table or column names.
- If the question is conceptual, explain clearly and put a small illustrative SQL in corrected_sql using real table/column names.
- If execution_error is set, debug the learner SQL against the schema.
- If assignment_context conflicts with the question, prefer the user's explicit question.
- If you cannot satisfy the request with the given schema, say so in why, set confidence <= 0.5, and put a minimal valid query or "-- cannot generate without more schema" in corrected_sql.

Schema digest:
{digest}

Full schema SQL (authoritative):
{schema_sql[:8000]}

Assignment context:
{assignment_context}

Learner SQL:
{learner_sql}

Sandbox / engine error (if any):
{execution_error or "(none)"}

User question:
{question}
{repair}"""


def _call_ollama(
    question: str,
    learner_sql: str,
    execution_error: Optional[str],
    schema_sql: str,
    assignment_context: str,
    repair_context: Optional[str] = None,
) -> Optional[ModelDraft]:
    model_mode = os.getenv("MODEL_MODE", "rule_based").lower()
    if model_mode not in {"ollama", "hybrid"}:
        return None

    model_name = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b")
    base = os.getenv("OLLAMA_HOST", "").strip()
    if not base:
        legacy = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
        base = re.sub(r"/api/(generate|chat)\s*$", "", legacy).rstrip("/") or "http://localhost:11434"
    base = base.rstrip("/")
    use_chat = os.getenv("OLLAMA_USE_CHAT", "1").lower() in {"1", "true", "yes"}

    prompt = _build_tutor_prompt(
        question, learner_sql, execution_error, schema_sql, assignment_context, repair_context
    )

    temp = float(os.getenv("OLLAMA_TEMPERATURE", "0.15"))

    chat_url = f"{base}/api/chat"
    gen_url = f"{base}/api/generate"

    common_opts = {"temperature": temp, "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "2048"))}

    payload_chat = {
        "model": model_name,
        "messages": [
            {
                "role": "system",
                "content": "You output only valid JSON. You are precise about SQL and schemas.",
            },
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "format": "json",
        "options": common_opts,
    }

    payload_gen = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": common_opts,
    }

    payload = payload_chat if use_chat else payload_gen
    url = chat_url if use_chat else gen_url

    payload_out = _ollama_post(url, payload)
    data = _parse_ollama_response_payload(payload_out)
    draft = _draft_from_json(data)
    if draft is not None:
        return draft

    # Fallback: other endpoint if primary failed to parse
    alt_url = gen_url if use_chat else chat_url
    alt_payload = payload_gen if use_chat else payload_chat
    payload_out2 = _ollama_post(alt_url, alt_payload)
    data2 = _parse_ollama_response_payload(payload_out2)
    return _draft_from_json(data2)


def repair_ollama_after_sandbox_error(
    question: str,
    learner_sql: str,
    schema_sql: str,
    seed_sql: str,
    assignment_context: str,
    failed_sql: str,
    sandbox_error: str,
) -> Optional[ModelDraft]:
    """Second pass: model must fix SQL using engine error."""
    model_mode = os.getenv("MODEL_MODE", "rule_based").lower()
    if model_mode not in {"ollama", "hybrid"}:
        return None

    repair_context = (
        f"Failed SQL:\n{failed_sql}\n\nSQLite error:\n{sandbox_error}\n\n"
        f"Seed SQL (data may matter):\n{(seed_sql or '')[:4000]}"
    )
    return _call_ollama(
        question,
        learner_sql,
        execution_error=sandbox_error,
        schema_sql=schema_sql,
        assignment_context=assignment_context,
        repair_context=repair_context,
    )


def generate_tutor_draft(
    question: str,
    learner_sql: str,
    execution_error: Optional[str],
    schema_sql: str,
    assignment_context: str,
) -> ModelDraft:
    table_name, columns = _extract_first_table(schema_sql)
    model_draft = _call_ollama(question, learner_sql, execution_error, schema_sql, assignment_context)
    if model_draft is not None:
        issue = _goal_alignment_issue(question, model_draft.corrected_sql)
        if issue:
            repaired = _call_ollama(
                question,
                learner_sql,
                execution_error,
                schema_sql,
                assignment_context,
                repair_context=(
                    f"Goal alignment issue: {issue}\n"
                    f"Previous SQL:\n{model_draft.corrected_sql}\n"
                    "Rewrite SQL to match the question intent exactly."
                ),
            )
            if repaired is not None and not _goal_alignment_issue(question, repaired.corrected_sql):
                return repaired
            model_draft.confidence = min(model_draft.confidence, 0.55)
            model_draft.why = (
                f"{model_draft.why} The answer may be partially misaligned with your exact goal; "
                "please verify before running."
            )
        return model_draft

    q = (question or "").strip().lower()
    sql = (learner_sql or "").strip()
    corrected_sql = sql if sql else "-- Write your SQL query here"
    followups: list[str] = []
    concept_words = ["group by", "having", "join", "left join", "right join", "inner join", "subquery", "cte", "window", "aggregate", "count(", "sum(", "avg(", "min(", "max("]
    confusion_words = ["confused", "still", "again", "dont understand", "don't understand", "help me understand"]
    mentions_concept = any(w in q for w in concept_words)
    sounds_confused = any(w in q for w in confusion_words)

    # Intent detection
    if execution_error or re.search(r"\bdebug|error|fix|wrong|mistake|why not working\b", q):
        intent = "debug_query"
    elif re.search(r"\bwrite sql|write query|generate sql|how do i query|create query\b", q):
        intent = "generate_query"
    elif re.search(r"\bexplain|difference|what is|when to use\b", q) or mentions_concept or sounds_confused:
        intent = "learn_concept"
    else:
        intent = "improve_query"

    diagnosis = "Your query can be improved."
    why = "I am using your assignment, SQL text, and error patterns to guide the feedback."
    confidence = 0.7

    if intent == "learn_concept":
        diagnosis = "Concept-focused tutoring mode."
        why = "I will explain the idea first, then connect it to your SQL."
        followups = [
            "Want a beginner explanation or an advanced one with edge cases?",
            "Do you want a mini practice question after this explanation?",
        ]

    if sql and "having" in q and "group by" not in corrected_sql.lower():
        diagnosis = "Potential HAVING/GROUP BY mismatch."
        why = "HAVING usually filters grouped rows after GROUP BY."
        confidence = 0.82

    if execution_error:
        diagnosis = "Execution failed in sandbox."
        why = f"The SQL engine returned: {execution_error}"
        confidence = 0.88
        followups = [
            "Do you want me to produce a minimal fixed query first?",
            "Should we verify table/column names together before rewriting?",
        ]
        err = execution_error.lower()
        if "no such column" in err and columns:
            corrected_sql = f"SELECT {', '.join(columns[:3])} FROM {table_name};"
            diagnosis = "Column reference mismatch."
            why = f"{why} I replaced unknown columns with columns found in your schema."
        elif "no such table" in err and table_name != "table_name":
            corrected_sql = re.sub(
                r"\bfrom\s+[a-zA-Z_][a-zA-Z0-9_]*", f"FROM {table_name}", corrected_sql, flags=re.IGNORECASE
            )
            diagnosis = "Table reference mismatch."
            why = f"{why} I aligned the query to the table defined in your schema."

    asks_all_rows = bool(re.search(r"\ball students\b|\blist all\b|\bshow all\b|\ball rows\b", q))

    if intent == "generate_query":
        if table_name != "table_name":
            goal_sql = _infer_goal_sql(question, table_name, columns)
            if goal_sql:
                corrected_sql = goal_sql
                diagnosis = "Generated SQL from explicit question goal."
                why = f"{why} I prioritized your direct request in the latest question."
                confidence = 0.9
            elif asks_all_rows:
                corrected_sql = f"SELECT * FROM {table_name};"
                diagnosis = "Generated SQL for full list request."
                why = f"{why} You asked for all rows, so the query returns all records from `{table_name}`."
                confidence = 0.9
            elif columns:
                corrected_sql = f"SELECT {', '.join(columns[:3])} FROM {table_name};"
                diagnosis = "Generated SQL from schema."
                why = f"{why} I generated a runnable baseline query using your assignment schema."
                confidence = 0.85
        else:
            corrected_sql = "-- Provide table schema and requirement for a concrete query."
            confidence = max(confidence - 0.15, 0.45)
    elif not sql and intent == "learn_concept":
        if columns:
            corrected_sql = f"SELECT {', '.join(columns[:2])} FROM {table_name};"
            why = f"{why} Starting from your schema, here is a minimal base query."
        else:
            corrected_sql = "-- Provide table schema and requirement for a concrete query."
            confidence = max(confidence - 0.15, 0.45)

    if (
        assignment_context.strip()
        and intent in {"generate_query", "improve_query"}
        and not asks_all_rows
        and not _infer_goal_sql(question, table_name, columns)
        and "where" not in corrected_sql.lower()
        and corrected_sql.startswith("SELECT")
    ):
        inferred_where = _infer_where_clause(assignment_context, columns)
        if inferred_where:
            corrected_sql = corrected_sql.rstrip(";") + inferred_where + ";"

    if corrected_sql.startswith("SELECT"):
        corrected_sql = _sanitize_sql(corrected_sql)

    return ModelDraft(
        intent=intent,
        confidence=confidence,
        diagnosis=diagnosis,
        why=why,
        corrected_sql=corrected_sql,
        follow_up_questions=followups,
        source="rules",
    )
