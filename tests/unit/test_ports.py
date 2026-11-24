"""Provider contracts remain abstract until Day 3 supplies real adapters."""

import pytest

from app.providers.interfaces import (
    Clock,
    EventOutbox,
    IdempotencyStore,
    IdGenerator,
    LedgerRepository,
    WebhookTransport,
)


@pytest.mark.parametrize(
    "port", [LedgerRepository, IdempotencyStore, Clock, IdGenerator, EventOutbox, WebhookTransport]
)
def test_unimplemented_ports_cannot_be_instantiated(port: type[object]) -> None:
    with pytest.raises(TypeError):
        port()
