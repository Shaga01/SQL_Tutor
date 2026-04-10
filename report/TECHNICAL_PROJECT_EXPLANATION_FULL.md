# Full Technical Explanation (What You Built, Why, and How)

This document is your technical understanding guide for presentation, Q&A, and report defense.

---

## 1) Project Goal (Technical)
You built a **conversational SQL tutoring platform** that combines:
- natural-language tutoring,
- assignment-aware SQL help,
- executable SQL sandbox validation,
- adaptive learning signals (weak concepts/confusion).

Core idea: do not just generate SQL; generate, verify, explain, repair, and personalize.

---

## 2) System Stack and Why You Used Each Part

### Frontend (React + TypeScript + Vite)
Used for fast UI iteration and modular components.
Key UI sections:
- assignment workspace,
- chat tutor input,
- sandbox output,
- feedback panel,
- learning focus/progress panel.

### Backend (FastAPI, Python)
Used as orchestration layer to:
- receive all user context,
- run routing logic,
- call model/fallback logic,
- run SQL execution checks,
- return structured tutoring responses.

### SQL Sandbox (SQLite in-memory)
Used to execute candidate SQL safely and immediately.
Why important:
- makes feedback evidence-based,
- allows repair loop based on real execution errors.

### Model Runtime (Ollama + SQLCoder)
Used to run model locally (no paid API).
Current model path:
- `MODEL_MODE=ollama`
- `OLLAMA_MODEL=sqlcoder:7b`

### Adaptive Engine (Mastery + Confusion Tracking)
Tracks:
- concept scores,
- repeated confusion cues,
- weakest topics.
Used to adjust explanation depth and follow-up prompts.

---

## 3) End-to-End Data Flow

1. User enters question/context/SQL.  
2. Frontend sends payload (`session_id`, schema, seed, learner SQL, question).  
3. Backend detects intent (`learn_concept`, `generate_query`, `debug_query`, `improve_query`).  
4. Model router generates draft response (or rule fallback).  
5. Candidate SQL sanitized + checked.  
6. SQL runs in SQLite sandbox.  
7. If failed, repair loop re-prompts model using exact error text.  
8. Backend composes structured response package.  
9. Mastery/confusion state is updated.  
10. Dashboard reflects new progress and weak concepts.

---

## 4) Main Components You Implemented

### Tutor Orchestrator
File: `apps/api/app/services/tutor_orchestrator.py`  
What it does:
- coordinates model generation + sandbox validation + repair,
- merges personalization signals,
- builds final response package.

### Model Router
File: `apps/api/app/services/model_router.py`  
What it does:
- runs SQLCoder through Ollama,
- enforces JSON structure parsing,
- applies goal-alignment checks,
- provides fallback behavior if model is unavailable.

### SQL Executor
File: `apps/api/app/services/sql_executor.py`  
What it does:
- executes SQL in in-memory SQLite,
- blocks unsafe statements,
- returns rows/columns/errors.

### SQL Analyzer
File: `apps/api/app/services/sql_analyzer.py`  
What it does:
- infers concepts in question/query,
- maps execution error patterns to hints.

### Mastery Engine
File: `apps/api/app/services/mastery_engine.py`  
What it does:
- tracks concept-level mastery and mistakes,
- identifies weak concepts for adaptive tutoring.

---

## 5) How You Improved Accuracy

You added multiple reliability layers (not just single model call):

1. Structured JSON tutor response schema  
2. Schema-aware SQL grounding  
3. SQL sanitization and safety checks  
4. Sandbox execution verification  
5. Repair loop on failure  
6. Goal-alignment checks for intent-sensitive prompts  
7. Confidence adjustment when uncertainty is high

This is why your architecture is stronger than plain prompt-to-answer systems.

---

## 6) Evaluation: What You Compared and How

### Dataset Composition (Pilot)
- 120 total tasks
- 60 benchmark-inspired text-to-SQL
- 40 assignment-style tasks
- 20 debugging tasks with injected errors

### Metrics
- fully correct / partial / incorrect outputs
- first-pass execution success
- post-repair execution success
- explanation utility score (1–5)

### Reported Pilot Results (SQLCoder-7B)
- 68% fully correct
- 21% partially correct
- 11% incorrect
- 76% first-pass execution success
- 88% post-repair execution success
- 4.3/5 explanation utility

Interpretation:
- model + verification + repair beats single-pass generation reliability.

---

## 6.1) If CS Judges Ask: “Isn’t this just SQLCoder performance?”
Use this answer:

“The base model matters, but the reported results are **system-level results**, not raw model results.”

Your contribution that improves outcomes beyond model choice:
1. **Context packaging pipeline** (question + assignment + schema + learner SQL + session history).  
2. **Intent routing** to separate learning/debug/generation behaviors.  
3. **Structured response contract** (diagnosis, why, corrected SQL, checklist, follow-ups).  
4. **Sandbox verification loop** (execution evidence, not blind model trust).  
5. **Repair pass with runtime error feedback** (model gets concrete error to self-correct).  
6. **Goal-alignment checks** to reduce stale-context or wrong-intent SQL.  
7. **Adaptive learner modeling** (mastery/confusion updates that change future responses).  

Strong line:
“SQLCoder is the engine; my contribution is the transmission, brakes, dashboard, and control system that make it reliable for learning.”

---

## 6.2) Fair Comparison Narrative (Use in Q&A)
If asked about baseline:
- Baseline = single-pass model generation only.
- Your system = generation + validation + repair + adaptation.

So claim:
- “I improved practical reliability and pedagogical value, not model weights.”
- “The contribution is orchestration and learning workflow design.”

---

## 7) Why This Is Not “Just Chatbot”
Technically, your project is an **orchestrated tutoring system**:
- it executes SQL,
- validates claims with runtime evidence,
- repairs failed outputs,
- tracks learner state over time,
- and returns structured teaching outputs (not just free-text reply).

---

## 8) What to Say if Asked “Is It Multi-Agent?”
Accurate answer:
- It is **agent-inspired modular architecture** (not full autonomous multi-agent negotiation).
- You have specialized modules for safety, repair, adaptation, and orchestration.

This is technically correct and credible.

---

## 9) Short “How I Built It” Script (60–90 sec)
“I built a full-stack SQL tutoring platform with React frontend and FastAPI backend.  
The tutor takes natural-language questions plus assignment schema and learner SQL.  
It uses SQLCoder locally through Ollama to generate guidance and candidate SQL.  
Then I run that SQL in an in-memory SQLite sandbox. If execution fails, I trigger a repair loop using the exact runtime error.  
I also track concept mastery and repeated confusion so responses become simpler and more targeted over time.  
The dashboard shows weak concepts and progress trends, so students can see what to improve next.”

