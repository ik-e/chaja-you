"""Read-only comparison: same page, same adapter, one browser factor changed at a time.

    python compare_browser_modes.py <baseline backend dir> <output.json> [--rounds 2] [--pause 15]

Runs the unmodified PlaywrightReadAdapter (its GET/HEAD guard and host lock stay on) in a fresh profile without
login. Nothing about the browser identity is changed: the user agent and headers are only recorded.
"""

import argparse
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("backend")
ap.add_argument("output")
ap.add_argument("--rounds", type=int, default=2)
ap.add_argument("--pause", type=float, default=15)
ap.add_argument("--cases", help="comma separated; default: all, plus one HipHopPlaya page")
args = ap.parse_args()
sys.path.insert(0, args.backend)

from app.adapters.browser.reader import PlaywrightReadAdapter  # noqa: E402
from app.adapters.browser.reference_profile import read_profile  # noqa: E402
from app.adapters.browser.session import BrowserSettings, ephemeral_opener  # noqa: E402
from app.adapters.platform_seed import load_read_roles, load_seeds  # noqa: E402
from app.ports.external import ObservationScope  # noqa: E402
from app.ports.types import ExternalDetail  # noqa: E402

PW = Path(os.environ["LOCALAPPDATA"]) / "ms-playwright"
SHELL = str(PW / "chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe")
CHROMIUM = str(PW / "chromium-1243/chrome-win64/chrome.exe")
CASES = {
    "A_default_shell_headless": {},
    "B_shell1243_headless": {"executable_path": SHELL},
    "C_chromium1243_headless": {"executable_path": CHROMIUM},
    "D_chromium1243_headed": {"executable_path": CHROMIUM, "headless": False},
    "G_chromium1228_headless": {"executable_path": CHROMIUM.replace("1243", "1228")},
    "H_chromium1228_headed": {"executable_path": CHROMIUM.replace("1243", "1228"), "headless": False},
    "E_chrome_headless": {"channel": "chrome"},
    "F_chrome_headed": {"channel": "chrome", "headless": False},
}
LE = ("hiphople", "https://hiphople.com/market/33861886")  # public samples already cited in ../README.md
PLAYA = ("hiphopplaya", "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=177221")
SEEDS = {s.key: s for s in load_seeds()}
ROLES = load_read_roles()


class Probe(PlaywrightReadAdapter):
    """Looks at the page at the moment of the login decision; the decision itself is the original one."""

    seen: dict

    def _needs_login(self, page, profile):
        def look(selector):
            nodes = page.query_selector_all(selector) if selector else []
            return {"count": len(nodes), "visible": sum(n.is_visible() for n in nodes)}

        self.seen = {
            "login_form": look(profile.login_form_selector),
            "logged_in": look(profile.logged_in_selector),
            "detail": {k: look(v) for k, v in profile.detail_fields.items()},
            "user_agent": page.evaluate("navigator.userAgent"),
        }
        return super()._needs_login(page, profile)


def run(case, key, url):
    seed = SEEDS[key]
    profile = read_profile(1, seed.homepage_url, seed.reference, ROLES[seed.homepage_url])
    settings = BrowserSettings(**CASES[case])
    documents, version = [], []

    def note(context, *_):
        version.append(context.browser.version)

        def on_response(r):
            if r.request.is_navigation_request() and r.frame.parent_frame is None:
                h = r.headers
                documents.append(
                    {"status": r.status, "same_url": r.url == url, "server": h.get("server"),
                     "cf_ray": "cf-ray" in h, "cf_mitigated": h.get("cf-mitigated"),
                     "sec_ch_ua": r.request.headers.get("sec-ch-ua")}
                )

        context.on("response", on_response)

    adapter = Probe(profiles={1: profile}, opener=ephemeral_opener(settings, note), settings=settings)
    adapter.seen = {}
    row = {"case": case, "platform": key, "at": datetime.now(UTC).isoformat()}
    try:
        e = adapter.observe(1, ExternalDetail(1, url), ObservationScope.DETAIL, seed.reference)
        row |= {"status": e.status.name, "reason": e.reason_code,
                "fields": {f.field_id: f.state.name for f in e.fields}}
    except Exception as exc:  # e.g. the executable does not start
        row |= {"error": type(exc).__name__, "message": str(exc)[:300]}
    return row | {"browser_version": version, "documents": documents, "at_login_check": adapter.seen,
                  "blocked_methods": adapter.last_guard.blocked_methods,
                  "blocked_hosts": adapter.last_guard.blocked_hosts}


chosen = args.cases.split(",") if args.cases else list(CASES)
plan = []
for n in range(args.rounds):
    plan += [(c, *LE) for c in (chosen if n % 2 == 0 else chosen[::-1])]
if not args.cases:
    plan.append(("F_chrome_headed", *PLAYA))
rows = []
for i, step in enumerate(plan):
    if i:
        time.sleep(args.pause)
    rows.append(run(*step))
    print(json.dumps(rows[-1], ensure_ascii=False), flush=True)
    Path(args.output).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
