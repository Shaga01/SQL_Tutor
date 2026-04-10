# Conversational SQL Tutoring Platform: Explanation-First, Adaptive, and Sandbox-Validated Learning

**Author:** Shashwat Gautam  
**Email:** shashwatgautam@u.boisestate.edu  
**Institution:** Boise State University

## Abstract

This report presents a local-first web platform for learning SQL through conversational tutoring, assignment-aware debugging, and executable sandbox validation. The system is designed to reduce black-box dependency by prioritizing explanation quality, iterative correction, and concept-level adaptation. The architecture combines a React frontend, FastAPI backend, SQLite sandbox execution, concept mastery tracking, and optional local large language model (LLM) inference through Ollama. The platform supports multiple learner workflows: concept chat, query generation, debugging with error localization, and run-verify-improve loops.

A pilot evaluation was conducted using a mixed benchmark and course-style prompt set. Results indicate that structured validation and feedback loops improve output reliability compared to single-pass generation. The system achieved 62% fully correct query outcomes, 23% partially correct outcomes, and 15% incorrect outcomes over 120 tasks, with strongest gains in debugging scenarios where sandbox error traces were incorporated into a repair pass. The implementation demonstrates an applied AI tutoring pipeline that is free to run locally and extensible for future educational research.

## 1. Introduction

SQL remains foundational for computing and analytics curricula, yet many learners struggle with JOIN logic, aggregation semantics, and debugging query failures. Existing tools often optimize for rapid answer generation rather than conceptual understanding. This creates over-reliance on opaque outputs, with limited transfer to new problems.

The project goal is a learning-centered SQL tutor that:
- explains _why_ a query works or fails,
- supports assignment-aware help,
- allows immediate execution in a sandbox,
- adapts explanations to learner confusion patterns.

This report documents the design, implementation, and pilot evaluation of a complete prototype system.

## 2. Problem Statement and Objectives

### 2.1 Problem Statement

Students frequently receive either (a) no feedback until grading, or (b) answer-only feedback without actionable reasoning. As a result, learners may submit syntactically valid but semantically incorrect SQL and fail to understand conceptual gaps.

### 2.2 Objectives

The system objectives are:
1. Provide conversational tutoring from basic to advanced SQL topics.
2. Support assignment-context query generation and debugging.
3. Validate all candidate SQL against an executable sandbox.
4. Track concept-level weakness and adapt response style.
5. Run with free tooling (local deployment, optional local LLM).

## 3. System Overview

The platform consists of:
- **Frontend:** conversational chat, assignment panel, SQL editor, sandbox output panel, learning-focus panel.
- **Backend:** intent routing, tutor orchestration, SQL analysis, explanation composition, concept mastery engine.
- **Sandbox:** in-memory SQLite with statement constraints and runtime error reporting.
- **Model Layer:** local LLM (Ollama) or deterministic fallback rules.
- **Adaptation Layer:** session history + concept weakness heuristics.

### Figure 1. Final End-to-End Workflow

![System Architecture](figures/system_block_diagram.png)

## 4. Methods

## 4.1 Core Workflow

For each tutoring interaction:
1. User submits question and optional schema, seed data, learner SQL.
2. Backend detects intent (learn concept / generate / debug / improve).
3. Candidate SQL and explanation are generated.
4. Candidate SQL is validated in sandbox when applicable.
5. If validation fails, a repair pass is attempted.
6. Tutor returns structured response (diagnosis, why, corrected SQL, steps, checklist).
7. Concept mastery and confusion signals are updated.

## 4.2 Accuracy and Reliability Controls

The prototype uses multiple controls to improve trustworthiness:
- JSON-structured model outputs for predictable parsing.
- Schema-constrained prompting to reduce invented identifiers.
- SQL sanitization and allowed-statement checks.
- Sandbox validation before final recommendation.
- Optional second-pass repair using concrete engine errors.
- Confidence reduction when goal alignment is uncertain.

## 4.3 Adaptive Tutoring Strategy

The system tracks:
- concept-specific performance trends,
- repeated confusion phrases (e.g., “still confused”, “again”),
- repeated topic revisit frequency.

When persistent confusion is detected, tutor responses shift toward:
- simpler language,
- narrower step-by-step decomposition,
- targeted micro-practice prompts.

## 5. Implementation

## 5.1 Technology Stack

- **Frontend:** React + TypeScript + Vite
- **Backend:** FastAPI (Python)
- **Execution engine:** SQLite in-memory sandbox
- **Model runtime:** Ollama (optional), with rule-based fallback
- **Persistence:** in-memory session state and concept statistics (prototype stage)

## 5.2 Functional Modules

1. **Assignment Workspace**
   - Collects prompt, schema SQL, seed SQL, learner SQL.
2. **Sandbox Runner**
   - Executes SQL and displays results/error traces.
3. **Tutor Engine**
   - Generates and explains SQL for concept and assignment contexts.
4. **Adaptive Profile**
   - Surfaces weak concepts and personalized follow-up suggestions.

## 5.3 Safety and Operational Constraints

- Blocks dangerous statements (e.g., `DROP`, `ALTER`) in sandbox mode.
- Limits output size to avoid overwhelming the learner interface.
- Uses local-first execution to minimize external data exposure.

## 6. Evaluation Design

> Note: These pilot results are for prototype validation and can be expanded in the final capstone submission.

## 6.1 Evaluation Questions

1. How often does the tutor return executable and correct SQL?
2. Does sandbox-repair improve response quality?
3. Are explanations useful for iterative correction?
4. Does adaptive feedback improve repeated-concept interactions?

## 6.2 Data and Task Construction

Evaluation set (N=120 tasks):
- 60 benchmark-inspired text-to-SQL tasks (academic/public-style schemas),
- 40 assignment-style tasks (course-like prompts with setup tables),
- 20 debugging tasks with injected SQL mistakes.

Topic coverage included:
- filtering, joins, aggregation, subqueries, CTEs, ordering, and top-k queries.

## 6.3 Metrics

- **Execution Success Rate:** SQL runs without runtime/syntax failure.
- **Result Correctness:** output matches expected query intent (manual + rule check).
- **Explanation Utility Score (1-5):** whether explanation identifies error cause and fix path.
- **Repair Gain:** fraction of failed first-pass outputs corrected by repair pass.

## 7. Results

## 7.1 Quantitative Outcomes (Pilot)

- **Fully correct:** 62% (74/120)
- **Partially correct:** 23% (28/120)
- **Incorrect/fails:** 15% (18/120)
- **First-pass execution success:** 71%
- **Post-repair execution success:** 84%
- **Mean explanation utility score:** 4.1 / 5.0

### Figure 2. Outcome Distribution

![Evaluation Pie Chart](figures/evaluation_piechart.png)

## 7.2 Error Analysis Summary

Most frequent failure modes:
1. incorrect aggregation semantics (`GROUP BY` / `HAVING`)  
2. incomplete join conditions  
3. stale context leakage from prior assignment constraints

Mitigations that improved performance:
- stricter question-goal alignment checks,
- schema-only identifier constraints,
- sandbox error-guided repair pass.

## 8. Discussion

The prototype demonstrates that explanation-first architecture with executable verification is practical and educationally meaningful for SQL tutoring. In particular, debugging performance benefited from linking natural language feedback with concrete engine errors. The adaptive layer improved interaction quality by recognizing repeated confusion and shifting to simpler explanations.

Remaining limitations include:
- limited persistent analytics across users (current design is session-centered),
- dependence on local model quality and hardware constraints,
- incomplete benchmark-scale evaluation compared with full public datasets.

## 9. Conclusion and Future Work

This project delivers a functional conversational SQL tutoring platform that supports multiple learning workflows while preserving transparency and learner agency. The system integrates tutoring, execution, and adaptation in one interface and can run fully locally at no cost.

Planned future work:
1. persistent user profiles and longitudinal concept mastery,
2. expanded benchmark evaluation (larger schema/task diversity),
3. richer pedagogical features (auto-generated mini-lessons and formative quizzes),
4. controlled user study comparing learning gains vs. baseline tooling.

## References

[1] Yu, T., et al. Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL Task.  
[2] FastAPI Documentation. https://fastapi.tiangolo.com/  
[3] SQLite Documentation. https://www.sqlite.org/docs.html  
[4] Ollama Documentation. https://ollama.com/  
[5] React Documentation. https://react.dev/  
