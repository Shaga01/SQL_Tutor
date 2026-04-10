from app.models.schemas import TutorRequest, TutorResponse
from app.services.explanation_engine import build_structured_explanation
from app.services.model_router import generate_tutor_draft, repair_ollama_after_sandbox_error
from app.services.sql_analyzer import analyze_error, infer_concepts
from app.services.sql_executor import execute_in_sandbox
from typing import Dict, List, Optional


class TutorOrchestrator:
    def build_response(
        self,
        req: TutorRequest,
        history: Optional[List[str]] = None,
        weakness: Optional[Dict[str, str]] = None,
        weakest: Optional[List[str]] = None,
    ) -> TutorResponse:
        concepts = infer_concepts(f"{req.question}\n{req.learner_sql}")
        hints = analyze_error(req.execution_error)
        draft = generate_tutor_draft(
            req.question,
            req.learner_sql,
            req.execution_error,
            req.schema_sql,
            req.assignment_context,
        )

        if req.assignment_context.strip():
            draft.why = f"{draft.why} Guidance is grounded in your assignment context."
        if history:
            draft.why = f"{draft.why} I am also using your previous questions in this session."
            if len(history) >= 2:
                draft.follow_up_questions.append("Do you want to continue from the last error pattern or switch topics?")

        # Personalization: acknowledge repeated confusion and simplify.
        if weakness:
            hard = [c for c in concepts if weakness.get(c) in {"high", "medium"}]
            if hard:
                draft.why = (
                    f"{draft.why} Noticed you’ve been revisiting {', '.join(hard)} — "
                    "I’ll explain it more simply and step-by-step."
                )
                draft.follow_up_questions = (draft.follow_up_questions or []) + [
                    f"Want a tiny practice query just for {hard[0]}?"
                ]
        if weakest:
            draft.follow_up_questions = (draft.follow_up_questions or []) + [
                f"Your current weakest concepts are: {', '.join(weakest)}. Want a short drill on one of them?"
            ]

        # Accuracy guard: validate candidate SQL in sandbox when schema exists.
        if req.schema_sql.strip() and draft.corrected_sql.strip().lower().startswith("select"):
            try:
                execute_in_sandbox(req.schema_sql, req.seed_sql, draft.corrected_sql)
            except Exception as ex:
                err_text = str(ex)
                draft.confidence = min(draft.confidence, 0.55)
                hints.append("The corrected SQL still fails on your schema. Start from a smaller query and build up.")
                repaired = repair_ollama_after_sandbox_error(
                    req.question,
                    req.learner_sql,
                    req.schema_sql,
                    req.seed_sql,
                    req.assignment_context,
                    draft.corrected_sql,
                    err_text,
                )
                if repaired is not None:
                    try:
                        execute_in_sandbox(req.schema_sql, req.seed_sql, repaired.corrected_sql)
                        draft = repaired
                        draft.why = f"{draft.why} (Repaired after sandbox validation.)"
                        hints = [h for h in hints if "still fails" not in h]
                    except Exception:
                        pass

        response = build_structured_explanation(
            intent=draft.intent,
            confidence=draft.confidence,
            diagnosis=draft.diagnosis,
            why=draft.why,
            corrected_sql=draft.corrected_sql,
            concepts=concepts,
            error_hints=hints,
            follow_up_questions=draft.follow_up_questions,
        )
        response.rubric_scores = self._score_assignment(req, response)
        response.overall_score = round(sum(response.rubric_scores.values()) / max(len(response.rubric_scores), 1))
        return response

    def _score_assignment(self, req: TutorRequest, response: TutorResponse) -> dict[str, int]:
        syntax = 90 if req.execution_error is None else 45
        schema_alignment = 80 if req.schema_sql.strip() else 60
        concept_use = min(95, 60 + (len(response.concepts) * 8))
        explanation = min(95, 55 + (len(response.steps) * 6))
        return {
            "syntax_and_execution": syntax,
            "schema_alignment": schema_alignment,
            "concept_coverage": concept_use,
            "reasoning_quality": explanation,
        }
