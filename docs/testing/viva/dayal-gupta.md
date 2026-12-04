# Dayal Gupta · Day 7 viva

1. Walk through the two possible outcomes of changing a transfer payload while a
   first attempt races for the same key. Identify the durable record that
   guarantees the losing attempt leaves balances unchanged.
2. Explain why a failed transfer can reuse its key and why a successful result
   survives a process restart. Show a test that covers both.
3. Explain the D7-01 failure and fix. Show why the scratch DDL regression failed
   before the runtime authorizer and why migration tests still pass after it.
4. Which mutation survives the final sweep? Explain its effect on the
   double-entry predicate and the denominator.

[Defect log](../defect-log.md) · [Retry and reversal tests](../../../tests/integration/test_day7_matrices.py) · [Mutation results](../results/mutation-2026-11-30.md)
