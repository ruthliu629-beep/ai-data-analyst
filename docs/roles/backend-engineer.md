# Backend Engineer Tasks

## Scope

Own the API contract, data analysis pipeline, billing backend, authentication backend, and data persistence integration.

## Already implemented

- FastAPI app bootstrap and versioned routing
- CSV upload analysis endpoint
- Structured JSON response format
- Stripe billing routes:
  - `GET /api/v1/billing/plans`
  - `GET /api/v1/billing/status`
  - `POST /api/v1/billing/checkout-session`
  - `POST /api/v1/billing/portal-session`
  - `POST /api/v1/billing/webhook`

## Backend engineer backlog

1. Replace local billing storage with Supabase tables
2. Implement Google login verification and session middleware
3. Add OpenAI / Claude integration to generate final AI summaries and chart suggestions
4. Add free-tier daily quota enforcement with per-user usage tracking
5. Add test coverage for analysis, billing, and webhook handling
6. Add Alembic or Supabase migration docs for production data schema

## Deliverables

- Stable API contracts for frontend
- User table, analysis history table, usage table, billing table
- Webhook-safe subscription state sync
- Rate limit checks before analysis starts
