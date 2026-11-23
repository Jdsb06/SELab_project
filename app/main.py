"""Design-stage API: health, authenticated empty reconciliation and 501 skeletons."""

import os
import secrets
from typing import Annotated

from fastapi import FastAPI, HTTPException, Request, Security
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.contracts import ERRORS, Reconciliation, admin_key, router

app = FastAPI(
    title="Financial Ledger and Digital Wallet API",
    version="0.2.0",
    description="Stage 2 contract. Business endpoints return 501 until Day 3.",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.include_router(router)


@app.exception_handler(HTTPException)
async def problem(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        media_type="application/problem+json",
        content={
            "type": "about:blank",
            "title": str(exc.detail),
            "status": exc.status_code,
            "detail": str(exc.detail),
            "instance": request.url.path,
            "code": {
                401: "invalid_api_key",
                403: "forbidden",
                422: "validation_error",
                501: "not_implemented",
            }.get(exc.status_code, "http_error"),
            "request_id": "design-stub",
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_problem(request: Request, exc: RequestValidationError) -> JSONResponse:
    response = await problem(request, HTTPException(422, "Invalid request"))
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def require_admin(key: Annotated[str, Security(admin_key)]) -> None:
    expected = os.environ.get("LEDGER_ADMIN_KEY", "")
    if not expected or not secrets.compare_digest(key, expected):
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
def reconciliation() -> Reconciliation:
    """Empty-state fixture only; does not inspect or reconcile a database."""
    return Reconciliation(
        status="ok",
        account_count=0,
        transaction_count=0,
        mismatches=[],
        debit_totals={},
        credit_totals={},
        wallet_comparisons=[],
    )
