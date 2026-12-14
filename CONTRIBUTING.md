# Contributing to AgriShift AI

## Set up

```bash
# backend
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements-dev.txt
cp backend/.env.example backend/.env

# frontend
npm ci
cp .env.example .env
```

## Before every commit

```bash
python -m pytest -q   # backend, from the repository root
npm test              # frontend
npm run build         # production build still works
```

GitHub Actions runs the same checks on every push and pull request.

## Rules

- Tests never call NASA POWER; mock `httpx.AsyncClient` or `fetch_nasa_power_data` (see `backend/tests/conftest.py`).
- Keep rule-based and ML results clearly labelled (`engine`, `is_ai_model`).
- Do not commit `.env` files, databases, virtual environments or model binaries.
- New user-facing advisory text needs both English and Bangla.
