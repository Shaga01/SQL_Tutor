from typing import Any, Optional

from pydantic import BaseModel, Field


class SandboxRunRequest(BaseModel):
    schema_sql: str = Field(default="")
    seed_sql: str = Field(default="")
    query_sql: str


class SandboxRunResponse(BaseModel):
    ok: bool
    columns: list[str]
    rows: list[dict[str, Any]]
    error: Optional[str]
    analysis: list[str]


class TutorRequest(BaseModel):
    question: str
    session_id: str = "default"
    assignment_context: str = ""
    schema_sql: str = ""
    seed_sql: str = ""
    learner_sql: str = ""
    execution_error: Optional[str] = None


class TutorResponse(BaseModel):
    diagnosis: str
    why: str
    steps: list[str]
    corrected_sql: str
    validation_checklist: list[str]
    concepts: list[str]
    intent: str = "learn_concept"
    confidence: float = 0.6
    follow_up_questions: list[str] = []
    rubric_scores: dict[str, int] = {}
    overall_score: int = 0
