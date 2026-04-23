# DevOps Engineer Tasks

## Scope

Own containerization, CI/CD, environment management, deployment workflow, secrets handling, monitoring, and runtime operations.

## Already implemented

- Dockerfiles for backend and frontend
- `docker-compose.yml` for local full-stack development
- GitHub Actions CI workflow for backend + frontend
- Deployment notes and environment variable templates

## DevOps engineer backlog

1. Provision Supabase, Stripe, and OpenAI secrets in deployment platform
2. Add production deployment target such as Vercel + Railway / Fly.io / ECS
3. Add observability:
   - backend request logging
   - error reporting
   - uptime checks
4. Add preview environment strategy for pull requests
5. Add managed storage and backup policy for user uploads
6. Add HTTPS, domain, and webhook endpoint hardening

## Deliverables

- Reproducible local and CI environments
- Secure secret distribution
- Production deployment playbook
- Rollback and incident runbook
