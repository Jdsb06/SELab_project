"""Contract DTOs, core HTTP adapters, and future route declarations."""

from typing import Annotated, Any, Literal, cast

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, ConfigDict, Field

from app.application.ledger import LedgerService, Transfer
from app.domain.ledger import INT64_MAX

router = APIRouter(prefix="/v1")
admin_key = APIKeyHeader(name="X-Admin-Key", scheme_name="AdminKey")
merchant_key = APIKeyHeader(name="X-API-Key", scheme_name="MerchantKey")
Minor = Annotated[int, Field(strict=True, gt=0, le=INT64_MAX)]
Identifier = Annotated[str, Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_-]+$")]
Currency = Literal["INR", "USD"]
Key = Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=255)]
CoreKey = Annotated[
    str, Header(alias="Idempotency-Key", min_length=1, max_length=255, pattern=r"^[!-~]+$")
]


class DTO(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Problem(DTO):
    type: str = "about:blank"
    title: str
    status: int
    detail: str
    instance: str
    code: str
    request_id: str


class UserCreate(DTO):
    name: str = Field(min_length=1, max_length=200, examples=["Alice"])


class User(UserCreate):
    id: Identifier
    created_at: str


class AccountCreate(DTO):
    user_id: Identifier
    currency: Currency = Field(examples=["INR"])
    kind: Literal["USER_WALLET", "SYSTEM_FUNDING", "PLATFORM_FEE", "MERCHANT", "SETTLEMENT"]


class Account(AccountCreate):
    id: Identifier
    balance: int
    created_at: str


class TransferCreate(DTO):
    source_account_id: Identifier = Field(examples=["wallet_alice"])
    destination_account_id: Identifier = Field(examples=["wallet_bob"])
    currency: Currency = Field(examples=["INR"])
    amount_minor: Minor = Field(examples=[100])


class SeedCreate(DTO):
    account_id: Identifier
    currency: Currency
    amount_minor: Minor


class ReversalCreate(DTO):
    reason: str = Field(min_length=1, max_length=500)


class Entry(DTO):
    account_id: Identifier
    direction: Literal["DEBIT", "CREDIT"]
    amount_minor: Minor


class Transaction(DTO):
    id: Identifier
    type: Literal["TRANSFER", "SEED", "REVERSAL", "CAPTURE", "REFUND", "PAYOUT", "FEE"]
    currency: Currency
    reversal_of: Identifier | None = None
    reversed_by: Identifier | None = None
    entries: list[Entry]
    created_at: str


class TransactionPage(DTO):
    items: list[Transaction]
    next_cursor: str | None = None


class WalletComparison(DTO):
    wallet_id: Identifier
    currency: Currency
    stored_balance: int
    ledger_balance: int
    matches: bool


class Discrepancy(DTO):
    code: str
    txn_id: Identifier | None = None
    wallet_id: Identifier | None = None
    currency: Currency
    expected_minor: int
    actual_minor: int


class Reconciliation(DTO):
    status: Literal["ok", "mismatch"]
    debit_totals: dict[str, int]
    credit_totals: dict[str, int]
    wallet_comparisons: list[WalletComparison]
    account_count: int = Field(ge=0)
    transaction_count: int = Field(ge=0)
    mismatches: list[Discrepancy]
    stage: Literal["design-stub"] = "design-stub"


class PaymentIntentCreate(DTO):
    merchant_account_id: Identifier
    currency: Currency
    amount_minor: Minor


class CaptureCreate(DTO):
    payer_account_id: Identifier


class RefundCreate(DTO):
    amount_minor: Minor


class PaymentIntent(PaymentIntentCreate):
    id: Identifier
    status: Literal["CREATED", "CAPTURED", "PARTIALLY_REFUNDED", "REFUNDED", "CANCELLED"]
    captured_minor: int = Field(ge=0)
    refunded_minor: int = Field(ge=0)


class ApiKeyCreate(DTO):
    user_id: Identifier


class ApiKeyIssued(DTO):
    id: Identifier
    key: str = Field(description="Shown once; persistence stores only a hash")


class WebhookCreate(DTO):
    url: str = Field(pattern=r"^https://", examples=["https://merchant.example/events"])


class WebhookEndpoint(WebhookCreate):
    id: Identifier
    enabled: bool


class Event(DTO):
    id: Identifier
    type: str
    txn_id: Identifier | None
    created_at: str


class EventPage(DTO):
    items: list[Event]
    next_cursor: str | None = None


class PayoutCreate(DTO):
    merchant_account_id: Identifier
    settlement_account_id: Identifier
    currency: Currency
    amount_minor: Minor


class FeeCreate(TransferCreate):
    pass


def skeleton() -> None:
    raise HTTPException(status_code=501, detail="Design-stage skeleton")


ERROR_CODES = {
    400: "invalid_request",
    401: "invalid_api_key",
    403: "forbidden",
    404: "not_found",
    409: "idempotency_conflict / in_flight / already_reversed / insufficient_funds",
    422: "validation_error / currency_mismatch",
    500: "internal_error / reconciliation_failed",
    503: "database_busy",
    501: "not_implemented",
}
ERRORS: dict[int | str, dict[str, Any]] = {
    status: {
        "description": code,
        **(
            {
                "headers": {
                    "Retry-After": {
                        "description": "Seconds before retry with the same key",
                        "schema": {"type": "integer", "minimum": 1},
                    }
                }
            }
            if status in (409, 503)
            else {}
        ),
        "content": {
            "application/problem+json": {
                "schema": Problem.model_json_schema(),
                "example": {
                    "type": "about:blank",
                    "title": code.split(" / ")[0],
                    "status": status,
                    "detail": "Request could not be completed",
                    "instance": "/v1/transfers",
                    "code": code.split(" / ")[0],
                    "request_id": "req_example",
                },
            }
        },
    }
    for status, code in ERROR_CODES.items()
}


class WalletCreate(DTO):
    user_id: Identifier | None = None
    currency: Currency


class Wallet(DTO):
    id: Identifier
    user_id: Identifier
    currency: Currency
    balance: int = Field(ge=0)
    created_at: str


def get_ledger(request: Request) -> LedgerService:
    return cast(LedgerService, request.app.state.ledger)


Ledger = Annotated[LedgerService, Depends(get_ledger)]


@router.post("/wallets", response_model=Wallet, status_code=201, responses=ERRORS)
def create_wallet(body: WalletCreate, ledger: Ledger) -> Wallet:
    account = ledger.create_wallet(body.currency, body.user_id)
    return Wallet.model_validate(account, from_attributes=True)


@router.get("/wallets/{wallet_id}", response_model=Wallet, responses=ERRORS)
def get_wallet(wallet_id: Identifier, ledger: Ledger) -> Wallet:
    return Wallet.model_validate(ledger.wallet(wallet_id), from_attributes=True)


@router.get("/wallets/{wallet_id}/transactions", response_model=TransactionPage, responses=ERRORS)
def list_transactions(
    wallet_id: Identifier,
    cursor: str | None = None,
    limit: Annotated[int, Field(ge=1, le=100)] = 50,
) -> None:
    skeleton()


@router.get("/transactions/{txn_id}", response_model=Transaction, responses=ERRORS)
def get_transaction(txn_id: Identifier, ledger: Ledger) -> Transaction:
    return Transaction.model_validate(ledger.transaction(txn_id))


@router.post("/transfers", response_model=Transaction, status_code=201, responses=ERRORS)
def transfer(body: TransferCreate, idempotency_key: CoreKey, ledger: Ledger) -> Response:
    result = ledger.transfer(
        Transfer(
            body.source_account_id, body.destination_account_id, body.currency, body.amount_minor
        ),
        idempotency_key,
    )
    return Response(result.body, status_code=result.status_code, media_type="application/json")


@router.post(
    "/transactions/{txn_id}/reversal", response_model=Transaction, status_code=201, responses=ERRORS
)
def reverse(
    txn_id: Identifier, idempotency_key: CoreKey, ledger: Ledger, body: ReversalCreate | None = None
) -> Response:
    result = ledger.reverse(txn_id, idempotency_key, body.reason if body else None)
    return Response(result.body, status_code=result.status_code, media_type="application/json")


@router.post(
    "/admin/api-keys",
    response_model=ApiKeyIssued,
    status_code=201,
    responses=ERRORS,
    dependencies=[Security(admin_key)],
)
def issue_key(body: ApiKeyCreate, idempotency_key: Key) -> None:
    skeleton()


@router.delete(
    "/admin/api-keys/{key_id}",
    status_code=204,
    responses=ERRORS,
    dependencies=[Security(admin_key)],
)
def revoke_key(key_id: Identifier, idempotency_key: Key) -> None:
    skeleton()


@router.post(
    "/payment-intents",
    response_model=PaymentIntent,
    status_code=201,
    responses=ERRORS,
    dependencies=[Security(merchant_key)],
)
def create_intent(body: PaymentIntentCreate, idempotency_key: Key) -> None:
    skeleton()


@router.get(
    "/payment-intents/{intent_id}",
    response_model=PaymentIntent,
    responses=ERRORS,
    dependencies=[Security(merchant_key)],
)
def get_intent(intent_id: Identifier) -> None:
    skeleton()


@router.post(
    "/payment-intents/{intent_id}/capture",
    response_model=Transaction,
    status_code=201,
    responses=ERRORS,
    dependencies=[Security(merchant_key)],
)
def capture(intent_id: Identifier, body: CaptureCreate, idempotency_key: Key) -> None:
    skeleton()


@router.post(
    "/payment-intents/{intent_id}/refunds",
    response_model=Transaction,
    status_code=201,
    responses=ERRORS,
    dependencies=[Security(merchant_key)],
)
def refund(intent_id: Identifier, body: RefundCreate, idempotency_key: Key) -> None:
    skeleton()


@router.post(
    "/payment-intents/{intent_id}/cancel",
    response_model=PaymentIntent,
    responses=ERRORS,
    dependencies=[Security(merchant_key)],
)
def cancel(intent_id: Identifier, idempotency_key: Key) -> None:
    skeleton()


@router.post(
    "/payouts",
    response_model=Transaction,
    status_code=201,
    responses=ERRORS,
    dependencies=[Security(merchant_key)],
)
def payout(body: PayoutCreate, idempotency_key: Key) -> None:
    skeleton()


@router.post(
    "/admin/fees",
    response_model=Transaction,
    status_code=201,
    responses=ERRORS,
    dependencies=[Security(admin_key)],
)
def fee(body: FeeCreate, idempotency_key: Key) -> None:
    skeleton()


@router.post(
    "/webhook-endpoints",
    response_model=WebhookEndpoint,
    status_code=201,
    responses=ERRORS,
    dependencies=[Security(merchant_key)],
)
def webhook(body: WebhookCreate, idempotency_key: Key) -> None:
    skeleton()


@router.delete(
    "/webhook-endpoints/{endpoint_id}",
    status_code=204,
    responses=ERRORS,
    dependencies=[Security(merchant_key)],
)
def disable_webhook(endpoint_id: Identifier, idempotency_key: Key) -> None:
    skeleton()


@router.get(
    "/events", response_model=EventPage, responses=ERRORS, dependencies=[Security(merchant_key)]
)
def events(cursor: str | None = None, limit: Annotated[int, Field(ge=1, le=100)] = 50) -> None:
    skeleton()
