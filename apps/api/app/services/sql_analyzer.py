import re
from typing import Optional


CONCEPT_PATTERNS: dict[str, str] = {
    "join": r"\bjoin\b",
    "group_by": r"\bgroup\s+by\b",
    "having": r"\bhaving\b",
    "subquery": r"\(\s*select\b",
    "window": r"\bover\s*\(",
    "cte": r"\bwith\b",
    "set_ops": r"\bunion\b|\bintersect\b|\bexcept\b",
    "where": r"\bwhere\b",
}


def infer_concepts(sql_or_text: str) -> list[str]:
    lowered = (sql_or_text or "").lower()
    hits = [name for name, pattern in CONCEPT_PATTERNS.items() if re.search(pattern, lowered)]
    return hits if hits else ["select_basics"]


def analyze_error(error_text: Optional[str]) -> list[str]:
    if not error_text:
        return []
    e = error_text.lower()
    hints: list[str] = []
    if "syntax error" in e:
        hints.append("Check SQL syntax near the reported token.")
    if "no such table" in e:
        hints.append("A referenced table does not exist in the sandbox schema.")
    if "no such column" in e:
        hints.append("A referenced column name is incorrect or ambiguous.")
    if "aggregate" in e or "group by" in e:
        hints.append("Aggregation may require GROUP BY or corrected aggregate usage.")
    if not hints:
        hints.append("Review aliases, joins, and selected columns carefully.")
    return hints
