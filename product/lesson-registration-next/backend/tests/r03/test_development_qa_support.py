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
        expected = ("unverified" if key == "mule" else
            "unsupported" if key == "soomgo" and purpose in {Purpose.CREATE, Purpose.DELETE} else "supported")
        assert policy.facts(row.id, row, purpose).availability == expected
        if expected == "supported":
            assert policy.facts(row.id, row, purpose).reason_code == "development_qa_only"
            changed = replace(row, reference={**row.reference, "version":row.reference["version"] + 1})
            assert policy.facts(row.id, changed, purpose).availability == "unverified"
    assert not row.is_supported
