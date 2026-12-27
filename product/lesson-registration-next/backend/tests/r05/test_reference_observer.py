"""Real isolated Playwright S01 passive inspection, no external request."""

import pytest
from app.adapters.browser.reference_observer import inspect_reference
from app.services.operations.digest import canonical_digest
from app.services.reference.service import ReferenceSnapshot
from playwright.sync_api import Error, sync_playwright

URL = "https://fixture.invalid/form"


def test_reference_observer_exact_scope_no_browser_profile_no_interaction(monkeypatch):
    reference = {
        "version": 1,
        "pages": [
            {
                "page_url": URL,
                "items": [
                    {"locator": {"fixed": "css=#title"}},
                    {"locator": {"fixed": "css=#missing"}},
                    {"locator": {"fixed": "css=.duplicate"}},
                    {"locator": {"pattern": "#id-{id}"}},
                    {"locator": {"fixed": "css=#conditional"}, "condition": ["click"]},
                ],
            },
            {"page_url": "https://fixture.invalid/edit/{id}", "items": []},
            {"page_url": "https://other.invalid/form", "items": []},
        ],
    }
    base = ReferenceSnapshot(
        1, 1, 1, canonical_digest(reference), reference, "https://fixture.invalid"
    )
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        requests = []

        class FixtureBrowser:
            def new_context(self, **kwargs):
                assert kwargs == {"service_workers": "block", "accept_downloads": False}
                context = browser.new_context(**kwargs)
                original = context.route

                def add_route(pattern, handler):
                    # Fulfill only the pinned fixture doc; all else exercises the real guard.
                    def wrapped(route):
                        requests.append((route.request.method, route.request.url))
                        if route.request.url == URL:
                            route.fulfill(
                                status=200,
                                content_type="text/html",
                                body="<input id=title><div class=duplicate></div><div class=duplicate></div><script>try{const x=new XMLHttpRequest();x.open('POST','/write',false);x.send('no');}catch(e){}</script>",
                            )
                        else:
                            handler(route)

                    return original(pattern, wrapped)

                monkeypatch.setattr(context, "route", add_route)
                return context

        try:
            result = inspect_reference(
                FixtureBrowser(),
                base,
                frozenset({URL, "https://other.invalid/form", "https://fixture.invalid/edit/{id}"}),
            )
            assert result.status == "partial"
            first, *others = result.pages
            assert first.status == "observed" and [f.match for f in first.items] == [
                "unique",
                "missing",
                "multiple",
                "unobserved",
                "unobserved",
            ]
            assert all(p.status == "unobserved" for p in others)
            assert requests[0] == ("GET", URL)
            assert ("POST", "https://fixture.invalid/write") in requests
            assert all(url in {URL, "https://fixture.invalid/write"} for method, url in requests)
            assert first.items[0].control_type == "input"
        finally:
            browser.close()


def test_worker_reference_inspection_is_private_and_explicitly_pinned(tmp_path):
    from app.adapters.platform_seed import load_seeds
    from app.browser_worker import create_browser_worker_app
    from fastapi.testclient import TestClient

    token = "local-test-worker-token-with-at-least-32-bytes"
    seed = load_seeds()[0]
    payload = {
        "platform_id": 1,
        "row_id": 1,
        "version": seed.reference["version"],
        "digest": canonical_digest(seed.reference),
        "homepage_url": seed.homepage_url,
    }
    env = {"BROWSER_WORKER_TOKEN": token, "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles")}
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(create_browser_worker_app(env)) as client:
        assert client.post("/internal/v1/reference/inspect", json=payload).status_code == 404
        assert (
            client.post("/internal/v1/reference/inspect", json=payload, headers=headers).status_code
            == 409
        )
    env["BROWSER_REFERENCE_PUBLIC_PAGES"] = "https://other.invalid/"
    with TestClient(create_browser_worker_app(env)) as client:
        assert (
            client.post("/internal/v1/reference/inspect", json=payload, headers=headers).status_code
            == 409
        )
        assert (
            client.post(
                "/internal/v1/reference/inspect",
                json={**payload, "digest": "b" * 64},
                headers=headers,
            ).status_code
            == 409
        )
        assert (
            client.post(
                "/internal/v1/reference/inspect", json={**payload, "account_id": 1}, headers=headers
            ).status_code
            == 422
        )
