"""Direct HTTPS transport for webhooks with public-address validation and pinning."""

import http.client
import ipaddress
import re
import socket
import ssl
from time import monotonic
from urllib.parse import SplitResult, urlsplit

from app.providers.interfaces import WebhookTransport


def public_address(value: str) -> bool:
    address = ipaddress.ip_address(value)
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped is not None:
        address = address.ipv4_mapped
    if isinstance(address, ipaddress.IPv6Address) and (
        address.sixtofour is not None
        or address.teredo is not None
        or address in ipaddress.IPv6Network("64:ff9b::/96")
    ):
        return False
    return address.is_global and not (
        address.is_multicast or address.is_reserved or address.is_link_local
    )


def https_target(url: str) -> SplitResult:
    if not url.isascii() or any(ord(character) < 33 or ord(character) > 126 for character in url):
        raise ValueError("Use a valid HTTPS webhook URL")
    if "\\" in url:
        raise ValueError("Use a valid HTTPS webhook URL")
    target = urlsplit(url)
    host = target.hostname
    if (
        target.scheme != "https"
        or not host
        or target.username is not None
        or target.password is not None
        or target.fragment
        or target.port not in (None, 443)
    ):
        raise ValueError("Use a public HTTPS webhook URL on port 443")
    try:
        global_ip = public_address(host)
    except ValueError:
        labels = host.rstrip(".").split(".")
        if len(labels) < 2 or not all(
            re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label) for label in labels
        ):
            raise ValueError("Use a fully qualified webhook host") from None
    else:
        if not global_ip:
            raise ValueError("Use a public webhook address")
    return target


class PublicHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, host: str, ip: str, deadline: float) -> None:
        self.tls_context = ssl.create_default_context()
        super().__init__(host, port=443, context=self.tls_context)
        self.ip = ip
        self.deadline = deadline

    def remaining(self) -> float:
        seconds = self.deadline - monotonic()
        if seconds <= 0:
            raise TimeoutError("Webhook timed out")
        return seconds

    def connect(self) -> None:
        sock = socket.create_connection((self.ip, 443), timeout=self.remaining())
        try:
            sock.settimeout(self.remaining())
            self.sock = self.tls_context.wrap_socket(sock, server_hostname=self.host)
            self.sock.settimeout(self.remaining())
        except BaseException:
            sock.close()
            raise


class PublicWebhookTransport(WebhookTransport):
    def send(self, url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        if len(body) > 32_768:
            raise ValueError("Webhook payload exceeds the configured limit")
        deadline = monotonic() + timeout
        target = https_target(url)
        host = target.hostname
        assert host is not None
        addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        approved = [str(address[4][0]) for address in addresses]
        if not approved or not all(public_address(ip) for ip in approved):
            raise ValueError("Webhook host resolved to a disallowed address")
        path = (target.path or "/") + (f"?{target.query}" if target.query else "")
        connection = PublicHTTPSConnection(host, approved[0], deadline)
        try:
            connection.request("POST", path, body=body, headers=headers)
            if connection.sock is not None:
                connection.sock.settimeout(connection.remaining())
            return connection.getresponse().status
        except http.client.HTTPException:
            raise OSError("Webhook returned an invalid HTTP response") from None
        finally:
            connection.close()
