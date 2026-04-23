# DevOps

This folder contains the deployment and operations baseline for the AI Data Analyst SaaS.

## Included

- `docker-compose.yml` at the repo root for local stack startup
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `.github/workflows/ci.yml`

## Suggested production shape

- Frontend: Vercel
- Backend: Railway, Fly.io, Render, or ECS
- Database/Auth/Storage: Supabase
- Billing: Stripe

## Required secrets

- Backend:
  - `STRIPE_SECRET_KEY`
  - `STRIPE_PUBLISHABLE_KEY`
  - `STRIPE_WEBHOOK_SECRET`
  - `STRIPE_PRO_MONTHLY_PRICE_ID`
  - `STRIPE_PRO_YEARLY_PRICE_ID`
- Frontend:
  - `NEXT_PUBLIC_API_BASE_URL`
