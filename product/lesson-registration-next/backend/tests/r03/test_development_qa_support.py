"""Development-only support admission: no network or production flag mutation."""
from dataclasses import replace

import pytest

from app.adapters.platform_seed import load_seeds
from app.ports.types import Purpose
from app.services.reference.service import DevelopmentQASupport, NoEvidenceSupport, development_qa_enabled
from tests.r03.test_external_read import setup

ORIGIN = "https://dev.example.test"
ENV = {"CHAJAYOU_DEPLOYMENT_ENV": "development", "CHAJAYOU_DEV_QA_ENABLED": "true", "CHAJAYOU_DEV_QA_ORIGIN": ORIGIN}


def test_development_qa_identity_is_explicit_and_exact():
    assert development_qa_enabled(ENV, (ORIGIN,))
    assert not development_qa_enabled({}, (ORIGIN,))
    assert not development_qa_enabled({**ENV, "CHAJAYOU_DEPLOYMENT_ENV": "production"}, (ORIGIN,))
    assert not development_qa_enabled({**ENV, "CHAJAYOU_DEV_QA_ENABLED": "false"}, (ORIGIN,))
    assert not development_qa_enabled(ENV, ("https://prod.example.test",))
    assert not development_qa_enabled(ENV, (ORIGIN, "https://prod.example.test"))
    assert not development_qa_enabled({**ENV, "CHAJAYOU_DEV_QA_ORIGIN": "http://localhost"}, ("http://localhost",))


@pytest.mark.parametrize("key", ["kmong", "prompie", "hiphopplaya", "hiphople", "soomgo", "mule"])
def test_development_qa_purposes_on_exact_seed_only(key):
    harness, *_ = setup()
    seeds = load_seeds()
    seed = next(s for s in seeds if s.key == key)
    harness.db.platforms.seed(seed.name, seed.homepage_url, seed.reference)
    row = next(r for r in harness.db.platforms.list_all() if r.homepage_url == seed.homepage_url)
    assert not row.is_supported
    policy = DevelopmentQASupport(NoEvidenceSupport(), {s.homepage_url:s.reference for s in seeds})
    for purpose in Purpose:
        expected = ("unsupported" if key in {"hiphopplaya", "hiphople", "mule"} and purpose is Purpose.IMPORT else
            "unverified" if key == "mule" else
            "unsupported" if key == "soomgo" and purpose in {Purpose.CREATE, Purpose.DELETE} else "supported")
        assert policy.facts(row.id, row, purpose).availability == expected
        if expected == "supported":
            assert policy.facts(row.id, row, purpose).reason_code == "development_qa_only"
            changed = replace(row, reference={**row.reference, "version":row.reference["version"] + 1})
            assert policy.facts(row.id, changed, purpose).availability == "unverified"
    assert not row.is_supported

def test_qa_discovery_exposes_every_seed_but_never_overrides_execution_support():
    from app.services.reference.service import ReferenceService
    from app.services.reference.revision_support import VerifiedRevisionSupport
    h, *_ = setup()
    seeds = load_seeds()
    for seed in seeds:
        h.db.platforms.seed(seed.name, seed.homepage_url, seed.reference)
    policy = DevelopmentQASupport(NoEvidenceSupport(), {s.homepage_url:s.reference for s in seeds})
    service = ReferenceService(h.db, VerifiedRevisionSupport(policy,h.db))
    rows = service.list_platforms()
    selected = {r["name"]:r for r in rows if r.get("qa_enabled")}
    assert set(selected) == {s.name for s in seeds if s.key != "mule"}
    assert all(next(r for r in rows if r["name"] == s.name)["operations"]["IMPORT"] == "unsupported"
               for s in seeds if s.key in {"hiphopplaya", "hiphople", "mule"})
    assert selected["숨고"]["operations"]["CREATE"] == "unsupported"
    assert next(r for r in rows if r["name"] == "뮬")["operations"]["READ"] == "unverified"
    assert all("qa_enabled" not in p for p in ReferenceService(h.db, NoEvidenceSupport()).list_platforms())

def test_p01_qa_discovery_and_w01_missing_execution_gate():
    from tests.r03.test_preparation import seed_lesson, prepare
    h, client, csrf, account, _ = setup()
    seeds = load_seeds()
    for seed in seeds:
        h.db.platforms.seed(seed.name, seed.homepage_url, seed.reference)
    h.app.state.services.support_policy = DevelopmentQASupport(NoEvidenceSupport(), {s.homepage_url:s.reference for s in seeds})
    response = client.get("/platforms")
    assert response.status_code == 200, response.text
    platforms = {p["name"]: p for p in response.json()["data"]}
    assert platforms["숨고"]["qa_enabled"] is True
    assert "qa_enabled" not in platforms["뮬"]
    lesson_id = seed_lesson(h, account, latest={"lesson":{"title":"QA lesson","description":"Lesson content"}})
    for name, expected in (("숨고", "SUPPORT_UNSUPPORTED"), ("뮬", "SUPPORT_UNVERIFIED")):
        res = prepare((client,csrf,account), "CREATE", (lesson_id, platforms[name]["platform_id"]))
        assert res.status_code == 200, res.text
        target = res.json()["data"]["targets"][0]
        assert not target["executable"], target
        assert any(e["code"] == expected for e in target["errors"]), target


def test_mule_w02_unverified_support_does_not_open_login_or_browser():
    from tests.r03.test_external_read import accept, records
    h, client, csrf, account, browser = setup()
    seeds = load_seeds()
    seed = next(s for s in seeds if s.key == "mule")
    h.db.platforms.seed(seed.name, seed.homepage_url, seed.reference)
    row = next(r for r in h.db.platforms.list_all() if r.homepage_url == seed.homepage_url)
    h.app.state.services.support_policy = DevelopmentQASupport(NoEvidenceSupport(), {s.homepage_url: s.reference for s in seeds})
    response = accept(client, csrf, [{"platform_id": row.id}])
    assert response.status_code == 202
    end, goals = records(h, account, response.json()["data"]["work_id"])
    assert end.data["result"]["read_status"] == "blocked"
    error = goals[0].data["result"]["result"]["error"]
    assert error["code"] == "OBSERVATION_BLOCKED"
    assert not browser.probes and not browser.reads
    assert error["message"] == "이 플랫폼의 등록물 조회 경로가 아직 검증되지 않았습니다. 로그인 요청은 시작하지 않았습니다."
