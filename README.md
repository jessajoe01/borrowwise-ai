# BorrowWise AI

**Understand Before You Borrow.**

Responsible AI Decision Audit System: a personal financial assessment
platform that helps people evaluate a loan *before* taking it.

## Team ownership

| Member | Module | Backend folder | Frontend folder |
|---|---|---|---|
| 1 | Financial Profile & Dashboard | `backend/app/modules/profile` | `frontend/src/features/profile` |
| 2 | Loans & Borrowing Simulator | `backend/app/modules/loans` | `frontend/src/features/loans` |
| 3 | Agentic AI & Decision Audit | `backend/app/modules/assessments` | `frontend/src/features/assessments` |

## Tech stack

React + Vite + Tailwind · FastAPI + SQLAlchemy + SQLite · LangGraph + Ollama

## Getting started

You need Git, Node 20.19+ and Python 3.10+.

### 1. Clone and switch to `develop`

```powershell
git clone https://github.com/jessajoe01/borrowwise-ai.git
cd borrowwise-ai
git checkout develop
Copy-Item .env.example .env
```

### 2. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API: http://127.0.0.1:8000 · Interactive docs: http://127.0.0.1:8000/docs

Run the tests with `python -m pytest`.

### 3. Frontend (in a second terminal)

```powershell
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## Project docs

- [API contract](docs/API_CONTRACT.md)
- [Database schema](docs/DATABASE_SCHEMA.md)
- [Git workflow](docs/GIT_WORKFLOW.md)