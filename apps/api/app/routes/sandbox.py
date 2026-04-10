from fastapi import APIRouter

from app.models.schemas import SandboxRunRequest, SandboxRunResponse
from app.services.sql_analyzer import analyze_error, infer_concepts
from app.services.sql_executor import execute_in_sandbox


def get_sandbox_router(update_mastery_fn):
    router = APIRouter(prefix="/sandbox", tags=["sandbox"])

    @router.post("/run", response_model=SandboxRunResponse)
    def run_sql(payload: SandboxRunRequest) -> SandboxRunResponse:
        concepts = infer_concepts(payload.query_sql)
        try:
            columns, rows = execute_in_sandbox(payload.schema_sql, payload.seed_sql, payload.query_sql)
            update_mastery_fn(concepts, success=True, used_hint=False)
            return SandboxRunResponse(ok=True, columns=columns, rows=rows, error=None, analysis=[])
        except Exception as ex:
            error_text = str(ex)
            hints = analyze_error(error_text)
            update_mastery_fn(concepts, success=False, used_hint=True)
            return SandboxRunResponse(ok=False, columns=[], rows=[], error=error_text, analysis=hints)

    return router
