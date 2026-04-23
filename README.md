# AI Data Analyst SaaS

Monorepo structure:

- `backend/`: FastAPI API, CSV analysis, Stripe subscription backend
- `frontend/`: Next.js + Tailwind UI, analysis dashboard, billing entry points
- `devops/`: Docker, compose, CI/CD, deployment notes
- `docs/roles/`: role-based task split for backend, frontend, and DevOps engineers

## Workstreams

- Backend engineer tasks: [docs/roles/backend-engineer.md](docs/roles/backend-engineer.md)
- Frontend engineer tasks: [docs/roles/frontend-engineer.md](docs/roles/frontend-engineer.md)
- DevOps tasks: [docs/roles/devops-engineer.md](docs/roles/devops-engineer.md)

## Local start

Backend:

```bash
cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm run dev
```

Container stack:

```bash
docker compose up --build
```
