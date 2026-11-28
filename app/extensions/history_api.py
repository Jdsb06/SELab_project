"""Versioned wallet-history and merchant-statement routes."""

from datetime import date
from typing import Annotated, cast

from fastapi import APIRouter, Depends, Query, Request, Security

from app.api.auth import Principal, require_admin
from app.api.contracts import DTO, ERRORS, EXTENSION_RATE_LIMIT, Currency, Identifier
from app.domain.ledger import TransactionKind
from app.extensions.history import HistoryService, StatementFilters

router = APIRouter(prefix="/v1", responses=EXTENSION_RATE_LIMIT)


class StatementItem(DTO):
    id: Identifier
    type: TransactionKind
    created_at: str
    delta_minor: int
    balance_minor: int


class Statement(DTO):
    account_id: Identifier
    currency: Currency
    from_date: date | None = None
    through_date: date | None = None
    items: list[StatementItem]
    next_cursor: str | None = None


def get_history(request: Request) -> HistoryService:
    return cast(HistoryService, request.app.state.history)


def statement_filters(
    from_date: date | None = None,
    through_date: date | None = None,
    kind: TransactionKind | None = None,
    cursor: Annotated[str | None, Query(min_length=1, max_length=196)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> StatementFilters:
    return StatementFilters(from_date, through_date, kind, cursor, limit)


History = Annotated[HistoryService, Depends(get_history)]
Filters = Annotated[StatementFilters, Depends(statement_filters)]


@router.get(
    "/wallets/{wallet_id}/transactions",
    response_model=Statement,
    responses=ERRORS,
    dependencies=[Security(require_admin)],
)
def wallet_history(wallet_id: Identifier, filters: Filters, service: History) -> Statement:
    return Statement.model_validate(service.statement(wallet_id, filters, None))


@router.get("/merchant-accounts/{account_id}/statement", response_model=Statement, responses=ERRORS)
def merchant_statement(
    account_id: Identifier, filters: Filters, owner: Principal, service: History
) -> Statement:
    return Statement.model_validate(service.statement(account_id, filters, owner))
