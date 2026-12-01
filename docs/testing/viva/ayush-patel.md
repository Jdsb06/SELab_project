# Ayush Patel · Day 7 viva

1. Describe the SQLite rows that must agree once a transfer commits. Walk
   through the checkpoint just before commit and the state after SIGKILL.
2. Explain the D7-01 failure and fix. Identify what the runtime authorizer
   allows during a writer transaction and what the trusted migration connection
   needs to do during startup.
3. Explain why the currency check and integer range check occur before any
   observable transfer posting. Demonstrate the int64 maximum in INR and USD.
4. Reproduce a backup with SQLite's online backup API and explain why the
   restored provider can replay the original successful result.

[Defect log](../defect-log.md) · [Crash recovery](../../../tests/integration/test_day7_recovery.py) · [Backup regression](../../../tests/providers/test_day7_integrity.py)
