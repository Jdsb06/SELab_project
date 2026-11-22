# Repository scaffold

## 1. What changed

Added the FastAPI application, HTTP integration tests, Python package configuration, Make targets, and repository directories. GET /health returns a small JSON status. There are no schema migrations or database tables.

## 2. Why

NFR-6 requires a reproducible start and verification path. SE-6 needs clear API, domain, provider, and extension boundaries. A synthetic wallet endpoint would require financial behavior before Stage 2 design. A read-only health route can exercise the HTTP stack with zero application configuration.

## 3. How it works

Make creates a Python 3.12 virtual environment and installs the project in editable mode. Uvicorn loads `app.main:app`. FastAPI dispatches a GET to the health handler and serializes its status dictionary. The integration tests send requests through the ASGI application and assert the JSON contract and method restriction.

## 4. How it was verified

Run `make setup`, `make check`, and `make build`. Expect two passing health tests, a coverage report, and a wheel in `dist/`. Start `make run` and call `curl --fail http://127.0.0.1:8000/health` for a live HTTP check.

## 5. Risks, edge cases, and what could break

The health endpoint measures HTTP liveness. Future readiness checks will need a separate decision about provider dependencies. The development server binds to loopback and port 8000 may already be occupied.

## 6. Rollback / how to revert safely

Before sharing the branch, discard the branch if the scaffold is rejected. Once reviewed and integrated, revert dependent Day 1 changes in reverse order before removing this scaffold. The health route has no persistent data to recover.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-6, SE-6 | [#11](https://github.com/Jdsb06/SELab_project/issues/11), [#30](https://github.com/Jdsb06/SELab_project/issues/30) | [Day 1 PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Achore%2Frepo-scaffold) | tests/integration/test_health.py | local-check (Stage 2) | PENDING-HUMAN: Document the Day 1 runtime and health verification. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can demonstrate the HTTP request and explain the directory boundaries. Commit message `chore: scaffold the ledger service`.
