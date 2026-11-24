"""HTTP composition and redacted problem responses for the ledger."""

import os
import secrets
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from dataclasses import asdict
from typing import Annotated
from uuid import uuid4

from fastapi import FastAPI, Request, Response, Security
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.api.contracts import ERRORS, Ledger, Reconciliation, admin_key, router
from app.application.ledger import LedgerError, LedgerService
from app.application.reconciliation import ReconciliationFailed, reconcile
from app.providers.interfaces import DatabaseBusy, StorageError
from app.providers.sqlite import SQLiteProvider


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    provider = SQLiteProvider(os.environ.get("LEDGER_DATABASE", "ledger.sqlite"))
    provider.initialize()
    application.state.ledger = LedgerService(provider)
    yield


app = FastAPI(
    title="Financial Ledger and Digital Wallet API",
    version="0.2.0",
    description="Release 1.0 core wallets, transfers, reversals, and reconciliation.",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.include_router(router)


@app.middleware("http")
async def request_context(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request.state.request_id = f"req_{uuid4().hex}"
    media_type = request.headers.get("content-type", "").partition(";")[0].strip().lower()
    if (
        request.method == "POST"
        and request.url.path.rstrip("/") in {"/v1/wallets", "/v1/transfers"}
        and media_type != "application/json"
    ):
        response: Response = problem(request, 400, "invalid_request", "Expected application/json")
    else:
        response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


def problem(
    request: Request, status_code: int, code: str, message: str, *, retry: bool = False
) -> JSONResponse:
    route = request.scope.get("route")
    return JSONResponse(
        status_code=status_code,
        media_type="application/problem+json",
        headers={"Retry-After": "1"} if retry else None,
        content={
            "type": "about:blank",
            "title": message,
            "status": status_code,
            "detail": message,
            "instance": getattr(route, "path", "/"),
            "code": code,
            "request_id": request.state.request_id,
        },
    )


@app.exception_handler(HTTPException)
async def http_problem(request: Request, exc: HTTPException) -> JSONResponse:
    code = {
        400: "invalid_request",
        401: "invalid_api_key",
        403: "forbidden",
        404: "not_found",
        422: "validation_error",
        501: "not_implemented",
    }.get(exc.status_code, "http_error")
    response = problem(request, exc.status_code, code, str(exc.detail))
    response.headers.update(exc.headers or {})
    return response


@app.exception_handler(RequestValidationError)
async def validation_problem(request: Request, exc: RequestValidationError) -> JSONResponse:
    if any(error["type"] == "json_invalid" for error in exc.errors()):
        return problem(request, 400, "invalid_request", "Malformed JSON")
    return problem(request, 422, "validation_error", "Invalid request")


@app.exception_handler(LedgerError)
async def ledger_problem(request: Request, exc: LedgerError) -> JSONResponse:
    status = {
        "not_found": 404,
        "idempotency_conflict": 409,
        "in_flight": 409,
        "insufficient_funds": 409,
        "already_reversed": 409,
        "currency_mismatch": 422,
        "validation_error": 422,
    }[exc.code]
    return problem(request, status, exc.code, str(exc), retry=exc.code == "in_flight")


@app.exception_handler(StorageError)
async def storage_problem(request: Request, exc: StorageError) -> JSONResponse:
    if isinstance(exc, ReconciliationFailed):
        return problem(request, 500, "reconciliation_failed", "Could not scan the committed ledger")
    if isinstance(exc, DatabaseBusy):
        return problem(request, 503, "database_busy", "Database temporarily busy", retry=True)
    return problem(request, 500, "internal_error", "Request could not be completed")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def require_admin(key: Annotated[str, Security(admin_key)]) -> None:
    expected = os.environ.get("LEDGER_ADMIN_KEY", "")
    if not expected or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid admin key")


@app.get(
    "/v1/admin/reconciliation",
    response_model=Reconciliation,
    responses=ERRORS,
    dependencies=[Security(require_admin)],
)
@app.get(
    "/admin/reconciliation",
    response_model=Reconciliation,
    responses=ERRORS,
    dependencies=[Security(require_admin)],
)
def reconciliation(ledger: Ledger) -> Reconciliation:
    return Reconciliation.model_validate(asdict(reconcile(ledger.provider)))
