"""Exact current Reference over authenticated private IPC, without site traffic."""

from contextlib import contextmanager
from copy import deepcopy
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from app.adapters.browser.reference_observer import ReferenceInspection
from app.adapters.browser.worker_client import BrowserWorkerClient
from app.adapters.platform_seed import load_seeds
from app.browser_worker import create_browser_worker_app
from app.services.operations.digest import canonical_digest
from app.services.reference.service import ReferenceSnapshot
from fastapi.testclient import TestClient


def test_current_reference_inspection_validated_in_both_ends(monkeypatch, tmp_path):
    import playwright.sync_api
    from app.adapters.browser import reference_observer

    token = "local-test-worker-token-with-at-least-32-bytes"
    seed = next(s for s in load_seeds() if s.homepage_url == "https://kmong.com")
    current = deepcopy(seed.reference)
    current["version"] += 1
    page = current["pages"][0]
    url = page["page_url"]
    page["items"].append({"locator": {"fixed": "css=#new-public-control"}})
    digest = canonical_digest(current)
    snapshot = ReferenceSnapshot(1, 2, current["version"], digest, current, seed.homepage_url)
    calls = []
    launches = []

    class FakeBrowser:
        def close(self):
            pass

    def launch(**kwargs):
        launches.append(kwargs)
        return FakeBrowser()

    @contextmanager
    def fake_playwright():
        yield SimpleNamespace(chromium=SimpleNamespace(launch=launch))

    def inspect(browser, base, urls, **kwargs):
        assert (
            base.reference == current
            and base.digest == digest
            and base.version == current["version"]
        )
        assert base.row_id == 2 and urls == frozenset({url})
        calls.append(base)
        return ReferenceInspection(
            base.platform_id, base.version, base.digest, datetime.now(UTC), ()
        )

    monkeypatch.setattr(playwright.sync_api, "sync_playwright", fake_playwright)
    monkeypatch.setattr(reference_observer, "inspect_reference", inspect)
    env = {
        "BROWSER_WORKER_TOKEN": token,
        "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
        "BROWSER_REFERENCE_PUBLIC_PAGES": url + ",https://other.invalid/",
    }
    headers = {"Authorization": f"Bearer {token}"}
    path = "/internal/v1/reference/inspect"
    with TestClient(create_browser_worker_app(env)) as client:
        worker = BrowserWorkerClient("http://worker.invalid", token, {}, lambda _: False)

        def rpc(route, body, **_):
            response = client.post(route, json=body, headers=headers)
            assert response.status_code == 200, response.text
            return response.json()

        monkeypatch.setattr(worker, "_call", rpc)
        result = worker.inspect_reference(snapshot)
        assert (
            result["status"] == "partial"
            and result["digest"] == digest
            and len(calls) == len(launches) == 1
        )
        payload = {
            "platform_id": 1,
            "row_id": 2,
            "version": current["version"],
            "digest": digest,
            "homepage_url": seed.homepage_url,
            "reference": current,
        }
        assert client.post(path, json=payload).status_code == 404
        invalid = {**current, "unapproved_extra": True}
        different_scope = {
            **current,
            "pages": [{"page_url": "https://kmong.com/unreviewed", "items": []}],
        }
        malformed = {
            **current,
            "pages": [{"page_url": url, "items": [{"locator": {"fixed": "javascript=bad"}}]}],
        }
        for changed in (
            {**payload, "digest": "f" * 64},
            {**payload, "version": current["version"] + 1},
            {**payload, "homepage_url": "https://other.invalid"},
            {**payload, "reference": invalid, "digest": canonical_digest(invalid)},
            {**payload, "reference": different_scope, "digest": canonical_digest(different_scope)},
            {**payload, "reference": malformed, "digest": canonical_digest(malformed)},
            {k: v for k, v in payload.items() if k != "reference"},
        ):
            assert client.post(path, json=changed, headers=headers).status_code == 409
        assert len(calls) == len(launches) == 1
        with pytest.raises(ValueError):
            worker.inspect_reference(
                ReferenceSnapshot(1, 2, snapshot.version, "f" * 64, current, seed.homepage_url)
            )


def test_playa_delete_transient_readback_retries_only_get(monkeypatch):
    from app.adapters.browser.board import PLAYA, _bind
    from playwright.sync_api import Error, Page
    from tests.r05 import test_board_normal_flow as fixture

    original = Page.goto
    target = _bind(PLAYA.detail, "314")
    listing = "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise"
    interruptions = []

    def goto(page, url, *args, **kwargs):
        if url == target and page.url == listing and not interruptions:
            interruptions.append(url)
            raise Error("Synthetic interrupted read-only navigation")
        return original(page, url, *args, **kwargs)

    monkeypatch.setattr(Page, "goto", goto)
    fixture.test_board_browser_offline_create_update_delete(
        PLAYA, "hiphopplaya", 5, False, monkeypatch
    )
    assert interruptions == [target]
