import sqlite3
import re
from typing import Any

READ_ONLY_DENY = {"drop", "alter", "attach", "detach", "pragma", "vacuum"}


def _validate_safe_sql(sql_text: str) -> None:
    statements = [s.strip() for s in re.split(r";\s*", sql_text or "") if s.strip()]
    for stmt in statements:
        first = stmt.split(None, 1)[0] if stmt.split() else ""
        key = first.lower()
        if key in READ_ONLY_DENY:
            raise ValueError(f"Statement '{key.upper()}' is not allowed in sandbox.")


def execute_in_sandbox(schema_sql: str, seed_sql: str, query_sql: str) -> tuple[list[str], list[dict[str, Any]]]:
    _validate_safe_sql(schema_sql)
    _validate_safe_sql(seed_sql)
    _validate_safe_sql(query_sql)

    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    try:
        if schema_sql.strip():
            con.executescript(schema_sql)
        if seed_sql.strip():
            con.executescript(seed_sql)

        cur = con.execute(query_sql)
        rows = [dict(r) for r in cur.fetchall()]
        columns = [c[0] for c in (cur.description or [])]
        if len(rows) > 200:
            rows = rows[:200]
        return columns, rows
    finally:
        con.close()
