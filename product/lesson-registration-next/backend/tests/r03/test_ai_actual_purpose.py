"""Prompie purpose stays code/user; common model safety remains independent."""

from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from tests.r03.test_platform_full_form_preview import _normal_package
from tests.test_backend_candidate_conversion import _request, _seed


def test_prompie_code_purpose_and_unresolved_free_text_require_user():
    seed = _seed("prompie")
    rules = next(r for r in candidate_rule_sets() if r.platform_key == seed["homepage_url"])
    engine = ConversionEngine(StaticRules([rules]))

    def candidate(text, count=1):
        package = {**_normal_package(), "description": text}
        req = _request(
            seed, latest={"lesson": {"title": "Fixture lesson", "packages": [package] * count}}
        )
        result = engine.convert(req)
        form = engine.convert_form(req.latest, req.snapshot.platform_id, snapshot=req.snapshot)
        return [
            next(i for i in r.items if i["field_id"] == "PROMPIE-P18-F02") for r in (result, form)
        ]

    for result in candidate("취미 목적"):
        assert result["status"] == "READY" and result["produced_by"] == "CODE"
    for text in ("앨범 발매 준비", "수업은 온라인 진행", "취미 입시"):
        for result in candidate(text):
            assert result["status"] == "NEEDS_INPUT" and result["value"] is None


def test_common_runtime_blocks_direct_identifiers_in_both_directions():
    from app.ports.model_provider import ModelResult, ModelStatus
    from tests.r03.test_ai_runtime import Clock, FakeProvider, inv, runtime

    for value in ("Email: fixture@example.invalid", "mobile 010-1234-5678", "ID: 900101-1234567"):
        clock = Clock()
        provider = FakeProvider()
        result = runtime(provider, clock).invoke(inv(clock, payload={"tasks": [{"text": value}]}))
        assert result.status == "policy_denied" and not provider.calls
        provider = FakeProvider(ModelResult(ModelStatus.OK, {"results": [{"text": value}]}, 10, 10))
        result = runtime(provider, clock).invoke(inv(clock))
        assert (
            result.status == "policy_denied" and result.result is None and len(provider.calls) == 1
        )
