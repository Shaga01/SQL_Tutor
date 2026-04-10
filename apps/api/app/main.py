from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat import get_chat_router
from app.routes.sandbox import get_sandbox_router
from app.services.mastery_engine import MasteryEngine

app = FastAPI(title="SQL Tutor API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

mastery_engine = MasteryEngine()

app.include_router(get_chat_router(mastery_engine))
app.include_router(get_sandbox_router(mastery_engine.update_from_event))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
