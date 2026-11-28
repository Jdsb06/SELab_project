import socket
from unittest.mock import MagicMock, patch

import pytest

from app.providers.webhook_transport import PublicWebhookTransport, https_target


@pytest.mark.parametrize(
    "url",
    [
        "http://receiver.example/events",
        "https://receiver.example:8443/events",
        "https://receiver.example/events#fragment",
        "https://127.0.0.1/events",
        "https://[::1]/events",
    ],
)
def test_ineligible_webhook_targets_are_rejected(url: str) -> None:
    with pytest.raises(ValueError):
        https_target(url)


def test_transport_rejects_dns_with_nonpublic_answers_before_connecting() -> None:
    public = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
    private = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))
    with (
        patch("socket.getaddrinfo", return_value=[public, private]),
        patch("app.providers.webhook_transport.PublicHTTPSConnection") as connection,
        pytest.raises(ValueError, match="disallowed"),
    ):
        PublicWebhookTransport().send("https://receiver.example/events", b"{}", {}, 3)
    connection.assert_not_called()


def test_transport_pins_public_address_and_does_not_follow_redirects() -> None:
    public = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
    connection = MagicMock()
    connection.getresponse.return_value.status = 302
    with (
        patch("socket.getaddrinfo", return_value=[public]),
        patch(
            "app.providers.webhook_transport.PublicHTTPSConnection", return_value=connection
        ) as connect,
    ):
        assert PublicWebhookTransport().send("https://receiver.example/events", b"{}", {}, 3) == 302
    assert connect.call_args.args[:2] == ("receiver.example", "93.184.216.34")
    connection.request.assert_called_once_with("POST", "/events", body=b"{}", headers={})
    connection.close.assert_called_once()
