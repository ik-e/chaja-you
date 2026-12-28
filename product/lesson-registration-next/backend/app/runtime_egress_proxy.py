"""HTTPS-only, exact-host CONNECT relay for the isolated Browser Worker.

The browser has no routable egress network. This service is the only container
on both the internal browser network and the outbound network.
"""

from __future__ import annotations

import ipaddress
import os
import re
import select
import socket
import socketserver
import threading

_HOST = re.compile(r"^(?=.{1,253}$)[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$", re.I)
_MAX_HEADER = 16_384


def allowed_hosts(raw: str) -> frozenset[str]:
    items = [x.strip().lower().rstrip(".") for x in raw.split(",")]
    values = frozenset(items)
    if not values or any(not x or not _HOST.fullmatch(x) or ".." in x for x in items):
        raise ValueError("BROWSER_EGRESS_ALLOWED_HOSTS must contain exact DNS hostnames")
    return values


def destination(raw: str, hosts: frozenset[str]) -> tuple[str, int]:
    if raw.startswith("[") and "]" in raw:
        host, suffix = raw[1:].split("]", 1)
        if suffix != ":443":
            raise ValueError("only HTTPS CONNECT on port 443 is allowed")
    else:
        if raw.count(":") != 1:
            raise ValueError("invalid CONNECT authority")
        host, port = raw.rsplit(":", 1)
        if port != "443":
            raise ValueError("only HTTPS CONNECT on port 443 is allowed")
    host = host.lower().rstrip(".")
    if not _HOST.fullmatch(host) or host not in hosts:
        raise ValueError("CONNECT host is outside the exact allowlist")
    return host, 443


def resolve_public(host: str, resolver=None) -> tuple[str, int, int, tuple]:
    resolver = resolver or socket.getaddrinfo
    answers = resolver(host, 443, type=socket.SOCK_STREAM)
    if not answers:
        raise ValueError("host did not resolve")
    normalized = []
    for family, socktype, proto, _canon, sockaddr in answers:
        address = ipaddress.ip_address(sockaddr[0])
        if address.version == 6 and address.ipv4_mapped:
            address = address.ipv4_mapped
        if not address.is_global:
            raise ValueError("host resolves to a non-public address")
        normalized.append((family, socktype, proto, sockaddr))
    family, socktype, proto, sockaddr = normalized[0]
    return family, socktype, proto, sockaddr


class _Handler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            first = self.rfile.readline(_MAX_HEADER + 1).decode("ascii", "strict").strip()
            parts = first.split()
            if len(parts) != 3 or parts[0] != "CONNECT" or len(first) > _MAX_HEADER:
                self.wfile.write(b"HTTP/1.1 405 Method Not Allowed\r\nConnection: close\r\n\r\n")
                return
            while True:
                line = self.rfile.readline(_MAX_HEADER + 1)
                if not line or len(line) > _MAX_HEADER:
                    return
                if line in (b"\r\n", b"\n"):
                    break
            host, _port = destination(parts[1], self.server.hosts)
            family, socktype, proto, sockaddr = resolve_public(host)
            # Connect to the validated numeric result, never resolve the name a second time.
            upstream = socket.socket(family, socktype, proto)
            upstream.settimeout(10)
            upstream.connect(sockaddr)
            self.wfile.write(b"HTTP/1.1 200 Connection Established\r\n\r\n")
            self.wfile.flush()
            self._relay(upstream)
        except (ValueError, UnicodeError, OSError):
            try:
                self.wfile.write(b"HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n")
            except OSError:
                pass

    def _relay(self, upstream):
        try:
            sockets = [self.connection, upstream]
            while True:
                readable, _, exceptional = select.select(sockets, [], sockets, 120)
                if exceptional or not readable:
                    return
                for source in readable:
                    data = source.recv(65_536)
                    if not data:
                        return
                    target = upstream if source is self.connection else self.connection
                    target.sendall(data)
        finally:
            upstream.close()


class ProxyServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = False
    daemon_threads = True

    def __init__(self, address, hosts):
        self.hosts = hosts
        super().__init__(address, _Handler)


def main():
    hosts = allowed_hosts(os.environ.get("BROWSER_EGRESS_ALLOWED_HOSTS", ""))
    server = ProxyServer(("0.0.0.0", 3128), hosts)
    server.serve_forever(poll_interval=0.25)


if __name__ == "__main__":
    main()
