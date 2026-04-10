# SQL Tutor Poster Content (Boise State Horizontal Template)

Use this file to copy/paste directly into the poster sections.

---

## Poster Title
**Conversational SQL Tutor: An Adaptive, Explainable, and Sandbox-Validated Learning Platform**

## Subtitle
**Helping students learn SQL from basics to complex queries through chat, execution feedback, and personalized guidance**

## Contributors / Presenter Line
**Presenter:** Shashwat Gautam  
**Institution:** Boise State University  
**Email:** shashwatgautam@u.boisestate.edu

---

## Introduction (Left Panel)
Many students can copy SQL answers, but struggle to understand why those answers work.  
This project addresses that gap by combining:
- conversational tutoring,
- assignment-aware SQL help,
- and a live SQL sandbox where students can run and fix queries.

The goal is not only to generate SQL, but to improve conceptual understanding (JOINs, GROUP BY, HAVING, subqueries, etc.) through iterative learning.

---

## Problem Statement
Current learning workflows are often fragmented:
- one tool for theory,
- another for SQL execution,
- and delayed instructor feedback for debugging.

Students need a single platform that explains mistakes in plain language and immediately validates fixes.

---

## Research Questions
- Can a conversational tutor with sandbox checks produce reliable SQL feedback?
- Can explanation-first responses improve student learning quality?
- Can adaptive tracking identify confusion topics and personalize guidance?

---

## Methods / System Workflow (Center Panel)
1. Student submits a concept question or assignment SQL attempt.  
2. Frontend packages context (question, schema, learner SQL, session ID).  
3. Backend orchestrator detects intent (learn, generate, debug, improve).  
4. Tutor draft is generated (SQLCoder via Ollama, with rule-based safeguards).  
5. SQL is validated in SQLite sandbox; repair loop runs if query fails.  
6. Structured response is returned: diagnosis, explanation, corrected SQL, checklist.  
7. Dashboard updates concept mastery and confusion trends.

---

## Architecture Summary (for center/blue panel)
The platform has six high-level blocks:
- Student Intake
- Frontend Request Packaging
- Tutor Orchestration
- SQL Processing & Checks (Safety, Sandbox, Repair, Learner Update)
- Structured Response Packaging
- Dashboard & Interaction with continuous feedback loop

---

## Dataset / Evaluation Setup (Right Panel)
Pilot evaluation set: **120 tasks**
- 60 benchmark-inspired text-to-SQL tasks
- 40 assignment-style SQL tasks
- 20 debugging tasks with injected SQL errors

Topic coverage:
- filtering, joins, aggregation, subqueries, CTEs, ordering, top-k queries

---

## Results (Charts + Text)
Using SQLCoder-7B (local, via Ollama):
- **68%** fully correct outputs (82/120)
- **21%** partially correct outputs (25/120)
- **11%** incorrect/failing outputs (13/120)
- **76%** first-pass execution success
- **88%** post-repair execution success
- **4.3 / 5.0** explanation utility score

Interpretation:
- Sandbox validation and repair loop substantially improved reliability.
- Adaptive feedback improved follow-up interactions in repeated-confusion topics.

---

## Dashboard / User Impact Section
The dashboard provides:
- concept mastery percentages,
- confusion-heavy topics,
- progress trend over time,
- response-type distribution.

This helps students see where they are struggling and gives instructors a practical view of learning bottlenecks.

---

## Flexibility / Broader Impact Section (Add This Box)
Although this prototype uses SQL, the core framework is reusable:

**Ask -> Generate -> Validate -> Explain -> Adapt**

What remains the same:
- conversational tutoring flow,
- structured feedback pipeline,
- personalization and progress tracking.

What changes by domain:
- the validator/checker module and domain examples.

Potential extensions:
- healthcare analytics training,
- business reporting literacy,
- policy data reasoning,
- education learning analytics support.

This makes the project a scalable learning architecture, not just a single SQL tool.

---

## Conclusion
This project demonstrates a practical SQL learning system that is:
- explainable,
- interactive,
- adaptive,
- and locally deployable with free tooling.

By connecting tutor feedback with real SQL execution, the platform supports stronger conceptual learning than answer-only generation.

---

## Future Work
- long-term user profile persistence across semesters,
- larger benchmark-scale evaluation,
- instructor analytics dashboards,
- controlled study on learning gains.

---

## Footer / QR Code Text
**Full report + demo materials:** [Insert your GitHub/Drive/Canvas link via QR code]

**Contact:** shashwatgautam@u.boisestate.edu

