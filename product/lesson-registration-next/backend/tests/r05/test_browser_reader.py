"""R05 read-only browser adapter against a local fake platform site (real Chrome via Playwright, 127.0.0.1 only).

Skipped when Playwright or Google Chrome is not available. Covers D8 access observation, D1 list/detail
observation fed through R03 verify_read, the in-browser read-only guard, and disabled writes.
"""
import os
import uuid
from dataclasses import replace

import pytest

pytest.importorskip("playwright")

# Browser under test: the production default (chromium-headless-shell) unless CHAJA_TEST_BROWSER_CHANNEL is set
# (e.g. "chrome" on a machine with Google Chrome). Skipped when that browser is not installed.
CHANNEL = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None


def _browser_available() -> bool:
    from playwright.sync_api import Error, sync_playwright
    try:
        with sync_playwright() as pw:
            pw.chromium.launch(channel=CHANNEL, headless=True).close()
        return True
    except Error:
        return False


if not _browser_available():
    pytest.skip(f"browser not installed (channel={CHANNEL or 'chromium-headless-shell'})", allow_module_level=True)

from app.adapters.browser import (
    BrowserSettings,
    GuardLog,
    PlaywrightReadAdapter,
    ReadProfile,
    ephemeral_opener,
    install_read_only_guard,
)
from app.ports.external import (
    EffectState,
    ExternalAccessProbe,
    ExternalCommands,
    FieldState,
    ObservationScope,
    ObservationStatus,
    Tri,
    WriteCommand,
)
from app.ports.types import (
    CreateTarget,
    ExternalDetail,
    LinkedDetail,
    PlatformList,
    Purpose,
)
from app.services.external import verify_read
from tests.r05.fake_site import FakeSite

PID = 9
ALICE, BOB, CAROL, NOBODY = 1, 2, 3, 4
COOKIES = {ALICE: "sid-alice", BOB: "sid-bob", CAROL: "sid-carol"}


@pytest.fixture(scope="module")
def site():
    with FakeSite() as s:
        yield s


@pytest.fixture(scope="module")
def profile(site):
    return ReadProfile(
        platform_id=PID, origin=site.origin, account_path="/me", logged_in_selector="#viewer",
        login_form_selector="#login-form, .signup", list_path="/my/items", list_item_selector="li.item",
        item_link_selector="a.link", item_title_selector="a.link", detail_fields={"title": "h1.title"},
        status_selectors={"registration_status": ".reg", "exposure_status": ".exp", "review": ".review"},
        account_handle_attr="data-handle", forbidden_selector=".forbidden", owner_selector=".owner")


@pytest.fixture
def adapter(site, profile):
    settings = BrowserSettings(channel=CHANNEL, navigation_timeout_ms=10_000)

    def login_cookie(context, account_id, platform_id):
        if account_id in COOKIES:
            context.add_cookies([{"name": "sid", "value": COOKIES[account_id], "url": site.origin}])

    return PlaywrightReadAdapter({PID: profile}, ephemeral_opener(settings, login_cookie), settings,
                                 expected_handle=lambda a, p: {ALICE: "h_alice", BOB: "h_bob", CAROL: "h_carol"}.get(a))


def test_implements_ports(adapter):
    assert isinstance(adapter, ExternalAccessProbe) and isinstance(adapter, ExternalCommands)


# ---------------------------------------------------------------- D8
def test_access_logged_in_and_matching(adapter):
    obs = adapter.observe_access(ALICE, PlatformList(PID), Purpose.READ)
    assert (obs.login_required, obs.login_reachable, obs.account_matches, obs.permission) == (Tri.NO, Tri.YES, Tri.YES, Tri.YES)
    assert obs.observed_at.utcoffset() is not None and obs.reason_code is None


def test_logged_in_marker_overrides_a_login_link_that_remains_visible(adapter, profile):
    # Kmong's authenticated page still exposes a visible login control alongside the profile link.
    current = replace(profile, login_form_selector="#viewer, .signup")
    read = PlaywrightReadAdapter({PID: current}, adapter.opener, adapter.settings)
    obs = read.observe_access(ALICE, PlatformList(PID), Purpose.READ)
    assert obs.login_required is Tri.NO
    assert obs.account_matches is Tri.YES


def test_confirmed_login_in_isolated_profile_matches_owner_without_storing_platform_handle(adapter):
    isolated = PlaywrightReadAdapter(adapter.profiles, adapter.opener, adapter.settings)
    obs = isolated.observe_access(ALICE, PlatformList(PID), Purpose.READ)
    assert obs.login_required is Tri.NO
    assert obs.account_matches is Tri.YES


def test_access_login_required(adapter):
    obs = adapter.observe_access(NOBODY, PlatformList(PID), Purpose.READ)
    assert obs.login_required is Tri.YES and obs.reason_code == "login_required"


def test_access_wrong_account_and_restricted(adapter):
    wrong = PlaywrightReadAdapter(adapter.profiles, adapter.opener, adapter.settings, expected_handle=lambda a, p: "h_bob")
    assert wrong.observe_access(ALICE, PlatformList(PID), Purpose.READ).account_matches is Tri.NO
    restricted = adapter.observe_access(CAROL, PlatformList(PID), Purpose.READ)
    assert restricted.permission is Tri.NO and restricted.reason_code == "permission_denied"


# ---------------------------------------------------------------- D1 list (W02)
def test_list_reads_only_own_listings_with_observation(adapter, site):
    target = PlatformList(PID)
    evidence = adapter.observe(ALICE, target, ObservationScope.LIST, reference={})
    assert evidence.status is ObservationStatus.CONFIRMED
    assert [i["url"] for i in evidence.items] == [f"{site.origin}/items/1", f"{site.origin}/items/2"]
    assert evidence.items[0]["observation"]["review"] == {"state": "present", "value": "4.9",
                                                         "observed_at": evidence.observed_at.isoformat()}
    assert evidence.items[1]["observation"]["review"]["state"] == "absent"
    assert evidence.items[0]["observation"]["student_requests"]["state"] == "unsupported"
    read = verify_read(target, ObservationScope.LIST, evidence, links={})
    assert read.status is ObservationStatus.CONFIRMED and len(read.items) == 2


def test_post_login_read_does_not_fall_back_to_a_new_browser_context(adapter):
    class EndedViewer:
        def run_observation(self, account_id, platform_id, work_record_id, read):
            return None

    read = PlaywrightReadAdapter(
        adapter.profiles, adapter.opener, adapter.settings, live=EndedViewer()
    )
    evidence = read.observe_in_viewer(
        ALICE, PlatformList(PID), ObservationScope.LIST, reference={}, work_record_id=99
    )
    assert evidence.status is ObservationStatus.UNKNOWN
    assert evidence.reason_code == "viewer_session_unavailable"


def test_list_without_login_is_auth_required(adapter):
    assert adapter.observe(NOBODY, PlatformList(PID), ObservationScope.LIST, {}).status is ObservationStatus.AUTH_REQUIRED


# ---------------------------------------------------------------- D1 detail (I01 / W03 readback)
def test_detail_fields_with_evidence_pass_r03(adapter, site):
    url = f"{site.origin}/items/1"
    target = LinkedDetail(PID, uuid.uuid4(), url)
    evidence = adapter.observe(ALICE, target, ObservationScope.DETAIL, {})
    assert evidence.status is ObservationStatus.CONFIRMED and evidence.items == [{"url": url, "title": "기타 입문 레슨"}]
    by_id = {f.field_id: f for f in evidence.fields}
    assert by_id["title"].state is FieldState.PRESENT and by_id["title"].value == "기타 입문 레슨"
    assert by_id["title"].evidence_ref.startswith(f"browser:{PID}:")
    assert by_id["student_requests"].state is FieldState.UNSUPPORTED
    read = verify_read(target, ObservationScope.DETAIL, evidence, links={})
    assert read.status is ObservationStatus.CONFIRMED and read.items[0]["observation"]["exposure_status"]["value"] == "visible"


def test_detail_of_someone_else_does_not_prove_absence(adapter, site):
    foreign = ExternalDetail(PID, f"{site.origin}/items/3")      # bob's listing seen by alice
    foreign_result=adapter.observe(ALICE, foreign, ObservationScope.DETAIL, {})
    assert foreign_result.status is ObservationStatus.UNKNOWN
    assert foreign_result.reason_code=="ownership_unconfirmed" and not foreign_result.items
    missing = ExternalDetail(PID, f"{site.origin}/items/999")
    absent_result=adapter.observe(ALICE, missing, ObservationScope.DETAIL, {})
    assert absent_result.status is ObservationStatus.NOT_FOUND and absent_result.reason_code=="exact_http_not_found"


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("/status/410", ObservationStatus.AUTH_REQUIRED),
        ("/status/403", ObservationStatus.UNKNOWN),
        ("/status/429", ObservationStatus.UNKNOWN),
    ],
)
def test_detail_http_status_with_login_form_never_proves_absence(adapter, site, path, expected):
    evidence = adapter.observe(
        ALICE,
        ExternalDetail(PID, f"{site.origin}{path}"),
        ObservationScope.DETAIL,
        {},
    )
    assert evidence.status is expected
    if expected is ObservationStatus.UNKNOWN:
        assert evidence.reason_code == ("http_403" if path.endswith("403") else "http_429")


def test_detail_url_outside_platform_is_never_opened(adapter):
    evidence = adapter.observe(ALICE, ExternalDetail(PID, "https://example.com/items/1"), ObservationScope.DETAIL, {})
    assert evidence.status is ObservationStatus.UNKNOWN and evidence.reason_code == "url_outside_platform"


def test_unreachable_platform_is_unknown(profile):
    down = ReadProfile(**{**profile.__dict__, "origin": "http://127.0.0.1:9"})
    settings = BrowserSettings(channel=CHANNEL, navigation_timeout_ms=3_000)
    a = PlaywrightReadAdapter({PID: down}, ephemeral_opener(settings), settings)
    assert a.observe(ALICE, PlatformList(PID), ObservationScope.LIST, {}).reason_code == "platform_unreachable"
    assert a.observe_access(ALICE, PlatformList(PID), Purpose.READ).login_reachable is Tri.NO


# ---------------------------------------------------------------- read-only guard
def test_guard_blocks_writes_and_foreign_hosts_inside_the_browser(site, profile):
    from playwright.sync_api import sync_playwright

    from app.adapters.browser.session import CHROME_ARGS, network_lock_args
    log = GuardLog()
    before = list(site.unsafe_hits)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=CHANNEL, headless=True,
                                     args=[*CHROME_ARGS, *network_lock_args(profile.allowed_hosts)])
        context = browser.new_context()
        install_read_only_guard(context, profile.allowed_hosts, log)
        page = context.new_page()
        page.goto(f"{site.origin}/login")
        outcome = page.evaluate("""async (foreign) => {
            const tryFetch = (u, o) => fetch(u, o).then(() => 'sent', () => 'blocked');
            return [await tryFetch('/items/1/delete', {method: 'POST'}),
                    await tryFetch('/items/1', {method: 'DELETE'}),
                    await tryFetch(foreign),
                    await tryFetch('/me')];
        }""", f"http://localhost:{site.port}/pixel.png")
        page.evaluate("document.querySelector('#login-form').submit()")   # a real form POST navigation
        page.wait_for_timeout(300)
        browser.close()
    assert outcome == ["blocked", "blocked", "blocked", "sent"]
    assert log.blocked_methods >= 3 and log.blocked_hosts == 1
    assert site.unsafe_hits == before                                        # nothing reached the server


def test_adapter_runs_sent_no_unsafe_request(adapter, site):
    adapter.observe(ALICE, PlatformList(PID), ObservationScope.LIST, {})
    adapter.observe(ALICE, ExternalDetail(PID, f"{site.origin}/items/2"), ObservationScope.DETAIL, {})
    assert site.unsafe_hits == [] and adapter.last_guard.blocked_methods == 0


# ---------------------------------------------------------------- writes stay disabled
def test_execute_is_disabled_and_opens_no_browser(site, profile):
    opened = []
    a = PlaywrightReadAdapter({PID: profile}, lambda pw, acc, pid, work, hosts: opened.append(1))
    cmd = WriteCommand(1, 1, ALICE, CreateTarget(PID, uuid.uuid4()), Purpose.CREATE, 1)
    attempt = a.execute(cmd, {})
    assert attempt.effect is EffectState.NOT_REACHED and attempt.reason_code == "browser_write_disabled"
    assert opened == [] and site.unsafe_hits == []


# ---------------------------------------------------------------- per-user platform profile (R01 2026-12-21)
def test_users_login_is_kept_in_their_platform_profile(site, profile, tmp_path):
    """The user's own login lives in their per-platform profile, is reused across works, and goes with purge."""
    from playwright.sync_api import sync_playwright

    from app.adapters.browser import FileSystemProfileStore, profile_opener
    from app.adapters.browser.session import CHROME_ARGS, network_lock_args

    store = FileSystemProfileStore(tmp_path)
    settings = BrowserSettings(channel=CHANNEL, navigation_timeout_ms=10_000)
    with sync_playwright() as pw:   # stands in for the user logging in through the remote viewer during work 500
        ctx = pw.chromium.launch_persistent_context(str(store.profile_dir(ALICE, PID, creation_task_id=500)),
                                                    channel=CHANNEL, headless=True,
                                                    args=[*CHROME_ARGS, *network_lock_args(profile.allowed_hosts)])
        ctx.add_cookies([{"name": "sid", "value": "sid-alice", "url": site.origin, "expires": 4102444800}])
        ctx.close()
    a = PlaywrightReadAdapter({PID: profile}, profile_opener(store, settings), settings,
                              expected_handle=lambda acc, pid: "h_alice")
    for work in (500, 501, None):                                     # any later work, or none, uses the same login
        obs = a.observe_access(ALICE, PlatformList(PID), Purpose.READ, work_record_id=work)
        assert (obs.login_required, obs.account_matches) == (Tri.NO, Tri.YES)
    assert a.observe_access(BOB, PlatformList(PID), Purpose.READ, work_record_id=501).login_required is Tri.YES
    assert store.list_retained() == [(ALICE, PID, 500), (BOB, PID, 501)]
    assert store.release_work_resources(500) is Tri.YES and store.exists(ALICE, PID)
    assert store.purge(ALICE, PID, creation_task_id=500) is Tri.YES                # e.g. consent withdrawn
    existing_only = a.observe_access_existing(ALICE, PlatformList(PID), Purpose.READ, work_record_id=501)
    assert existing_only.login_required is Tri.UNKNOWN and existing_only.reason_code == "profile_missing"
    assert not store.exists(ALICE, PID)                                            # S06 never re-creates it
    assert a.observe_access(ALICE, PlatformList(PID), Purpose.READ).login_required is Tri.YES   # user is asked again
    assert site.unsafe_hits == []


def test_parallel_reads_of_one_profile_take_turns(site, profile, tmp_path):
    import threading

    from app.adapters.browser import FileSystemProfileStore, profile_opener

    store = FileSystemProfileStore(tmp_path)
    settings = BrowserSettings(channel=CHANNEL, navigation_timeout_ms=10_000)
    inner = profile_opener(store, settings)
    active, peak, guard = [0], [0], threading.Lock()

    def counting_opener(pw, account, anchor, work, hosts):   # how many browsers hold this profile at once
        context = inner(pw, account, anchor, work, hosts)
        with guard:
            active[0] += 1
            peak[0] = max(peak[0], active[0])

        def closed(_):
            with guard:
                active[0] -= 1
        context.on("close", closed)
        return context

    a = PlaywrightReadAdapter({PID: profile}, counting_opener, settings)
    results = []
    threads = [threading.Thread(target=lambda: results.append(
        a.observe(ALICE, PlatformList(PID), ObservationScope.LIST, {}))) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    # fresh profile, no login yet: every read completes and reports AUTH_REQUIRED (none crashes on a locked profile)
    assert [r.status for r in results] == [ObservationStatus.AUTH_REQUIRED] * 3
    assert peak[0] == 1                                       # never two browsers on one profile


def test_network_lock_blocks_other_hosts_at_browser_level(site, profile):
    """Without the page guard: a non-profile host is never reached. Proven at the receiving server, not by the
    browser's error text, which differs between Chrome versions and machines (R03 review 2026-12-22).
    away.invalid is mapped to the local site, so a request that got out would arrive there."""
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    from app.adapters.browser.session import CHROME_ARGS, network_lock_args

    away = f"http://away.invalid:{site.port}/pixel.png"
    mapped = "--host-resolver-rules=MAP away.invalid 127.0.0.1"

    def visit(*lock):
        before = len(site.unsafe_hits)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=CHANNEL, headless=True, args=[*CHROME_ARGS, mapped, *lock])
            page = browser.new_page()
            assert page.goto(f"{site.origin}/login").status == 200                # the profile host works
            try:
                page.goto(away, timeout=5_000)
                loaded = True
            except PlaywrightError:
                loaded = False
            browser.close()
        return loaded, len(site.unsafe_hits) - before

    assert visit(*network_lock_args(profile.allowed_hosts)) == (False, 0)
    loaded, arrived = visit()                                                     # control: without the lock it arrives
    assert loaded and arrived >= 1
    del site.unsafe_hits[-arrived:]


@pytest.mark.parametrize("http_status", [403, 429])
def test_access_http_denial_is_not_login_or_structure_change(adapter, profile, http_status):
    from unittest.mock import Mock
    read = PlaywrightReadAdapter({PID: profile}, adapter.opener, adapter.settings)
    read._goto = Mock(return_value=http_status)
    read._settle = Mock(side_effect=AssertionError('denied page must not wait for login DOM'))
    result = read._read_access(Mock(), profile, ALICE)
    assert result.login_reachable is Tri.NO
    assert result.login_required is Tri.UNKNOWN
    assert result.reason_code == f"http_{http_status}"
    read._goto.assert_called_once()
    read._settle.assert_not_called()
