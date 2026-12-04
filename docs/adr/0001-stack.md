# 0001. Python runtime and API stack

- Status: Accepted technical design
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

The Day 1 app already uses FastAPI. SRS TBD-1 requires supported versions and reproducible startup; the team needs typed contracts and isolated tests.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Python 3.12 + FastAPI; Python + Flask; Node + Express.

## Decision outcome

Keep Python >=3.12,<3.13, FastAPI >=0.115,<1, Pydantic v2 transitively and uvicorn >=0.34,<1. Use stdlib sqlite3, pytest, Ruff, mypy and Hatchling. Pin exact resolved versions in release evidence; CI installs the declared supported ranges. The OpenAPI snapshot is reviewed independently from skeleton changes.

## Consequences

Reuses Day 1 tooling and generates typed schema. Supported ranges can drift, so schema comparison and release environment capture are mandatory. TBD-1 runtime closed; ID and configuration details live in docs/api/contract.md and README.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/local-setup-health]] ([local setup and health verification](../../brain/resources/local-setup-health.md)) records how the supported Python runtime starts the API and how to verify liveness and run a separate ledger smoke check.
