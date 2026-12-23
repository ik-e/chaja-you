"""R05 mock adapters: port conformance and the behaviours R03 relies on (no network)."""

import base64
import hashlib
import threading
import time
import uuid
from datetime import UTC, datetime, timedelta

import pytest

from app.adapters.mock import (
    FakePlatform,
    FakePlatformWorld,
    MockAccessProbe,
    MockExternalCommands,
    MockGoogleProofVerifier,
    MockModelProvider,
    MockObjectStorage,
    MockProfileStore,
    MockRemoteViewer,
    operations_claim_verifier,
)
from app.ports.external import (
    EffectState,
    ExternalAccessProbe,
    ExternalCommands,
    ObservationScope,
    ObservationStatus,
    ProfileStore,
    RemoteViewer,
    Tri,
    WriteCommand,
)
from app.ports.google_proof import GoogleProofVerifier, ProofStatus
from app.ports.model_provider import ModelProvider, ModelRequest, ModelStatus
from app.ports.outcome import CommitOutcome
from app.ports.storage import ObjectStorage
from app.ports.types import (
    CreateTarget,
    LinkedDetail,
    NewOperation,
    OperationType,
    PlatformList,
    Purpose,
)

ACC, PID = 7, 3


def test_mocks_implement_ports():
    world = FakePlatformWorld(FakePlatform(PID))
    assert isinstance(MockGoogleProofVerifier("aud"), GoogleProofVerifier)
    assert isinstance(MockModelProvider(), ModelProvider)
    assert isinstance(MockObjectStorage(), ObjectStorage)
    assert isinstance(MockAccessProbe(world), ExternalAccessProbe)
    assert isinstance(MockExternalCommands(world, lambda c: True), ExternalCommands)
    assert isinstance(MockRemoteViewer(), RemoteViewer)
    assert isinstance(MockProfileStore(), ProfileStore)


# ---------------------------------------------------------------- Google proof
def test_google_mock_checks_audience_and_nonce():
    v = MockGoogleProofVerifier("client-1")
    token = v.mint("sub-123", "client-1", nonce="n1")
    assert v.verify(token, "client-1", nonce="n1").sub == "sub-123"
    assert v.verify(token, "client-2", nonce="n1").status is ProofStatus.INVALID
    assert v.verify(token, "client-1", nonce="other").status is ProofStatus.INVALID
    assert v.verify("eyJhbGciOi.not.mock", "client-1").status is ProofStatus.INVALID
    v.available = False
    assert v.verify(token, "client-1", nonce="n1").status is ProofStatus.UNAVAILABLE


# ---------------------------------------------------------------- model provider
def request(agent="preparation"):
    return ModelRequest(
        agent=agent,
        instructions="i",
        input={"x": 1},
        output_schema={"type": "object"},
        max_output_tokens=100,
        timeout_seconds=5,
    )


def test_model_mock_scripted_outputs_and_faults():
    m = MockModelProvider({"preparation": {"title": "t"}})
    assert m.generate(request()).output == {"title": "t"}
    assert m.generate(request("other")).status is ModelStatus.INVALID_OUTPUT
    m.next_status = ModelStatus.TIMEOUT
    assert m.generate(request()).status is ModelStatus.TIMEOUT
    assert m.generate(request()).status is ModelStatus.OK
    assert m.calls == ["preparation", "other", "preparation", "preparation"]


# ---------------------------------------------------------------- object storage
def sha(data: bytes) -> str:
    return base64.b64encode(hashlib.sha256(data).digest()).decode()


def test_storage_mock_upload_is_bound_to_grant():
    s, fid, data = MockObjectStorage(), uuid.uuid4(), b"\x89PNG....."
    s.issue_upload_grant(ACC, fid, len(data), "image/png", sha(data), 60)
    assert not s.upload(ACC, fid, data, "image/png", sha(b"other"))  # checksum mismatch refused
    assert not s.upload(ACC, fid, data + b"x", "image/png", sha(data))  # size mismatch refused
    assert not s.upload(ACC + 1, fid, data, "image/png", sha(data))  # foreign owner has no grant
    assert s.upload(ACC, fid, data, "image/png", sha(data))
    assert s.stat_staging(ACC, fid).sha256 == sha(data)


def test_storage_mock_promotion_idempotent_and_immutable():
    s, fid, data = MockObjectStorage(), uuid.uuid4(), b"\x89PNG....."
    s.issue_upload_grant(ACC, fid, len(data), "image/png", sha(data), 60)
    s.upload(ACC, fid, data, "image/png", sha(data))
    v1 = s.stat_staging(ACC, fid).version_id
    s.fault = "lose_response"
    assert s.promote_final(ACC, fid, v1).outcome is CommitOutcome.UNKNOWN  # copied, answer lost
    again = s.promote_final(ACC, fid, v1)
    assert again.outcome is CommitOutcome.COMMITTED and again.value == s.stat_final(ACC, fid)
    other = b"\x89PNG-other"
    s.issue_upload_grant(ACC, fid, len(other), "image/png", sha(other), 60)
    s.upload(ACC, fid, other, "image/png", sha(other))  # staging replay with new bytes
    assert (
        s.promote_final(ACC, fid, s.stat_staging(ACC, fid).version_id).outcome
        is CommitOutcome.NOT_COMMITTED
    )
    assert s.stat_final(ACC, fid).sha256 == sha(data)  # final never overwritten


# ---------------------------------------------------------------- external platform
def world_ok():
    return FakePlatformWorld(FakePlatform(PID, login={ACC: "ok"}))


def plan(field_id="title", value="기타 레슨"):
    """Shape of an approved W03 plan item as R03 passes it in WriteCommand.inputs."""
    return {"field_id": field_id, "value": value, "status": "READY", "value_type": "string"}


def create(claim=11, inputs=None):
    if inputs is None:
        inputs = (plan(),)
    return WriteCommand(
        claim_record_id=claim,
        work_record_id=10,
        account_id=ACC,
        target=CreateTarget(PID, uuid.uuid4()),
        purpose=Purpose.CREATE,
        reference_version=1,
        inputs=list(inputs),
        expected_effects=["listing_created"],
    )


@pytest.mark.parametrize(
    "login,expected",
    [
        ("ok", (Tri.NO, Tri.YES, Tri.YES)),
        ("login_required", (Tri.YES, Tri.YES, Tri.UNKNOWN)),
        ("wrong_account", (Tri.NO, Tri.YES, Tri.NO)),
        ("denied", (Tri.NO, Tri.YES, Tri.YES)),
    ],
)
def test_access_probe_returns_observations_only(login, expected):
    obs = MockAccessProbe(FakePlatformWorld(FakePlatform(PID, login={ACC: login}))).observe_access(
        ACC, PlatformList(PID), Purpose.CREATE
    )
    assert (obs.login_required, obs.login_reachable, obs.account_matches) == expected
    assert obs.permission is (
        Tri.NO if login == "denied" else Tri.YES if login == "ok" else Tri.UNKNOWN
    )


def test_create_then_observe():
    world = world_ok()
    ext = MockExternalCommands(world, lambda c: True)
    attempt = ext.execute(create(), reference={})
    assert attempt.effect is EffectState.CONFIRMED and attempt.url
    seen = ext.observe(ACC, PlatformList(PID), ObservationScope.LIST, reference={})
    assert seen.status is ObservationStatus.CONFIRMED and seen.items[0]["url"] == attempt.url


def test_lost_response_is_unknown_never_retried_and_readable():
    """Register -> response lost -> no second attempt -> read-only readback finds the listing."""
    world = world_ok()
    world.platforms[PID].fault = "lose_response"
    ext = MockExternalCommands(world, lambda c: True)
    first = ext.execute(create(claim=21), reference={})
    assert first.effect is EffectState.UNKNOWN and first.url is None
    second = ext.execute(create(claim=21), reference={})
    assert (
        second.effect is EffectState.NOT_REACHED and second.reason_code == "claim_already_attempted"
    )
    assert len(world.effects) == 1
    listing = ext.observe(ACC, PlatformList(PID), ObservationScope.LIST, reference={})
    assert len(listing.items) == 1  # the effect is found by reading only


def test_stop_before_effect_when_claim_unverified_or_login_missing():
    world = FakePlatformWorld(FakePlatform(PID, login={ACC: "login_required"}))
    assert (
        MockExternalCommands(world, lambda c: False).execute(create(), {}).reason_code
        == "claim_unverified"
    )
    assert (
        MockExternalCommands(world, lambda c: True).execute(create(), {}).reason_code
        == "auth_required"
    )
    assert world.effects == [] and world.platforms[PID].listings == {}


def test_rejected_attempt_is_failed_without_effect():
    world = world_ok()
    world.platforms[PID].fault = "reject"
    attempt = MockExternalCommands(world, lambda c: True).execute(create(), {})
    assert attempt.effect is EffectState.FAILED and world.platforms[PID].listings == {}


def test_update_delete_only_own_listing():
    world = world_ok()
    ext = MockExternalCommands(world, lambda c: True)
    url = ext.execute(create(claim=31), {}).url
    lesson_id = uuid.uuid4()
    upd = WriteCommand(
        32,
        10,
        ACC,
        LinkedDetail(PID, lesson_id, url),
        Purpose.UPDATE,
        1,
        inputs=[plan(value="새 제목")],
    )
    assert ext.execute(upd, {}).effect is EffectState.CONFIRMED
    assert world.platforms[PID].listings[url].content["title"] == "새 제목"
    foreign = WriteCommand(33, 10, ACC + 1, LinkedDetail(PID, lesson_id, url), Purpose.DELETE, 1)
    world.platforms[PID].login[ACC + 1] = "ok"
    assert (
        ext.execute(foreign, {}).reason_code == "target_not_found"
        and url in world.platforms[PID].listings
    )
    delete = WriteCommand(34, 10, ACC, LinkedDetail(PID, lesson_id, url), Purpose.DELETE, 1)
    assert (
        ext.execute(delete, {}).effect is EffectState.CONFIRMED
        and url not in world.platforms[PID].listings
    )


def test_claim_verifier_reads_committed_claim_from_postgres(factory, account):
    """The mock refuses to act unless a matching claim TASK is committed in the V12 operations table."""
    with factory() as uow:
        req = uow.operations.append(
            NewOperation(account, 3, OperationType.REQUEST, "W03_ACCEPT", (), {})
        )
        claim = uow.operations.append(
            NewOperation(
                account,
                3,
                OperationType.TASK,
                "CREATE_EXTERNAL",
                (req,),
                {
                    "execution_claim": True,
                    "goal_index": 0,
                    "scope_key": "fake:acct",
                    "platforms_version": 1,
                },
            )
        )
        assert uow.commit() is CommitOutcome.COMMITTED
    world = FakePlatformWorld(FakePlatform(PID, login={account: "ok"}))
    ext = MockExternalCommands(world, operations_claim_verifier(factory))
    base = dict(
        work_record_id=req,
        account_id=account,
        target=CreateTarget(PID, uuid.uuid4()),
        reference_version=1,
    )
    assert (
        ext.execute(
            WriteCommand(claim_record_id=req, purpose=Purpose.CREATE, **base), {}
        ).reason_code
        == "claim_unverified"
    )
    assert (
        ext.execute(
            WriteCommand(claim_record_id=claim, purpose=Purpose.DELETE, **base), {}
        ).reason_code
        == "claim_unverified"
    )
    assert (
        ext.execute(WriteCommand(claim_record_id=claim, purpose=Purpose.CREATE, **base), {}).effect
        is EffectState.CONFIRMED
    )


# ---------------------------------------------------------------- viewer and profiles
def test_viewer_is_short_lived_and_revocable():
    v = MockRemoteViewer()
    soon = datetime.now(UTC) + timedelta(minutes=5)
    v.open(ACC, 1, PID, "https://fake-platform.invalid/login", soon)
    v.open(ACC, 2, PID, "https://fake-platform.invalid/login", soon)
    with pytest.raises(ValueError):
        v.open(
            ACC,
            3,
            PID,
            "https://fake-platform.invalid/login",
            datetime.now(UTC) + timedelta(days=1),
        )
    v.revoke(ACC, 1)
    assert list(v.open_grants) == [(ACC, 2)]
    v.revoke(ACC)
    assert v.open_grants == {}


def test_profile_purge_only_named_generation():
    p = MockProfileStore()
    p.add(ACC, 1, creation_task_id=100)
    p.add(ACC, 2, creation_task_id=200)
    p.purge(ACC, 1, creation_task_id=999)  # different generation: kept
    assert p.exists(ACC, 1)
    p.purge(ACC, 1, creation_task_id=100)
    assert not p.exists(ACC, 1) and p.list_retained(ACC) == [(ACC, 2, 200)]
    p.purge(ACC, None, None)
    assert p.list_retained() == []


# ---------------------------------------------------------------- R03 consumption (PR #146 review, 2026-12-21)
from app.ports.external import FieldState  # noqa: E402
from app.services.external import verify_read  # noqa: E402
from app.services.write_projection import title_confirmation  # noqa: E402


def test_w02_list_items_carry_observation_accepted_by_r03():
    world = world_ok()
    ext = MockExternalCommands(world, lambda c: True)
    first = ext.execute(create(claim=41), {}).url
    second = ext.execute(create(claim=42, inputs=(plan(value="피아노 레슨"),)), {}).url
    world.platforms[PID].listings[second].content["review"] = "4.9"
    evidence = ext.observe(ACC, PlatformList(PID), ObservationScope.LIST, reference={})
    read = verify_read(PlatformList(PID), ObservationScope.LIST, evidence, links={})
    assert read.status is ObservationStatus.CONFIRMED and read.error is None
    assert [i["url"] for i in read.items] == [first, second]  # nothing dropped
    assert read.items[1]["observation"]["review"]["value"] == "4.9"
    assert read.items[0]["observation"]["registration_status"]["state"] == "present"
    assert read.items[0]["observation"]["review"]["state"] == "absent"


def test_i01_detail_fields_have_id_state_value_evidence():
    world = world_ok()
    ext = MockExternalCommands(world, lambda c: True)
    url = ext.execute(create(claim=51, inputs=(plan(value="드럼 레슨"),)), {}).url
    lesson_id = uuid.uuid4()
    evidence = ext.observe(
        ACC, LinkedDetail(PID, lesson_id, url), ObservationScope.DETAIL, reference={}
    )
    titles = [f for f in evidence.fields if f.field_id == "title"]
    assert (
        len(titles) == 1
        and titles[0].state is FieldState.PRESENT
        and titles[0].value == "드럼 레슨"
    )
    assert titles[0].evidence_ref and all(f.evidence_ref for f in evidence.fields)
    read = verify_read(
        LinkedDetail(PID, lesson_id, url), ObservationScope.DETAIL, evidence, links={}
    )
    assert read.status is ObservationStatus.CONFIRMED and read.items[0]["title"] == "드럼 레슨"


def test_w03_attempt_observed_title_confirms_approved_plan():
    world = world_ok()
    approved = plan(value="첼로 레슨")
    attempt = MockExternalCommands(world, lambda c: True).execute(
        create(claim=61, inputs=(approved,)), {}
    )
    assert attempt.effect is EffectState.CONFIRMED
    assert title_confirmation(approved, attempt) == "confirmed"
    assert title_confirmation(plan(value="다른 제목"), attempt) == "failed"


def test_same_claim_concurrently_reaches_platform_once():
    """Regression (PR #146 review): concurrent execute calls with one claim, through two adapter instances."""
    world = world_ok()

    def slow_verify(command):
        time.sleep(0.05)  # widen the window between check and use
        return True

    adapters = [MockExternalCommands(world, slow_verify), MockExternalCommands(world, slow_verify)]
    gate = threading.Barrier(8)
    results = []

    def run(i):
        gate.wait()
        results.append(adapters[i % 2].execute(create(claim=71), {}))

    threads = [threading.Thread(target=run, args=(i,)) for i in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(world.effects) == 1 and len(world.platforms[PID].listings) == 1
    assert sorted(r.effect.value for r in results) == ["confirmed"] + ["not_reached"] * 7
    assert {r.reason_code for r in results if r.effect is EffectState.NOT_REACHED} == {
        "claim_already_attempted"
    }


def test_claim_verifier_refuses_a_claim_that_already_has_an_end(factory, account):
    """A claim closed by S04 takeover (END UNKNOWN) can never start an effect afterwards (R03 request)."""
    with factory() as uow:
        req = uow.operations.append(
            NewOperation(account, 3, OperationType.REQUEST, "W03_ACCEPT", (), {})
        )
        claim = uow.operations.append(
            NewOperation(
                account,
                3,
                OperationType.TASK,
                "CREATE_EXTERNAL",
                (req,),
                {
                    "execution_claim": True,
                    "goal_index": 0,
                    "scope_key": "fake:end",
                    "platforms_version": 1,
                },
            )
        )
        uow.operations.append(
            NewOperation(
                account,
                3,
                OperationType.END,
                None,
                (claim,),
                {"outcome": "UNKNOWN", "errors": [{"code": "EXTERNAL_EFFECT_UNKNOWN"}]},
            )
        )
        assert uow.commit() is CommitOutcome.COMMITTED
    world = FakePlatformWorld(FakePlatform(PID, login={account: "ok"}))
    cmd = WriteCommand(
        claim, req, account, CreateTarget(PID, uuid.uuid4()), Purpose.CREATE, 1, inputs=[plan()]
    )
    attempt = MockExternalCommands(world, operations_claim_verifier(factory)).execute(cmd, {})
    assert attempt.effect is EffectState.NOT_REACHED and attempt.reason_code == "claim_unverified"
    assert world.effects == []
