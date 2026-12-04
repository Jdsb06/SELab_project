# Constrain opentelemetry api

```text
pyproject.toml | 7 ++++++-
 1 file changed, 6 insertions(+), 1 deletion(-)
```

## 1. What changed

`pyproject.toml` constrains the OpenTelemetry API dependency to versions 1.44 and 1.45.

## 2. Why

FastAPI 0.165.1 passes positional arguments to the logging API that OpenTelemetry 1.46.0 made keyword-only. Fresh installs returned HTTP 500 before requests reached ledger handlers. This prevented the startup and smoke checks required by NFR-6 and TQ-5.

## 3. How it works

Development setup and Docker builds install the project from the same dependency metadata. Both resolve to OpenTelemetry API 1.45.3 with the current package index.

## 4. How it was verified

Both tests in `tests/integration/test_health.py` failed with FastAPI 0.165.1 and OpenTelemetry API 1.46.0. Both passed with OpenTelemetry API 1.45.3.

## 5. Risks, edge cases, and what could break

A future FastAPI release may require a newer OpenTelemetry API. Verify the health tests and Docker smoke before widening the range.

## 6. Rollback / how to revert safely

Revert the dependency change once a compatible FastAPI release is verified. No database migration is involved.

## 7. Traceability row

NFR-6 and TQ-5 → [push CI issue #21](https://github.com/Jdsb06/SELab_project/issues/21) → `tests/integration/test_health.py` → `local-check`. PENDING-HUMAN: Record the dependency failure and verification in the team vault.

## 8. Suggested owner and Conventional Commit message

Suggested owner A (Ayush Patel). Commit with `fix(deps): constrain OpenTelemetry API for FastAPI`.
