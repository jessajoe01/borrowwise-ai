# Git workflow

## Branches

| Branch | Purpose |
|---|---|
| `main` | Stable, demo-ready. Only updated from `develop` |
| `develop` | Integrated working version. Default branch |
| `feature/member1-profile` | Member 1's work |
| `feature/member2-loans` | Member 2's work |
| `feature/member3-ai-assessment` | Member 3's work |

## Daily routine

```powershell
git checkout develop
git pull origin develop
git checkout feature/member2-loans      # your own branch
git merge develop                       # bring in everyone's latest work

# ...work, then commit small and often...
git add backend/app/modules/loans frontend/src/features/loans
git commit -m "feat: add loan CRUD endpoints"
git push -u origin feature/member2-loans
```

When a piece of work is finished and tested, open a Pull Request into
`develop` on GitHub and ask another member to review it.

## Ownership

| Member | Backend folder | Frontend folder |
|---|---|---|
| 1 | `backend/app/modules/profile` | `frontend/src/features/profile` |
| 2 | `backend/app/modules/loans` | `frontend/src/features/loans` |
| 3 | `backend/app/modules/assessments` | `frontend/src/features/assessments` |

Shared files (`api/router.py`, `database/init_db.py`, `main.py`,
`components/layout/navItems.js`, `routes/AppRoutes.jsx`, `index.css`) change
only through a small, separate commit announced to the team.

## Rules

1. Never push unfinished code to `main`.
2. Never work on someone else's feature branch.
3. Never commit `.env`, databases, `.venv` or `node_modules`.
4. Do not edit another member's feature folder without asking.
5. Pull the latest `develop` before starting a task.
6. Tests must pass before opening a Pull Request.
7. Never force-push to a shared branch.