# WAL concurrency verification — 2026-11-24

Runtime: Python 3.12.13, SQLite 3.51.2, Linux 7.0.0-43-generic (x86_64). Code commit: `e663821db7830083e24a85eb6a32ffc181452f01`.

Command: `python -m scripts.run_concurrency`. Each row uses a new temporary file-backed SQLite database in WAL mode, with eight deterministic workers and one connection per request. The writer timeout is 5000 ms total, the start barrier is 5 s, the result timeout is 15 s, and the batch deadline is 45 s. Client retries: 0. The same-key workload submits eight calls with identical keys and payloads. Amounts and totals are in INR minor units.

| Workload | Mode | Seconds | Result counts | Transfers | Expected balances | Actual balances | Debits / credits | Negative wallets | Result |
| --- | --- | ---: | --- | ---: | --- | --- | --- | ---: | --- |
| competing-debits | threads | 0.098 | 201=5, insufficient_funds=3 | 5 | (0, 1000) | (0, 1000) | 1000 / 1000 | 0 | PASS |
| concurrent-credits | threads | 0.072 | 201=8 | 8 | (800, 0, 0, 0, 0, 0, 0, 0, 0) | (800, 0, 0, 0, 0, 0, 0, 0, 0) | 800 / 800 | 0 | PASS |
| mixed | threads | 0.069 | 201=8 | 8 | (800, 1200) | (800, 1200) | 600 / 600 | 0 | PASS |
| same-key | threads | 0.031 | 201=8 | 1 | (750, 250) | (750, 250) | 250 / 250 | 0 | PASS |
| competing-debits | processes | 0.395 | 201=5, insufficient_funds=3 | 5 | (0, 1000) | (0, 1000) | 1000 / 1000 | 0 | PASS |
| concurrent-credits | processes | 0.349 | 201=8 | 8 | (800, 0, 0, 0, 0, 0, 0, 0, 0) | (800, 0, 0, 0, 0, 0, 0, 0, 0) | 800 / 800 | 0 | PASS |
| mixed | processes | 0.414 | 201=8 | 8 | (800, 1200) | (800, 1200) | 600 / 600 | 0 | PASS |
| same-key | processes | 0.358 | 201=8 | 1 | (750, 250) | (750, 250) | 250 / 250 | 0 | PASS |
