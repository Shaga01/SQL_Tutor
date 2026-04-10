from app.models.schemas import TutorResponse


def build_structured_explanation(
    intent: str,
    confidence: float,
    diagnosis: str,
    why: str,
    corrected_sql: str,
    concepts: list[str],
    error_hints: list[str],
    follow_up_questions: list[str],
) -> TutorResponse:
    if intent == "learn_concept":
        steps = [
            "Start from the SQL concept definition in plain language.",
            "Map the concept to your assignment schema and expected output.",
            "Create one simple example query and one edge-case query.",
            "Run both in sandbox and compare results.",
        ]
    elif intent == "debug_query":
        steps = [
            "Read the exact SQL error and locate the failing token or clause.",
            "Validate table and column names against your schema.",
            "Fix one issue at a time and rerun in sandbox.",
            "Confirm final output matches assignment requirements.",
        ]
    else:
        steps = [
            "Read the assignment and identify required columns and filters.",
            "Validate table/column names against your schema.",
            "Build query incrementally and test each clause in sandbox.",
            "Compare result rows to the expected output shape.",
        ]
    if error_hints:
        steps.extend(error_hints[:2])

    checklist = [
        "Column names are valid.",
        "JOIN conditions (if any) match keys correctly.",
        "Aggregates have correct GROUP BY usage.",
        "Output columns match assignment requirements.",
    ]
    return TutorResponse(
        diagnosis=diagnosis,
        why=why,
        steps=steps,
        corrected_sql=corrected_sql,
        validation_checklist=checklist,
        concepts=concepts,
        intent=intent,
        confidence=confidence,
        follow_up_questions=follow_up_questions,
    )
