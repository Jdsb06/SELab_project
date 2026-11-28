"""Merchant-authenticated payout HTTP endpoints."""

from typing import Annotated, cast

from fastapi import APIRouter, Depends, Request, Response

from app.api.auth import Principal
from app.api.contracts import (
    ERRORS,
    EXTENSION_RATE_LIMIT,
    CoreKey,
    Identifier,
    Payout,
    PayoutCreate,
)
from app.extensions.payment_api import result
from app.extensions.payouts import PayoutService

router = APIRouter(prefix="/v1/payouts", responses=EXTENSION_RATE_LIMIT)


def get_payouts(request: Request) -> PayoutService:
    return cast(PayoutService, request.app.state.payouts)


Payouts = Annotated[PayoutService, Depends(get_payouts)]


@router.post("", status_code=201, response_model=Payout, responses=ERRORS)
def create(body: PayoutCreate, key: CoreKey, owner: Principal, service: Payouts) -> Response:
    return result(
        service.create(owner, body.merchant_account_id, body.currency, body.amount_minor, key)
    )


@router.get("/{payout_id}", response_model=Payout, responses=ERRORS)
def get(payout_id: Identifier, owner: Principal, service: Payouts) -> Payout:
    return Payout.model_validate(service.get(owner, payout_id))
