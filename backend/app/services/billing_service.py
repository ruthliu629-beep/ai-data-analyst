from __future__ import annotations

from typing import Any

import stripe
from fastapi import HTTPException, status

from app.core.config import settings
from app.repositories.billing_repository import BillingRepository
from app.schemas.billing import (
    BillingPlan,
    BillingPlansResponse,
    BillingState,
    BillingStatusResponse,
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    PortalSessionRequest,
    PortalSessionResponse,
    WebhookProcessResponse,
)


class BillingService:
    def __init__(self) -> None:
        self.repository = BillingRepository(settings.billing_state_file)
        self._configure_stripe()

    def get_public_billing_config(self) -> BillingPlansResponse:
        return BillingPlansResponse(
            provider="stripe",
            enabled=self._billing_enabled(),
            publishable_key=settings.stripe_publishable_key or None,
            plans=self._get_plans(),
        )

    def get_billing_status(self, user_id: str | None = None) -> BillingStatusResponse:
        state = None
        if user_id:
            stored = self.repository.get_by_user_id(user_id)
            if stored:
                state = BillingState.model_validate(stored)

        return BillingStatusResponse(
            provider="stripe",
            enabled=self._billing_enabled(),
            publishable_key=settings.stripe_publishable_key or None,
            plans=self._get_plans(),
            state=state,
        )

    def create_checkout_session(
        self,
        payload: CheckoutSessionRequest,
    ) -> CheckoutSessionResponse:
        self._require_stripe_enabled()

        plan = self._resolve_plan(
            plan_key=payload.plan_key,
            price_id=payload.price_id,
        )
        customer = self._get_or_create_customer(
            user_id=payload.user_id,
            email=payload.email,
            customer_id=payload.customer_id,
        )
        self.repository.link_customer(
            user_id=payload.user_id,
            customer_id=customer.id,
            email=payload.email,
        )

        session = stripe.checkout.Session.create(
            mode="subscription",
            customer=customer.id,
            client_reference_id=payload.user_id,
            success_url=payload.success_url or settings.stripe_success_url,
            cancel_url=payload.cancel_url or settings.stripe_cancel_url,
            line_items=[{"price": plan.price_id, "quantity": 1}],
            allow_promotion_codes=True,
            metadata={
                "user_id": payload.user_id,
                "plan_key": plan.key,
                "price_id": plan.price_id,
                "email": str(payload.email),
            },
            subscription_data={
                "metadata": {
                    "user_id": payload.user_id,
                    "plan_key": plan.key,
                    "price_id": plan.price_id,
                    "email": str(payload.email),
                }
            },
        )

        return CheckoutSessionResponse(
            session_id=session.id,
            checkout_url=session.url,
            customer_id=customer.id,
            plan_key=plan.key,
            price_id=plan.price_id,
        )

    def create_portal_session(
        self,
        payload: PortalSessionRequest,
    ) -> PortalSessionResponse:
        self._require_stripe_enabled()

        customer_id = payload.customer_id or self._lookup_customer_id(payload.user_id)
        if not customer_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No Stripe customer is linked to this user yet.",
            )

        portal_params: dict[str, Any] = {
            "customer": customer_id,
            "return_url": payload.return_url or settings.stripe_portal_return_url,
        }
        if settings.stripe_portal_configuration_id:
            portal_params["configuration"] = settings.stripe_portal_configuration_id

        session = stripe.billing_portal.Session.create(**portal_params)
        return PortalSessionResponse(
            customer_id=customer_id,
            portal_url=session.url,
        )

    def process_webhook(
        self,
        payload: bytes,
        signature: str | None,
    ) -> WebhookProcessResponse:
        self._require_stripe_enabled()
        if not settings.stripe_webhook_secret:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="STRIPE_WEBHOOK_SECRET is not configured.",
            )
        if not signature:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing Stripe-Signature header.",
            )

        try:
            event = stripe.Webhook.construct_event(
                payload=payload,
                sig_header=signature,
                secret=settings.stripe_webhook_secret,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid webhook payload.",
            ) from exc
        except stripe.error.SignatureVerificationError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid webhook signature.",
            ) from exc

        state = self._handle_event(event)
        return WebhookProcessResponse(
            event_id=event["id"],
            event_type=event["type"],
            processed=True,
            state=state,
        )

    def _handle_event(self, event: stripe.Event) -> BillingState | None:
        event_type = event["type"]
        data = event["data"]["object"]

        if event_type == "checkout.session.completed":
            user_id = data.get("client_reference_id") or data.get("metadata", {}).get("user_id")
            customer_id = data.get("customer")
            subscription_id = data.get("subscription")
            if not user_id or not customer_id:
                return None
            state = self._build_state_from_subscription(
                user_id=user_id,
                customer_id=customer_id,
                subscription_id=subscription_id,
                fallback_email=data.get("customer_details", {}).get("email")
                or data.get("metadata", {}).get("email"),
                fallback_plan_key=data.get("metadata", {}).get("plan_key"),
                fallback_price_id=data.get("metadata", {}).get("price_id"),
                event_id=event["id"],
                event_type=event_type,
            )
            return self._save_state(state)

        if event_type.startswith("customer.subscription."):
            customer_id = data.get("customer")
            existing = self.repository.get_by_customer_id(customer_id) if customer_id else None
            user_id = data.get("metadata", {}).get("user_id") or (existing or {}).get("user_id")
            if not user_id or not customer_id:
                return None
            state = self._build_state_from_subscription(
                user_id=user_id,
                customer_id=customer_id,
                subscription_id=data.get("id"),
                fallback_email=(existing or {}).get("email"),
                fallback_plan_key=data.get("metadata", {}).get("plan_key"),
                fallback_price_id=self._extract_price_id(data),
                event_id=event["id"],
                event_type=event_type,
                subscription_object=data,
            )
            return self._save_state(state)

        if event_type in {"invoice.paid", "invoice.payment_failed"}:
            customer_id = data.get("customer")
            existing = self.repository.get_by_customer_id(customer_id) if customer_id else None
            if not existing:
                return None
            state = BillingState.model_validate(
                {
                    **existing,
                    "last_event_id": event["id"],
                    "last_event_type": event_type,
                }
            )
            return self._save_state(state)

        return None

    def _save_state(self, state: BillingState) -> BillingState:
        stored = self.repository.upsert_user_state(state.model_dump(mode="json"))
        return BillingState.model_validate(stored)

    def _build_state_from_subscription(
        self,
        user_id: str,
        customer_id: str,
        subscription_id: str | None,
        fallback_email: str | None,
        fallback_plan_key: str | None,
        fallback_price_id: str | None,
        event_id: str,
        event_type: str,
        subscription_object: dict[str, Any] | None = None,
    ) -> BillingState:
        subscription = subscription_object
        if subscription_id and subscription is None:
            subscription = stripe.Subscription.retrieve(subscription_id)

        if subscription:
            price_id = self._extract_price_id(subscription)
            plan_key = (
                subscription.get("metadata", {}).get("plan_key")
                or self._plan_key_from_price_id(price_id)
                or fallback_plan_key
            )
            subscription_status = subscription.get("status")
            current_period_end = subscription.get("current_period_end")
            cancel_at_period_end = bool(subscription.get("cancel_at_period_end", False))
        else:
            price_id = fallback_price_id
            plan_key = self._plan_key_from_price_id(price_id) or fallback_plan_key
            subscription_status = None
            current_period_end = None
            cancel_at_period_end = False

        return BillingState(
            user_id=user_id,
            email=fallback_email,
            customer_id=customer_id,
            subscription_id=subscription_id,
            subscription_status=subscription_status,
            plan_key=plan_key,
            price_id=price_id,
            current_period_end=current_period_end,
            cancel_at_period_end=cancel_at_period_end,
            is_active=subscription_status in {"active", "trialing", "past_due"},
            last_event_id=event_id,
            last_event_type=event_type,
        )

    def _lookup_customer_id(self, user_id: str | None) -> str | None:
        if not user_id:
            return None
        state = self.repository.get_by_user_id(user_id)
        if not state:
            return None
        return state.get("customer_id")

    def _get_or_create_customer(
        self,
        user_id: str,
        email: str,
        customer_id: str | None = None,
    ) -> Any:
        if customer_id:
            try:
                return stripe.Customer.retrieve(customer_id)
            except stripe.error.StripeError as exc:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="The provided Stripe customer could not be found.",
                ) from exc

        existing = self.repository.get_by_user_id(user_id)
        if existing and existing.get("customer_id"):
            return stripe.Customer.retrieve(existing["customer_id"])

        customer_list = stripe.Customer.list(email=email, limit=1)
        if customer_list.data:
            customer = customer_list.data[0]
            metadata = dict(customer.metadata or {})
            if metadata.get("user_id") != user_id:
                stripe.Customer.modify(
                    customer.id,
                    metadata={**metadata, "user_id": user_id},
                )
            return customer

        return stripe.Customer.create(
            email=email,
            metadata={"user_id": user_id},
        )

    def _resolve_plan(
        self,
        plan_key: str | None,
        price_id: str | None,
    ) -> BillingPlan:
        plans = self._get_plans()
        if plan_key:
            for plan in plans:
                if plan.key == plan_key:
                    if not plan.enabled:
                        break
                    return plan
        if price_id:
            for plan in plans:
                if plan.price_id == price_id:
                    if not plan.enabled:
                        break
                    return plan
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A valid Stripe plan_key or price_id is required.",
        )

    def _get_plans(self) -> list[BillingPlan]:
        plans = [
            BillingPlan(
                key="pro_monthly",
                name="Pro Monthly",
                price_id=settings.stripe_pro_monthly_price_id,
                amount=None,
                currency=settings.stripe_default_currency,
                interval="month",
                description="Monthly subscription for advanced AI data analysis.",
                features=[
                    "Unlimited CSV uploads",
                    "AI-generated insights and suggestions",
                    "Priority processing",
                ],
                enabled=bool(settings.stripe_pro_monthly_price_id),
            ),
            BillingPlan(
                key="pro_yearly",
                name="Pro Yearly",
                price_id=settings.stripe_pro_yearly_price_id,
                amount=None,
                currency=settings.stripe_default_currency,
                interval="year",
                description="Yearly subscription with the best price for teams and power users.",
                features=[
                    "Everything in Pro Monthly",
                    "Annual billing discount",
                    "Long-term subscription management in Stripe Portal",
                ],
                enabled=bool(settings.stripe_pro_yearly_price_id),
            ),
        ]
        return [plan for plan in plans if plan.enabled]

    def _plan_key_from_price_id(self, price_id: str | None) -> str | None:
        if not price_id:
            return None
        for plan in self._get_plans():
            if plan.price_id == price_id:
                return plan.key
        return None

    def _extract_price_id(self, subscription: dict[str, Any]) -> str | None:
        items = subscription.get("items", {}).get("data", [])
        if not items:
            return None
        return items[0].get("price", {}).get("id")

    def _billing_enabled(self) -> bool:
        return bool(settings.stripe_secret_key and settings.stripe_publishable_key)

    def _require_stripe_enabled(self) -> None:
        if not self._billing_enabled():
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Stripe is not configured. Please set STRIPE_SECRET_KEY and STRIPE_PUBLISHABLE_KEY.",
            )
        if not self._get_plans():
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No Stripe price IDs are configured for subscriptions.",
            )

    def _configure_stripe(self) -> None:
        if settings.stripe_secret_key:
            stripe.api_key = settings.stripe_secret_key
