import http.client
import socket
import ssl
from time import monotonic
from unittest.mock import MagicMock, patch

import pytest

from app.providers.webhook_transport import (
    PublicHTTPSConnection,
    PublicWebhookTransport,
    https_target,
)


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


def test_transport_closes_the_connection_after_a_malformed_http_response() -> None:
    public = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
    connection = MagicMock()
    connection.getresponse.side_effect = http.client.BadStatusLine("fixture")
    with (
        patch("socket.getaddrinfo", return_value=[public]),
        patch("app.providers.webhook_transport.PublicHTTPSConnection", return_value=connection),
        pytest.raises(OSError, match="invalid HTTP response"),
    ):
        PublicWebhookTransport().send("https://receiver.example/?test=1", b"{}", {}, 3)
    connection.request.assert_called_once_with("POST", "/?test=1", body=b"{}", headers={})
    connection.close.assert_called_once()


def test_transport_validates_body_size_and_requires_a_dns_answer() -> None:
    with patch("socket.getaddrinfo", return_value=[]) as resolver:
        with pytest.raises(ValueError, match="configured limit"):
            PublicWebhookTransport().send("https://receiver.example/", b"a" * 32_769, {}, 3)
        resolver.assert_not_called()
        with pytest.raises(ValueError, match="no matching address|disallowed"):
            PublicWebhookTransport().send("https://receiver.example/", b"{}", {}, 3)


@pytest.mark.parametrize("tls_error", [False, True])
def test_public_connection_sets_tls_hostname_and_handles_handshake_failure(tls_error: bool) -> None:
    with patch("socket.create_connection") as connect, patch("ssl.create_default_context") as tls:
        connection = PublicHTTPSConnection("receiver.example", "93.184.216.34", monotonic() + 3)
        raw = connect.return_value
        if tls_error:
            tls.return_value.wrap_socket.side_effect = ssl.SSLError("fixture")
            with pytest.raises(ssl.SSLError):
                connection.connect()
            raw.close.assert_called_once()
        else:
            connection.connect()
            assert connection.sock is tls.return_value.wrap_socket.return_value
            raw.close.assert_not_called()
        tls.return_value.wrap_socket.assert_called_once_with(
            raw, server_hostname="receiver.example"
        )
        assert connect.call_args.args[0] == ("93.184.216.34", 443)
    expired = PublicHTTPSConnection("receiver.example", "93.184.216.34", monotonic() - 1)
    with pytest.raises(TimeoutError, match="timed out"):
        expired.remaining()
