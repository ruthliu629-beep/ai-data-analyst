from fastapi import APIRouter, Header, Query, Request

from app.schemas.billing import (
    BillingPlansResponse,
    BillingStatusResponse,
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    PortalSessionRequest,
    PortalSessionResponse,
    WebhookProcessResponse,
)
from app.schemas.common import ApiResponse
from app.services.billing_service import BillingService

router = APIRouter()
billing_service = BillingService()


@router.get("/plans", response_model=ApiResponse[BillingPlansResponse])
async def list_billing_plans() -> ApiResponse[BillingPlansResponse]:
    return ApiResponse(data=billing_service.get_public_billing_config())


@router.get("/status", response_model=ApiResponse[BillingStatusResponse])
async def billing_status(
    user_id: str | None = Query(default=None),
) -> ApiResponse[BillingStatusResponse]:
    return ApiResponse(data=billing_service.get_billing_status(user_id=user_id))


@router.post(
    "/checkout-session",
    response_model=ApiResponse[CheckoutSessionResponse],
)
async def create_checkout_session(
    payload: CheckoutSessionRequest,
) -> ApiResponse[CheckoutSessionResponse]:
    return ApiResponse(data=billing_service.create_checkout_session(payload))


@router.post(
    "/portal-session",
    response_model=ApiResponse[PortalSessionResponse],
)
async def create_portal_session(
    payload: PortalSessionRequest,
) -> ApiResponse[PortalSessionResponse]:
    return ApiResponse(data=billing_service.create_portal_session(payload))


@router.post("/webhook", response_model=ApiResponse[WebhookProcessResponse])
async def stripe_webhook(
    request: Request,
    stripe_signature: str | None = Header(default=None, alias="Stripe-Signature"),
) -> ApiResponse[WebhookProcessResponse]:
    payload = await request.body()
    return ApiResponse(
        data=billing_service.process_webhook(
            payload=payload,
            signature=stripe_signature,
        )
    )
