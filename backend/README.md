# Backend API

## Start

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Available endpoints

- `GET /`
- `GET /api/v1/health`
- `POST /api/v1/analysis`
- `GET /api/v1/billing/plans`
- `GET /api/v1/auth/providers`
- `GET /api/v1/billing/status`
- `POST /api/v1/billing/checkout-session`
- `POST /api/v1/billing/portal-session`
- `POST /api/v1/billing/webhook`

## Standard JSON response

Success:

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

Error:

```json
{
  "code": 400,
  "message": "error",
  "detail": "Only CSV files are supported."
}
```

## Stripe setup

1. Copy `.env.example` to `.env`
2. Fill these variables:

- `STRIPE_SECRET_KEY`
- `STRIPE_PUBLISHABLE_KEY`
- `STRIPE_WEBHOOK_SECRET`
- `STRIPE_PRO_MONTHLY_PRICE_ID`
- `STRIPE_PRO_YEARLY_PRICE_ID` (optional)
- `STRIPE_SUCCESS_URL`
- `STRIPE_CANCEL_URL`
- `STRIPE_PORTAL_RETURN_URL`

3. Install dependencies and start the API:

```bash
cd backend
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

4. Forward Stripe webhooks locally:

```bash
stripe listen --forward-to localhost:8000/api/v1/billing/webhook
```

## Stripe API examples

Create checkout session:

```json
{
  "user_id": "user_123",
  "email": "demo@example.com",
  "plan_key": "pro_monthly"
}
```

Create portal session:

```json
{
  "user_id": "user_123"
}
```

## Analysis request

Use `multipart/form-data`:

- `file`: CSV file
- `question`: optional text
