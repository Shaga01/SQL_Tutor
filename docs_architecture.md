# SQL Tutor Architecture Notes

- Frontend uses React pages for assignment input, sandbox execution, chat tutoring, and mastery focus.
- Backend uses FastAPI routes:
  - `/sandbox/run` executes learner SQL on in-memory SQLite.
  - `/chat/tutor` returns structured diagnosis and fix guidance.
  - `/chat/mastery` returns concept mastery snapshot.
- Mastery is updated from sandbox and tutoring interactions.
- Tutor output is deterministic JSON-structured to reduce hallucinations.
