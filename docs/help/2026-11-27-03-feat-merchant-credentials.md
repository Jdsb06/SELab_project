# Merchant credentials and activation

## 1. What changed

Implemented local merchant provisioning, atomic credential rotation, repeatable revocation, hashed-key authentication, merchant profile and admin metadata routes. Added typed provider ports, SQLite adapter methods, allowlisted extension configuration, CLI and regenerated OpenAPI. Removed the proposed raw-key-issuing HTTP endpoint.

## 2. Why

EXT-1 and NFR-3 require owner-scoped credentials, hashes at rest and no secrets in responses. SE-6 requires persistence through ports. Raw HTTP credential issuance was rejected because the amendment requires metadata-only responses and an approved local workflow; keeping keys in the environment avoids writing them to repository files.

## 3. How it works

An operator supplies a random mk_ credential to the local CLI. The service validates and hashes it, then inserts merchant identity, account and key metadata in one provider write. Authentication resolves the live key digest to its stored owner. The HTTP principal cannot be replaced by request fields. Rotation inserts a new digest and revokes the old key atomically; disabled extension routes return 404 before authentication.

## 4. How it was verified

Red: pytest tests/integration/test_merchants.py -q failed collection because extension configuration did not exist. Green: the same suite passed 15 tests. make check passed 201 tests with 95.67% coverage, Ruff and strict mypy. OpenAPI drift and all existing core tests passed. No threshold or test skip was introduced.

## 5. Risks, edge cases, and what could break

Operators must generate high-entropy keys and keep the environment private. SHA-256 is used for random bearer credentials, not passwords. Unknown extensions fail startup. Proposed payment and delivery routes remain unavailable until their implementation. Revocation prevents later authentication; requests already authenticated retain their request-time principal.

## 6. Rollback / how to revert safely

Disable merchants at startup to hide its routes without deleting committed history. Revert the code commit if required; no migration was added. Preserve the database and credential metadata for audit. Do not restore revoked keys or expose raw secrets while diagnosing access.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-1, NFR-3, NFR-5, SE-6, TQ-8 | #38 | Pending human review of this task branch | Red: pytest tests/integration/test_merchants.py -q failed collection because extension configuration did not exist. Green: the same suite passed 15 tests. make check passed 201 tests with 95.67% coverage, Ruff and strict mypy. OpenAPI drift and all existing core tests passed. No threshold or test skip was introduced. | local-check | PENDING-HUMAN: Distill merchant credentials and activation decisions and record the significant AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A. Conventional Commit: `feat(merchant): provision and authenticate scoped credentials`. Ownership is proposed; the actual commit author remains the configured operator. A teammate must independently review this AI-assisted change and explain its behavior during the live walkthrough.
