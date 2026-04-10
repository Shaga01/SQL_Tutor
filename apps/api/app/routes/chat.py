from fastapi import APIRouter

from app.models.schemas import TutorRequest, TutorResponse
from app.services.tutor_orchestrator import TutorOrchestrator
from app.services.sql_analyzer import infer_concepts
import re


def get_chat_router(mastery_engine):
    router = APIRouter(prefix="/chat", tags=["chat"])
    orchestrator = TutorOrchestrator()
    session_history: dict[str, list[str]] = {}

    @router.post("/tutor", response_model=TutorResponse)
    def tutor(payload: TutorRequest) -> TutorResponse:
        history = session_history.get(payload.session_id, [])
        concepts = infer_concepts(f"{payload.question}\n{payload.learner_sql}")
        mastery_engine.record_question(concepts)
        confusion_signal = bool(re.search(r"\b(confus|again|still|dont understand|don't understand)\b", payload.question.lower()))
        weakness_map = {c: mastery_engine.weakness_level(c) for c in concepts}
        if confusion_signal:
            for c in concepts:
                weakness_map[c] = "high"
        response = orchestrator.build_response(
            payload,
            history=history,
            weakness=weakness_map,
            weakest=mastery_engine.weakest(3),
        )
        success = (payload.execution_error is None) and (not confusion_signal)
        mastery_engine.update_from_event(response.concepts, success=success, used_hint=True)
        updated = history + [f"Q: {payload.question}", f"A: {response.diagnosis}"]
        session_history[payload.session_id] = updated[-12:]
        return response

    @router.get("/mastery")
    def mastery() -> dict[str, float]:
        return mastery_engine.snapshot()

    @router.get("/history/{session_id}")
    def history(session_id: str) -> list[str]:
        return session_history.get(session_id, [])

    return router
