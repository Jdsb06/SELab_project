# Api error catalog

```text
docs/api/contract.md |  6 +++---
 docs/api/errors.md   | 29 +++++++++++++++++++++++++++++
 2 files changed, 32 insertions(+), 3 deletions(-)
```

## 1. What changed

The API contract links a catalog of the stable problem codes, HTTP statuses, request IDs and appropriate client actions. It distinguishes a successful scan that found a mismatch from a scan failure.

## 2. Why

NFR-3 and SE-7 require clear validation and API behavior. HTTP status alone is too coarse for a client deciding whether `409` represents contention, a different payload or a financial rejection. Listing stable codes gives clients the appropriate handling path.

## 3. How it works

Use the HTTP status for broad classification, then inspect the problem `code`. Save the request ID for diagnosis. For a successful reconciliation response, separately inspect its `status` and discrepancies.

## 4. How it was verified

`pytest -q tests/security/test_core_api.py tests/integration/test_reconciliation.py tests/integration/test_merchant_closeout.py` passed 25 tests. Compared the catalog to the live handler mappings in `app/main.py`. `python -m tools.check_docs` verified the cross-links.

## 5. Risks, edge cases, and what could break

An unexpected failure at the hosting layer can produce a response outside the application problem format. Code-guided behavior applies to the handled API responses documented here.

## 6. Rollback / how to revert safely

Revert this documentation commit to remove the catalog and restore the prior contract paragraph. The response schema and error handlers are independent of the catalog.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-3, SE-7, FR-5 | [#8](https://github.com/Jdsb06/SELab_project/issues/8), [#31](https://github.com/Jdsb06/SELab_project/issues/31) | PENDING-HUMAN: Link the operator guide review. | [API security](../../tests/security/test_core_api.py), [reconciliation failures](../../tests/integration/test_reconciliation.py) | [local-check](../../skills/local-check/SKILL.md) | PENDING-HUMAN: Record client handling of a problem response and a reconciliation mismatch. |

## 8. Suggested owner and Conventional Commit message

Suggested owner B with D checking the API documentation. Commit `docs(api): publish the ledger error catalog`.
