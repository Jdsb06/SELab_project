"""Configured admin and hashed merchant authentication."""

import os
import secrets
from typing import Annotated, cast

from fastapi import Depends, HTTPException, Request, Security

from app.api.contracts import admin_key, merchant_key
from app.extensions.merchants import MerchantService


def require_admin(key: Annotated[str, Security(admin_key)]) -> None:
    expected = os.environ.get("LEDGER_ADMIN_KEY", "")
    if not expected or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid admin key")


def get_merchants(request: Request) -> MerchantService:
    return cast(MerchantService, request.app.state.merchants)


Merchants = Annotated[MerchantService, Depends(get_merchants)]


def require_merchant(key: Annotated[str, Security(merchant_key)], service: Merchants) -> str:
    return service.authenticate(key)


Principal = Annotated[str, Depends(require_merchant)]
