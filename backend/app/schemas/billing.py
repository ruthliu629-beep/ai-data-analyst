from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class BillingPlan(BaseModel):
    key: str
    name: str
    price_id: str
    amount: int | None = None
    currency: str
    interval: Literal["month", "year"]
    description: str
    features: list[str]
    enabled: bool


class BillingState(BaseModel):
    user_id: str
    email: EmailStr | None = None
    customer_id: str | None = None
    subscription_id: str | None = None
    subscription_status: str | None = None
    plan_key: str | None = None
    price_id: str | None = None
    current_period_end: int | None = None
    cancel_at_period_end: bool = False
    is_active: bool = False
    last_event_id: str | None = None
    last_event_type: str | None = None


class BillingStatusResponse(BaseModel):
    provider: str
    enabled: bool
    publishable_key: str | None = None
    plans: list[BillingPlan]
    state: BillingState | None = None


class BillingPlansResponse(BaseModel):
    provider: str
    enabled: bool
    publishable_key: str | None = None
    plans: list[BillingPlan]


class CheckoutSessionRequest(BaseModel):
    user_id: str = Field(..., min_length=1)
    email: EmailStr
    plan_key: str | None = None
    price_id: str | None = None
    customer_id: str | None = None
    success_url: str | None = None
    cancel_url: str | None = None


class CheckoutSessionResponse(BaseModel):
    session_id: str
    checkout_url: str
    customer_id: str
    plan_key: str
    price_id: str


class PortalSessionRequest(BaseModel):
    user_id: str | None = None
    customer_id: str | None = None
    return_url: str | None = None


class PortalSessionResponse(BaseModel):
    customer_id: str
    portal_url: str


class WebhookProcessResponse(BaseModel):
    event_id: str
    event_type: str
    processed: bool
    state: BillingState | None = None
