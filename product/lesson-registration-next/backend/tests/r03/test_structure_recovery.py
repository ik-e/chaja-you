from app.adapters.mock.in_memory import InMemoryDatabase
from app.services.operations import structure_recovery as shared
import pytest


def key(digest="a"*64, version=1):
    return shared.change_key(1,1,version,"b"*64,"CREATE",digest)


def test_durable_singleflight_and_verified_marker():
    db=InMemoryDatabase()
    k=key()
    leader=shared.admit(db,k)
    assert leader.status=="leader"
    assert shared.admit(db,k).status=="pending"
    assert shared.finish(db,k,leader.task_id,verified=True)
    assert shared.admit(db,k).status=="verified"
    assert not shared.finish(db,k,leader.task_id,verified=False)
    assert shared.admit(db,key("c"*64)).status=="leader"
    assert shared.admit(db,key(version=2)).status=="leader"
    assert all(r.account_id is None for r in db.operations.rows)
    assert all([k for k in row.data if k in {"account_id","url","lesson_id","model_output"}]==[] for row in db.operations.rows)


def test_ambiguous_key_never_admitted():
    assert key(None) is None
    assert key("account:123") is None
    with pytest.raises(ValueError):
        shared.admit(InMemoryDatabase(),None)


def test_unknown_admission_not_replayed():
    from app.services.errors import MutationUnknown
    db=InMemoryDatabase()
    k=key()
    db.commit_script=["unknown_applied"]
    with pytest.raises(MutationUnknown):
        shared.admit(db,k)
    assert shared.admit(db,k).status=="pending"
    assert shared.admit(db,k).status=="pending"


def test_generic_records_reject_account_or_extra_data():
    from app.services.operations.writer import OperationWriter, OperationContractError
    db=InMemoryDatabase()
    with db.uow() as uow:
        w=OperationWriter(uow.operations)
        with pytest.raises(OperationContractError):
            w.request(1,shared.ACTION,{"change_key":key()})
        with pytest.raises(OperationContractError):
            w.request(None,shared.ACTION,{"change_key":key(),"account_id":1})
        rid=w.request(None,shared.ACTION,{"change_key":key()})
        with pytest.raises(OperationContractError):
            w.task(None,shared.TASK,(rid,),{"change_key":key(version=2)})


@pytest.mark.parametrize('resolution', ['verified', 'unknown', 'inactive', 'deadline'])
def test_adaptive_wait_is_read_only_and_respects_resolution_and_deadline(monkeypatch, resolution):
    db = InMemoryDatabase()
    k = key()
    leader = shared.admit(db, k)
    original_rows = len(db.operations.rows)
    clock = [0.0]
    sleeps = []

    def advance(seconds):
        sleeps.append(seconds)
        clock[0] = min(1.0, clock[0] + max(seconds, 1e-9))
        if len(sleeps) == 2 and resolution == 'verified':
            assert shared.finish(db, k, leader.task_id, verified=True)
        elif len(sleeps) == 2 and resolution == 'unknown':
            assert shared.finish(db, k, leader.task_id, verified=False)

    monkeypatch.setattr(shared, 'monotonic', lambda: clock[0])
    monkeypatch.setattr(shared, 'sleep', advance)
    result = shared.wait_for_resolution(db, k,
        lambda: resolution != 'inactive' or len(sleeps) < 2, seconds=1.0)
    assert result.status == ('verified' if resolution == 'verified' else 'hold')
    assert clock[0] <= 1.0 and all(0 < n <= .5 for n in sleeps)
    assert len(sleeps) >= 2 and sleeps[0] == .2 and sleeps[1] > .2
    # Only the fixture leader's resolution may add a record; the waiter never does.
    assert len(db.operations.rows) == original_rows + (1 if resolution in ('verified', 'unknown') else 0)
