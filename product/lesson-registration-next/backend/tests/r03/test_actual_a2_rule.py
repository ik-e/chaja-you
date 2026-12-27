"""Lesson conversion remains deterministic even with a model provider configured."""

from dataclasses import replace

from app.config import Settings
from app.main import compose_model_provider
from app.services.container import Services
from tests.r03.test_ai_transfer_settings import setup
from tests.r03.test_identity_api import Clock, FakeGoogle, mutate, signed_in
from tests.test_backend_candidate_conversion import _request, _seed


def test_playa_code_first_and_no_model_with_explicit_transfer_consent():
    db, client = setup()
    csrf = signed_in(client)
    account = db.accounts.get_by_google_sub("google-sub-1").id
    assert (
        mutate(
            client,
            "PATCH",
            "/account/settings",
            csrf,
            json={"ai_data_transfer": {"allowed": True, "policy_version": "notice-1"}},
        ).status_code
        == 200
    )
    svc = Services(uow_factory=db, google_verifier=FakeGoogle(), clock=Clock())
    compose_model_provider(
        svc,
        Settings(
            openai_api_key="fixture-only",
            openai_model="fixture",
            w03_max_input_tokens=10000,
            w03_max_output_tokens=1000,
            ma_max_input_tokens=10000,
            ma_max_output_tokens=1000,
            ai_transfer_policy_version="notice-1",
        ),
    )
    calls = []

    def fail(invocation):
        calls.append(invocation)
        raise AssertionError("conversion must not call an AI runtime")

    svc.ai_runtime.invoke = fail
    assert set(svc.ai_runtime._profiles) == {"w03-recovery-v1", "ma-v1"}

    def candidate(latest):
        req = replace(
            _request(_seed("hiphopplaya"), latest={"lesson": latest, "profile": {}}),
            account_id=account,
        )
        result = svc.converter.convert(req)
        form = svc.converter.convert_form(
            req.latest, req.snapshot.platform_id, snapshot=req.snapshot
        )
        return [
            next(i for i in r.items if i["field_id"] == "HIPHOPPLAYA-P05-F01")
            for r in (result, form)
        ]

    for result in candidate({"title": "기타 레슨"}):
        assert result["status"] == "READY" and result["produced_by"] == "CODE"
    for result in candidate(
        {"title": "rhythmic vocal coaching", "description": "individual guidance"}
    ):
        assert result["status"] == "NEEDS_INPUT" and result["value"] is None
    for result in candidate({"title": "rhythmic vocal coaching", "keywords": ["음악홍보", "홍보"]}):
        assert result["status"] == "NEEDS_INPUT" and result["value"] is None
    assert not calls
