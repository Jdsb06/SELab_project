# Docker sqlite path

```text
Dockerfile             | 6 ++++--
 scripts/smoke-image.sh | 7 ++++++-
 2 files changed, 10 insertions(+), 3 deletions(-)
```

## 1. What changed

Configure the image to store SQLite and WAL files in a directory owned by UID 10001. Extend the image smoke test to create and read a wallet.

## 2. Why

Day 3 startup runs migrations. The previous image configuration resolved its default database under the root-owned application directory and failed as a non-root user.

## 3. How it works

Build-time installation creates /var/lib/ledger with owner 10001. The image sets LEDGER_DATABASE to the file under that directory and keeps the existing non-root runtime user.

## 4. How it was verified

Used the failed post-merge Docker run as the regression baseline and checked shell syntax locally. The hosted image smoke exercises startup and a database write and read.

## 5. Risks, edge cases, and what could break

If a deployment overrides the database path or mounts a volume, the configured path still needs to be writable by UID 10001.

## 6. Rollback / how to revert safely

Keep the data directory and database if reverting an image. A rollback to the old image needs an explicit writable database path. Preserve the database and WAL together.

## 7. Traceability row

| Requirement | Issue | Evidence |
| --- | --- | --- |
| NFR-6, TQ-8 | [#63](https://github.com/Jdsb06/SELab_project/issues/63) | [Failed main run](https://github.com/Jdsb06/SELab_project/actions/runs/45450945343), [Docker smoke](../../scripts/smoke-image.sh) |

## 8. Suggested owner and Conventional Commit message

Jdsb06. Commit subject `fix(docker): give SQLite a writable data directory`.
