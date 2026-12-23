"""AI 실행기(가드레일)와 Reference 변경 저장."""
import json, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import pytest
from common import *
from app.ai.runtime import AgentProfile, AIRuntime, Invocation
from app.ports.model_provider import ModelResult, ModelStatus
from app.services.errors import Conflict, MutationUnknown, Unprocessable
from app.services.reference.change import Observation, ReferenceChangeService

OBJ = {"type": "object", "properties": {"t": {"type": "string"}}, "required": ["t"], "additionalProperties": False}


class P:
    def __init__(self, f): self.f, self.n = f, 0
    def generate(self, r): self.n += 1; return self.f(r)


def rt(f, **k): p = P(f); return p, AIRuntime(p, {"x": AgentProfile("MA", frozenset({"svc"}), OBJ, OBJ, "i", 100, 100)}, lambda: datetime.now(UTC), **k)
def inv(i="1", **o): return Invocation(**{**dict(invocation_id=i, caller="svc", agent="MA", profile_ref="x", account_id=1, payload={"t": "a"}, deadline=datetime.now(UTC) + timedelta(seconds=5), prerequisite_ok=True), **o})
OK = lambda r: ModelResult(ModelStatus.OK, {"t": "b"}, 1, 1)


def test_ai_guardrails(caplog):
    caplog.set_level("DEBUG"); p, r = rt(OK); assert r.invoke(inv()).status == "ok"; n = p.n
    for o in (dict(caller="evil"), dict(agent="A2"), dict(profile_ref="none"), dict(prerequisite_ok=False), dict(payload={"t": "a", "z": 1}), dict(payload={"t": "a" * 200})):
        assert r.invoke(inv(**o)).status == "policy_denied"
    assert r.invoke(inv(deadline=datetime.now(UTC) - timedelta(seconds=1))).status == "timeout" and p.n == n
    def boom(e):
        def f(_): raise e
        return f
    for f, st in ((boom(TimeoutError("SECRET")), "timeout"), (boom(ConnectionError("SECRET")), "provider_failure"), (boom(RuntimeError("SECRET")), "unknown"),
                  (lambda r: ModelResult(ModelStatus.OK, {"z": 1}, 1, 1), "invalid_output"), (lambda r: ModelResult(ModelStatus.OK, None, 1, 1), "invalid_output"), (lambda r: ModelResult(ModelStatus.REFUSED, None, 1, 1), "policy_denied")):
        x = rt(f)[1].invoke(inv()); assert x.status == st and x.result is None
    assert "SECRET" not in caplog.text


def test_ai_capacity_and_unknown_usage():
    ev = threading.Event(); p, r = rt(lambda q: (ev.wait(3), OK(q))[1], global_limit=2)
    with ThreadPoolExecutor(3) as ex:
        a = ex.submit(r.invoke, inv("a")); time.sleep(.1); assert r.invoke(inv("b")).status == "capacity_exceeded"
        b = ex.submit(r.invoke, inv("c", account_id=2)); time.sleep(.1); assert r.invoke(inv("d", account_id=3)).status == "capacity_exceeded"; ev.set(); assert a.result().status == b.result().status == "ok"
    p, r = rt(lambda q: ModelResult(ModelStatus.OK, {"t": "b"}), token_pool=200); assert r.invoke(inv("u")).usage_input is None and r.invoke(inv("v")).status == "capacity_exceeded"
    r.reconcile("u", 5); assert r.invoke(inv("w")).status == "ok"


def refsvc(e, verify=lambda *a: True):
    s = json.loads(next((TARGET.parent / "criteria").rglob("json-values.schema.json")).read_text()); svc = ReferenceChangeService(e.factory, s, verify)
    from app.services.transaction import run_read
    base = run_read(e.factory, lambda u: svc._current(u, e.homepage)); return svc, base


def obs(e, k="a", status="complete"):
    u = e.homepage + "/"; item = json.loads(json.dumps(ITEM).replace("@", k)); return Observation(status, [{"page_url": u, "items": [item]}], {u: ("ev",)})


def make_item():
    from app.adapters.platform_seed import load_seeds
    for s in load_seeds():
        for p in s.reference["pages"]:
            if p["items"]: return p["items"][0]


ITEM = make_item()


def test_reference_change_race_and_unknown_commit():
    e = Env(); svc, base = refsvc(e); r = svc.compare(base, obs(e)); print(r.status); assert r.status == "CHANGED"
    for st in ("partial", "unknown", "failed", "??"): assert svc.compare(base, obs(e, status=st)).status != "CHANGED"
    assert refsvc(e, lambda *a: False)[0].compare(base, obs(e)).status == "HOLD"
    def go(_):
        try: return svc.save(base, obs(e)).version
        except (Conflict, MutationUnknown) as x: return type(x).__name__
    with ThreadPoolExecutor(6) as ex: got = list(ex.map(go, range(6)))
    print(got); assert got.count(2) == 1 and sql(e.db, "SELECT count(*) FROM platforms")[0][0] == 2
    for mode in ("lost", "dropped"):
        e = Env(); svc, base = refsvc(e); e.factory.arm(**{mode: {1}})
        try: out = svc.save(base, obs(e)).version
        except Exception as x: out = type(x).__name__
        n = sql(e.db, "SELECT count(*) FROM platforms")[0][0]; print(mode, out, n); assert (out == 2) == (n == 2)
