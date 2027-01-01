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
        assert support.qa_candidate(row) is (name != "mule")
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
    le=platform_row(next(s for s in load_seeds() if s.key=="hiphople"),6)
    assert not app.state.services.support_policy.qa_candidate(le)
    assert all(app.state.services.support_policy.facts(6,le,p).availability=="unsupported" for p in Purpose)

def _soomgo_candidate(version=5):
    from pathlib import Path
    import json
    from dataclasses import replace
    seed=next(s for s in load_seeds() if s.key=="soomgo")
    raw=json.loads((Path(__file__).parents[1]/f"app/adapters/platform_seed/reference_candidates/soomgo-v{version}.json").read_text(encoding="utf8"))
    return replace(platform_row(seed),reference=raw["reference"])


def test_dev_wrapper_delegates_only_exact_local_v5_quote_pin():
    from dataclasses import replace
    from uuid import uuid4
    from app.ports.types import CreateTarget,LinkedDetail
    from app.services.reference.service import LocalSoomgoQuoteValidationSupport, StoredPlatformSupport
    exact=_soomgo_candidate()
    seeds={s.homepage_url:s.reference for s in load_seeds()}
    target=CreateTarget(1,uuid4())
    quote=LinkedDetail(1,uuid4(),"https://api.soomgo.com/v2/quote/bookmarks/17")
    profile=LinkedDetail(1,uuid4(),"https://soomgo.com/profile/users/1?from=my_info_preview")
    for allow in (True,False):
        local=LocalSoomgoQuoteValidationSupport(NoEvidenceSupport(),exact.reference,allow_quote_write=allow,allow_profile_write=True)
        dev=DevelopmentQASupport(local,seeds)
        for purpose,identity in ((Purpose.CREATE,target),(Purpose.DELETE,quote)):
            assert (dev.facts(1,exact,purpose,identity).availability=="supported") is allow
            assert dev.facts(1,exact,purpose,profile).availability=="unsupported"
        assert dev.facts(1,exact,Purpose.UPDATE,profile).availability=="supported"
        tampered=deepcopy(exact.reference);tampered["pages"][0]["page_url"]+="?changed=1"
        assert dev.facts(1,replace(exact,reference=tampered),Purpose.CREATE,target).availability=="unsupported"
        assert dev.facts(1,platform_row(next(s for s in load_seeds() if s.key=="soomgo")),Purpose.CREATE,target).availability=="unsupported"
    dev=DevelopmentQASupport(StoredPlatformSupport(),seeds)
    assert dev.facts(1,replace(exact,is_supported=True),Purpose.CREATE,target).availability=="unsupported"
    assert dev.facts(1,replace(exact,is_supported=True),Purpose.DELETE,quote).availability=="unsupported"


def test_runtime_local_soomgo_v6_actual_gate_composition(monkeypatch):
    from app.main import create_runtime_app
    from app.adapters.browser.worker_client import BrowserWorkerClient
    from app.ports.types import CreateTarget,LinkedDetail
    from uuid import uuid4
    monkeypatch.setattr(BrowserWorkerClient,"check_ready",lambda self,**kw:True)
    monkeypatch.setattr("app.services.reference.revision_support.run_read",lambda factory,read:[])
    exact=_soomgo_candidate(6)
    origin="http://127.0.0.1:15176"
    base={"DB_DSN":"postgresql://app:synthetic@127.0.0.1:5432/postgres",
          "GOOGLE_CLIENT_ID":"synthetic.apps.googleusercontent.com","SESSION_SECRET":"s"*48,
          "PUBLIC_ORIGIN":origin,"TRUSTED_ORIGINS":origin,"REMOTE_VIEWER_BASE_URL":origin,
          "ALLOW_LOCAL_HTTP_VIEWER":"true","EXTERNAL_EXECUTION_ENABLED":"true",
          "BROWSER_WORKER_URL":"http://browser-worker:8100","BROWSER_WORKER_TOKEN":"s"*48,
          "CHAJAYOU_TEST_PREVIEW_ENABLED":"true","CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED":"true",
          "CHAJAYOU_TEST_SOOMGO_QUOTE_WRITE_ENABLED":"true","CHAJAYOU_TEST_SOOMGO_V6_PROFILE_WRITE_ENABLED":"true"}
    target=CreateTarget(1,uuid4())
    quote=LinkedDetail(1,uuid4(),"https://api.soomgo.com/v2/quote/bookmarks/17")
    profile=LinkedDetail(1,uuid4(),"https://soomgo.com/profile/users/1?from=my_info_preview")
    for changes,enabled in (({},True),({"CHAJAYOU_TEST_SOOMGO_QUOTE_WRITE_ENABLED":"false"},False),
                            ({"CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED":"false"},False),
                            ({"CHAJAYOU_TEST_PREVIEW_ENABLED":"false"},False)):
        app=create_runtime_app({**base,**changes})
        policy=app.state.services.support_policy
        assert (policy.facts(1,exact,Purpose.CREATE,target).availability=="supported") is enabled
        assert (policy.facts(1,exact,Purpose.DELETE,quote).availability=="supported") is enabled
        assert policy.facts(1,exact,Purpose.DELETE,profile).availability!="supported"
        assert policy.facts(1,_soomgo_candidate(5),Purpose.CREATE,target).availability!="supported"
    old_flag_only=create_runtime_app({**base,"CHAJAYOU_TEST_SOOMGO_V6_PROFILE_WRITE_ENABLED":"false","CHAJAYOU_TEST_SOOMGO_WRITE_ENABLED":"true","CHAJAYOU_TEST_SOOMGO_V5_PROFILE_WRITE_ENABLED":"true"})
    assert old_flag_only.state.services.support_policy.facts(1,exact,Purpose.UPDATE,profile).availability!="supported"
    # HTTPS DevCell01 admits the separately reviewed V6 pin, not the local switches.
    origin="https://d111111abcdef8.cloudfront.net"
    app=create_runtime_app({**base,"PUBLIC_ORIGIN":origin,"TRUSTED_ORIGINS":origin,"REMOTE_VIEWER_BASE_URL":origin,
        "DEV_QA_REFERENCE_POLICY_ENABLED":"true","DEV_QA_CELL_NAME":"DevCell01","CHAJAYOU_DEPLOYMENT_ENV":"development",
        "CHAJAYOU_DEV_QA_ENABLED":"true","CHAJAYOU_DEV_QA_ORIGIN":origin,"BROWSER_EXTERNAL_WRITES_ENABLED":"true"})
    facts = app.state.services.support_policy.facts(1, exact, Purpose.CREATE, target)
    assert facts.availability == "supported" and facts.reason_code == "development_qa_only"
    assert app.state.services.support_policy.facts(1, _soomgo_candidate(5), Purpose.CREATE, target).availability != "supported"


def test_discontinued_le_cannot_inherit_stored_local_or_dev_support():
    from dataclasses import replace
    from app.services.reference.service import DiscontinuedPlatformSupport, LocalLEValidationSupport, StoredPlatformSupport
    seeds={s.key:s for s in load_seeds()}
    row=replace(platform_row(seeds["hiphople"],6),is_supported=True)
    local=LocalLEValidationSupport(StoredPlatformSupport(),row.reference)
    dev=DevelopmentQASupport(local,{s.homepage_url:s.reference for s in seeds.values()})
    assert dev.qa_candidate(row)
    for underlying in (StoredPlatformSupport(),local,dev):
        policy=DiscontinuedPlatformSupport(underlying)
        assert not policy.qa_candidate(row)
        assert all(policy.facts(6,row,p).availability=="unsupported" for p in Purpose)
        assert policy.bindings_for(6,row)==()
    other=platform_row(seeds["kmong"],1)
    assert DiscontinuedPlatformSupport(dev).qa_candidate(other)
    assert DiscontinuedPlatformSupport(dev).facts(1,other,Purpose.CREATE).availability=="supported"


def test_worker_rejects_discontinued_le_before_browser_creation():
    from app.browser_worker import _profile
    from fastapi import HTTPException
    from dataclasses import asdict
    from app.adapters.browser.profile import ReadProfile
    profile=ReadProfile(6,"https://hiphople.com","/","/market","input[type=email]")
    import pytest
    with pytest.raises(HTTPException) as exc:
        _profile(asdict(profile))
    assert exc.value.status_code==403
    assert exc.value.detail=="platform_support_discontinued"


def test_suspended_mule_blocks_every_purpose_and_worker():
    from dataclasses import asdict, replace
    from app.adapters.browser.profile import ReadProfile
    from app.browser_worker import _profile
    from app.services.reference.service import DiscontinuedPlatformSupport, LocalMuleValidationSupport, LocalMuleOwnerQASupport, StoredPlatformSupport
    from fastapi import HTTPException
    import pytest
    seeds={s.key:s for s in load_seeds()}
    row=replace(platform_row(seeds["mule"],4),is_supported=True)
    for underlying in (StoredPlatformSupport(),LocalMuleValidationSupport(StoredPlatformSupport(),row.reference),LocalMuleOwnerQASupport(StoredPlatformSupport())):
        policy=DiscontinuedPlatformSupport(underlying)
        assert not policy.qa_candidate(row)
        assert all(policy.facts(4,row,p).availability=="unsupported" for p in Purpose)
        assert policy.bindings_for(4,row)==()
    profile=ReadProfile(4,"https://www.mule.co.kr","/","/bbs/info/lesson","input[type=email]")
    with pytest.raises(HTTPException) as exc:
        _profile(asdict(profile))
    assert exc.value.status_code==403
    assert exc.value.detail=="platform_support_suspended"



def test_dev_exact_v6_target_scope_without_local_workbench_flags(monkeypatch):
    from dataclasses import replace
    from uuid import uuid4

    from app.adapters.browser.worker_client import BrowserWorkerClient
    from app.adapters.platform_seed.release_references import load_reviewed_release_seeds
    from app.main import create_runtime_app
    from app.ports.types import CreateTarget, ExternalDetail, LinkedDetail, PlatformList

    monkeypatch.setattr(BrowserWorkerClient, "check_ready", lambda self, **kwargs: True)
    monkeypatch.setattr("app.services.reference.revision_support.run_read", lambda factory, read: [])
    origin = "https://d111111abcdef8.cloudfront.net"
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
    policy = create_runtime_app(env).state.services.support_policy
    seeds = {seed.key: seed for seed in load_reviewed_release_seeds()}
    exact = platform_row(seeds["soomgo"], 2)
    quote_url = "https://api.soomgo.com/v2/quote/bookmarks/17"
    quote = LinkedDetail(2, uuid4(), quote_url)
    profile = LinkedDetail(2, uuid4(), "https://soomgo.com/profile/users/1?from=my_info_preview")
    create = CreateTarget(2, uuid4())
    assert policy.qa_candidate(exact)
    assert all(policy.facts(2, exact, purpose).availability == "supported" for purpose in Purpose)
    for purpose, target in (
        (Purpose.CREATE, create), (Purpose.DELETE, quote), (Purpose.UPDATE, quote),
        (Purpose.UPDATE, profile), (Purpose.READ, PlatformList(2)),
        (Purpose.READ, quote), (Purpose.IMPORT, ExternalDetail(2, quote_url)),
        (Purpose.IMPORT, ExternalDetail(2, profile.url)),
    ):
        facts = policy.facts(2, exact, purpose, target)
        assert facts.availability == "supported" and facts.reason_code == "development_qa_only"
    for purpose, target in (
        (Purpose.CREATE, profile), (Purpose.DELETE, profile),
        (Purpose.DELETE, PlatformList(2)), (Purpose.UPDATE, create),
        (Purpose.UPDATE, LinkedDetail(2, uuid4(), "https://soomgo.com/unreviewed")),
    ):
        assert policy.facts(2, exact, purpose, target).availability == "unsupported"
    tampered = deepcopy(exact.reference)
    tampered["pages"][0]["page_url"] += "?changed=1"
    for row in (replace(exact, reference=tampered, is_supported=True), _soomgo_candidate(5)):
        assert not policy.qa_candidate(row)
        assert all(policy.facts(2, row, p).availability != "supported" for p in Purpose)
    for name in ("kmong", "prompie", "hiphopplaya"):
        row = platform_row(seeds[name])
        assert policy.facts(row.id, row, Purpose.READ).availability == "supported"
    for name in ("mule", "hiphople"):
        row = platform_row(next(s for s in load_seeds() if s.key == name))
        assert not policy.qa_candidate(row)
        assert all(policy.facts(row.id, row, p).availability == "unsupported" for p in Purpose)

    ordinary = create_runtime_app({**env, "DEV_QA_REFERENCE_POLICY_ENABLED": "false"}).state.services.support_policy
    assert ordinary.facts(2, exact, Purpose.CREATE, create).availability != "supported"
