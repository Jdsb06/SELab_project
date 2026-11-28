"""Payment HTTP adapters; principals are resolved from live credential hashes."""

from dataclasses import asdict
from typing import Annotated, cast

from fastapi import APIRouter, Depends, Request, Response

from app.api.auth import Principal
from app.api.contracts import (
    ERRORS,
    EXTENSION_RATE_LIMIT,
    CaptureCreate,
    ConfirmCreate,
    CoreKey,
    Identifier,
    PaymentIntent,
    PaymentIntentCreate,
    RefundCreate,
    Transaction,
)
from app.extensions.payments import PaymentService
from app.providers.interfaces import StoredResponse

router = APIRouter(prefix="/v1/payment-intents", responses=EXTENSION_RATE_LIMIT)


def get_payments(request: Request) -> PaymentService:
    return cast(PaymentService, request.app.state.payments)


Payments = Annotated[PaymentService, Depends(get_payments)]


def result(response: StoredResponse) -> Response:
    return Response(response.body, status_code=response.status_code, media_type="application/json")


@router.post("", response_model=PaymentIntent, status_code=201, responses=ERRORS)
def create(
    body: PaymentIntentCreate, key: CoreKey, owner: Principal, service: Payments
) -> Response:
    return result(
        service.create(owner, body.merchant_account_id, body.currency, body.amount_minor, key)
    )


@router.get("/{intent_id}", response_model=PaymentIntent, responses=ERRORS)
def get(intent_id: Identifier, owner: Principal, service: Payments) -> PaymentIntent:
    return PaymentIntent.model_validate(asdict(service.get(owner, intent_id)))


@router.post(
    "/{intent_id}/confirm", response_model=PaymentIntent, status_code=201, responses=ERRORS
)
def confirm(
    intent_id: Identifier, body: ConfirmCreate, key: CoreKey, owner: Principal, service: Payments
) -> Response:
    return result(service.confirm(owner, intent_id, body.payer_account_id, key))


@router.post("/{intent_id}/capture", response_model=Transaction, status_code=201, responses=ERRORS)
def capture(
    intent_id: Identifier,
    key: CoreKey,
    owner: Principal,
    service: Payments,
    body: CaptureCreate | None = None,
) -> Response:
    return result(service.capture(owner, intent_id, key, body.amount_minor if body else None))


@router.post("/{intent_id}/cancel", response_model=PaymentIntent, status_code=201, responses=ERRORS)
def cancel(intent_id: Identifier, key: CoreKey, owner: Principal, service: Payments) -> Response:
    return result(service.cancel(owner, intent_id, key))


@router.post("/{intent_id}/refunds", response_model=Transaction, status_code=201, responses=ERRORS)
def refund(
    intent_id: Identifier, body: RefundCreate, key: CoreKey, owner: Principal, service: Payments
) -> Response:
    return result(service.refund(owner, intent_id, body.amount_minor, key))


@router.get("/{intent_id}/refunds", response_model=list[Identifier], responses=ERRORS)
def refund_ids(intent_id: Identifier, owner: Principal, service: Payments) -> list[str]:
    return service.refund_ids(owner, intent_id)
