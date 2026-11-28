"""Merchant access to webhook subscriptions, attempts and replay."""

from dataclasses import asdict
from typing import Annotated, Literal, cast

from fastapi import APIRouter, Depends, Query, Request, Response

from app.api.auth import Principal
from app.api.contracts import (
    DTO,
    ERRORS,
    EXTENSION_RATE_LIMIT,
    CoreKey,
    EventPage,
    Identifier,
    WebhookCreate,
    WebhookEndpoint,
)
from app.extensions.payment_api import result
from app.extensions.webhooks import WebhookService

router = APIRouter(prefix="/v1", responses=EXTENSION_RATE_LIMIT)


class DeliveryView(DTO):
    id: Identifier
    event_id: Identifier
    endpoint_id: Identifier
    status: Literal["PENDING", "IN_FLIGHT", "DELIVERED", "DEAD"]
    attempts: int
    cycle: int
    next_attempt_at: str
    last_status: int | None


class AttemptView(DTO):
    cycle: int
    attempt: int
    started_at: str
    finished_at: str | None
    result: Literal["IN_FLIGHT", "DELIVERED", "RETRY", "DEAD", "LEASE_EXPIRED"]
    http_status: int | None


class DeliveryDetail(DeliveryView):
    attempt_log: list[AttemptView]


def get_webhooks(request: Request) -> WebhookService:
    return cast(WebhookService, request.app.state.webhooks)


Webhooks = Annotated[WebhookService, Depends(get_webhooks)]
Limit = Annotated[int, Query(ge=1, le=100)]


@router.post(
    "/webhook-endpoints", status_code=201, response_model=WebhookEndpoint, responses=ERRORS
)
def register(body: WebhookCreate, owner: Principal, key: CoreKey, service: Webhooks) -> Response:
    return result(service.register(owner, body.url, key))


@router.delete("/webhook-endpoints/{endpoint_id}", status_code=204, responses=ERRORS)
def disable(endpoint_id: Identifier, owner: Principal, key: CoreKey, service: Webhooks) -> Response:
    service.disable(owner, endpoint_id, key)
    return Response(status_code=204)


@router.get("/events", response_model=EventPage, responses=ERRORS)
def events(
    owner: Principal, service: Webhooks, cursor: Identifier | None = None, limit: Limit = 50
) -> EventPage:
    return EventPage.model_validate(service.events(owner, cursor, limit))


@router.get("/webhook-deliveries", response_model=list[DeliveryView], responses=ERRORS)
def deliveries(owner: Principal, service: Webhooks, limit: Limit = 50) -> list[DeliveryView]:
    return [DeliveryView.model_validate(asdict(item)) for item in service.deliveries(owner, limit)]


@router.get("/webhook-deliveries/{delivery_id}", response_model=DeliveryDetail, responses=ERRORS)
def inspect(delivery_id: Identifier, owner: Principal, service: Webhooks) -> DeliveryDetail:
    return DeliveryDetail.model_validate(service.detail(owner, delivery_id))


@router.post(
    "/webhook-deliveries/{delivery_id}/replay",
    status_code=202,
    response_model=DeliveryView,
    responses=ERRORS,
)
def replay(delivery_id: Identifier, owner: Principal, key: CoreKey, service: Webhooks) -> Response:
    return result(service.replay(owner, delivery_id, key))
