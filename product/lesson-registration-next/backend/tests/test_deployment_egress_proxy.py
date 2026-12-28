from unittest.mock import patch

from app.runtime_egress_proxy import allowed_hosts, destination, resolve_public


def test_only_exact_allowlisted_host_and_tls_port_are_accepted():
    hosts = allowed_hosts("login.example.com,site.example.com")
    assert destination("site.example.com:443", hosts) == ("site.example.com", 443)
    for value in ("sub.site.example.com:443", "site.example.com:80", "127.0.0.1:443",
                  "site.example.com:8443", "site.example.com@127.0.0.1:443"):
        try:
            destination(value, hosts)
        except ValueError:
            pass
        else:
            raise AssertionError(f"unsafe authority passed: {value}")


def test_proxy_allowlist_rejects_wildcards_and_empty_values():
    for value in ("", "*.example.com", "example.com,,site.com", "local..example"):
        try:
            allowed_hosts(value)
        except ValueError:
            pass
        else:
            raise AssertionError(f"unsafe host list passed: {value}")


def test_dns_resolution_is_pinned_and_mixed_private_results_fail_closed():
    public = [(2, 1, 6, "", ("8.8.8.8", 443))]
    with patch("app.runtime_egress_proxy.socket.getaddrinfo", return_value=public):
        assert resolve_public("example.com")[3] == ("8.8.8.8", 443)
    mixed = public + [(2, 1, 6, "", ("169.254.169.254", 443))]
    with patch("app.runtime_egress_proxy.socket.getaddrinfo", return_value=mixed):
        try:
            resolve_public("example.com")
        except ValueError:
            pass
        else:
            raise AssertionError("mixed public/private DNS answer passed")
