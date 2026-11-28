"""Metadata-only merchant and administrative credential HTTP boundaries."""

from fastapi import APIRouter, Security

from app.api.auth import Merchants, Principal, require_admin
from app.api.contracts import DTO, ERRORS, EXTENSION_RATE_LIMIT, Account, Identifier
from app.providers.merchants import Credential

router = APIRouter(prefix="/v1", responses=EXTENSION_RATE_LIMIT)


class MerchantView(DTO):
    id: Identifier
    name: str
    accounts: list[Account]


@router.get("/merchants/{merchant_id}", response_model=MerchantView, responses=ERRORS)
def merchant(merchant_id: Identifier, principal: Principal, service: Merchants) -> MerchantView:
    return MerchantView.model_validate(service.profile(principal, merchant_id))


@router.get(
    "/admin/api-keys",
    response_model=list[Credential],
    responses=ERRORS,
    dependencies=[Security(require_admin)],
)
def credentials(merchant_id: Identifier, service: Merchants) -> list[Credential]:
    return service.credentials(merchant_id)


@router.delete(
    "/admin/api-keys/{key_id}",
    status_code=204,
    responses=ERRORS,
    dependencies=[Security(require_admin)],
)
def revoke(key_id: Identifier, service: Merchants) -> None:
    service.revoke(key_id)
