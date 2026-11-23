"""Day 3 service boundary: transfer, seed, reverse, reconcile and extension services.

All mutators share a single repository transaction with IdempotencyStore and
EventOutbox. No domain operations are implemented in the design stage.
"""
