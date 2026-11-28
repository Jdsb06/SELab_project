"""HTTP composition and redacted problem responses for the ledger."""

import os
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from dataclasses import asdict
from pathlib import Path
from time import monotonic
from uuid import uuid4

from fastapi import FastAPI, Request, Response, Security
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.staticfiles import StaticFiles

from app.api.auth import require_admin
from app.api.contracts import ERRORS, Ledger, Reconciliation, router
from app.application.ledger import LedgerError, LedgerService
from app.application.reconciliation import ReconciliationFailed, reconcile
from app.extensions.config import ExtensionConfig, feature_for_path
from app.extensions.history import HistoryService
from app.extensions.history_api import router as history_router
from app.extensions.merchant_api import router as merchant_router
from app.extensions.merchants import MerchantService
from app.extensions.observability import ExtensionLimits, configure_request_logging, record_request
from app.extensions.payment_api import router as payment_router
from app.extensions.payments import PaymentService
from app.extensions.payout_api import router as payout_router
from app.extensions.payouts import PayoutService
from app.extensions.webhook_api import router as webhook_router
from app.extensions.webhooks import WebhookService
from app.providers.interfaces import DatabaseBusy, StorageError
from app.providers.sqlite import SQLiteProvider


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    application.state.extensions = ExtensionConfig.parse(
        os.environ.get("LEDGER_EXTENSIONS", ""), os.environ.get("LEDGER_PLATFORM_FEE_BPS", "0")
    )
    application.state.extension_limits = (
        ExtensionLimits(os.environ.get("LEDGER_EXTENSION_REQUESTS_PER_MINUTE", "120"))
        if "observability" in application.state.extensions.enabled
        else None
    )
    if application.state.extension_limits is not None:
        configure_request_logging()
    flag = os.environ.get("EXT_DASHBOARD", "false")
    if flag not in ("true", "false"):
        raise ValueError("EXT_DASHBOARD must be true or false")
    application.state.dashboard_enabled = flag == "true"
    application.state.dashboard_dir = os.environ.get(
        "LEDGER_DASHBOARD_DIR",
        str(
            Path(__file__).parent / "static"
            if (Path(__file__).parent / "static").is_dir()
            else Path(__file__).resolve().parent.parent / "frontend" / "dist"
        ),
    )
    provider = SQLiteProvider(
        os.environ.get("LEDGER_DATABASE", "ledger.sqlite"),
        deliver_webhooks="webhooks" in application.state.extensions.enabled,
    )
    provider.initialize()
    application.state.ledger = LedgerService(provider)
    application.state.webhooks = WebhookService(provider)
    application.state.history = HistoryService(provider)
    application.state.payouts = PayoutService(provider)
    application.state.merchants = MerchantService(provider)
    application.state.payments = PaymentService(
        provider, fee_bps=application.state.extensions.fee_bps
    )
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
app.include_router(merchant_router)
app.include_router(payment_router)
app.include_router(payout_router)
app.include_router(history_router)
app.include_router(webhook_router)


@app.middleware("http")
async def request_context(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    started = monotonic()
    request.state.request_id = f"req_{uuid4().hex}"
    media_type = request.headers.get("content-type", "").partition(";")[0].strip().lower()
    feature = feature_for_path(request.url.path.rstrip("/"))
    limits = request.app.state.extension_limits
    rate_limited_feature = feature is not None and feature in request.app.state.extensions.enabled
    retry = None
    if rate_limited_feature and limits is not None:
        retry = limits.charge(request.client.host if request.client else "", started)
    dashboard_path = request.url.path == "/app" or request.url.path.startswith("/app/")
    if dashboard_path and not request.app.state.dashboard_enabled:
        response: Response = problem(request, 404, "not_found", "Not found")
    elif feature and feature not in request.app.state.extensions.enabled:
        response = problem(request, 404, "not_found", "Not found")
    elif retry is not None:
        response = problem(request, 429, "rate_limited", "Extension request limit reached")
        response.headers["Retry-After"] = str(retry)
    elif (
        request.method == "POST"
        and request.url.path.rstrip("/") in {"/v1/wallets", "/v1/transfers"}
        and media_type != "application/json"
    ):
        response = problem(request, 400, "invalid_request", "Expected application/json")
    else:
        response = await call_next(request)
    if dashboard_path:
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; font-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
    if feature and rate_limited_feature and limits is not None:
        record_request(
            feature,
            request.method,
            response.status_code,
            request.state.request_id,
            monotonic() - started,
        )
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
        "refund_limit": 409,
        "invalid_state": 409,
        "invalid_api_key": 401,
        "forbidden": 403,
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


@app.get("/app", include_in_schema=False)
@app.get("/app/{asset:path}", include_in_schema=False)
async def dashboard(request: Request, asset: str = "") -> Response:
    static = StaticFiles(directory=request.app.state.dashboard_dir, html=True, check_dir=False)
    return await static.get_response(asset or "index.html", request.scope)
