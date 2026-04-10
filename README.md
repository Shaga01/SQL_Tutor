# SQL Tutor Capstone

Local-first, free SQL tutoring platform with:
- conversational tutoring,
- assignment-aware SQL debugging,
- SQL sandbox execution,
- adaptive concept mastery.

## Monorepo Structure

- `apps/web`: React + TypeScript frontend
- `apps/api`: FastAPI backend
- `packages/shared`: shared docs/types
- `data`: schemas and misconception rules
- `eval`: evaluation harness

## Quick Start

### 1) Backend

```bash
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2) Frontend

```bash
cd apps/web
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`, backend at `http://localhost:8000`.

## Notes

- **Default for quality:** use Ollama with a coding-oriented model. Rule-based mode is deterministic but limited.
- Install [Ollama](https://ollama.com), then pull a model (examples):

  ```bash
  ollama pull qwen2.5-coder:7b
  # or for better quality if your machine can handle it:
  # ollama pull qwen2.5-coder:14b
  # ollama pull deepseek-coder-v2:16b
  ```

- Set environment variables before starting the API (see `/.env.example`):

  - `MODEL_MODE=ollama` — tutor uses the local model (recommended).
  - `OLLAMA_MODEL=qwen2.5-coder:7b` — must match `ollama pull` name.
  - `OLLAMA_HOST=http://localhost:11434` — Ollama base URL.
  - `OLLAMA_TIMEOUT=120` — larger models may need more time.

- The API uses Ollama’s **JSON mode** (`format: json`) plus a stricter prompt (schema-only tables/columns, SQLite-only SQL). If generated SQL still fails, a **repair pass** asks the model again with the engine error.

- If Ollama is down or unreachable, `MODEL_MODE=hybrid` falls back to rule-based logic so the app still runs.
