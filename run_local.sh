#!/usr/bin/env bash
set -euo pipefail

echo "Starting SQL Tutor locally"
echo "1) Start backend in terminal A"
echo "cd apps/api && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000"
echo
echo "2) Start frontend in terminal B"
echo "cd apps/web && npm install && npm run dev"
