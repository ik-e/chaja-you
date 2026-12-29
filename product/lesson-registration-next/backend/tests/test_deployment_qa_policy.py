from datetime import UTC, datetime
from copy import deepcopy

from app.adapters.platform_seed import load_seeds
from app.ports.types import PlatformRow, Purpose
from app.services.reference.service import DevelopmentQASupport, NoEvidenceSupport


def platform_row(seed, row_id=1):
    now = datetime.now(UTC)
    return PlatformRow(row_id, 1, seed.name, False, seed.homepage_url, deepcopy(seed.reference), now, now)


def test_development_policy_is_pinned_to_exact_seed_and_purpose_matrix():
    support = DevelopmentQASupport(NoEvidenceSupport(), {seed.homepage_url: seed.reference for seed in load_seeds()})
    seeds = {seed.key: seed for seed in load_seeds()}
    expected = {
        "kmong": {Purpose.READ, Purpose.IMPORT, Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE},
        "hiphopplaya": {Purpose.READ, Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE},
        "prompie": {Purpose.READ, Purpose.IMPORT, Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE},
        "soomgo": {Purpose.READ, Purpose.IMPORT, Purpose.UPDATE},
        "hiphople": set(Purpose) - {Purpose.IMPORT},
        "mule": set(),
    }
    for index, (name, purposes) in enumerate(expected.items(), 1):
        row = platform_row(seeds[name], index)
        assert support.qa_candidate(row)
        assert {p for p in Purpose if support.facts(index, row, p).availability == "supported"} == purposes
        if name in {"hiphopplaya", "hiphople", "mule"}:
            facts = support.facts(index, row, Purpose.IMPORT)
            assert facts.availability == "unsupported"
            assert facts.reason_code == "board_reverse_conversion_excluded"

    changed = platform_row(seeds["kmong"], 99)
    changed.reference["version"] = changed.reference["version"] + 1
    assert support.facts(99, changed, Purpose.CREATE).availability == "unverified"


def test_reference_mismatch_never_inherits_development_qa_write_support():
    support = DevelopmentQASupport(NoEvidenceSupport(), {seed.homepage_url: seed.reference for seed in load_seeds()})
    seed = next(item for item in load_seeds() if item.key == "kmong")
    row = platform_row(seed)
    row.reference["pages"][0]["page_url"] += "?changed=1"
    assert support.facts(row.id, row, Purpose.CREATE).availability == "unverified"



def test_create_runtime_app_accepts_exact_dev_https_origin_and_keeps_platform_gates(monkeypatch):
    from app.adapters.browser.worker_client import BrowserWorkerClient
    from app.main import create_runtime_app

    origin = "https://d111111abcdef8.cloudfront.net"
    monkeypatch.setattr(BrowserWorkerClient, "check_ready", lambda self, **kwargs: True)
    env = {
        "DB_DSN": "postgresql://app:synthetic@127.0.0.1:5432/postgres",
        "GOOGLE_CLIENT_ID": "synthetic.apps.googleusercontent.com",
        "SESSION_SECRET": "s" * 48,
        "PUBLIC_ORIGIN": origin,
        "TRUSTED_ORIGINS": origin,
        "REMOTE_VIEWER_BASE_URL": origin,
        "DEV_QA_REFERENCE_POLICY_ENABLED": "true",
        "DEV_QA_CELL_NAME": "DevCell01",
        "EXTERNAL_EXECUTION_ENABLED": "true",
        "BROWSER_EXTERNAL_WRITES_ENABLED": "true",
        "CHAJAYOU_DEPLOYMENT_ENV": "development",
        "CHAJAYOU_DEV_QA_ENABLED": "true",
        "CHAJAYOU_DEV_QA_ORIGIN": origin,
        "BROWSER_WORKER_URL": "http://browser-worker:8100",
        "BROWSER_WORKER_TOKEN": "s" * 48,
    }
    app = create_runtime_app(env)
    assert app.state.services.browser_isolated
    assert app.state.services.support_policy.qa_candidate(platform_row(load_seeds()[0]))
