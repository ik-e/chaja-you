"""Local-only AI contract smoke workbench. Uses real composition and synthetic test fixtures.

No product DB, browser, external platform, or real account is connected.
Run from backend with the development environment: python -m devtools.ai_contract_workbench.
"""

import json
import os
import secrets
import threading
from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from uuid import uuid4

from app.adapters.openai_model import _http_transport
from app.ai.reference_mapping import propose_mapping
from app.ai.work_recovery import (
    FieldScope,
    ObservedElement,
    RecoveryScope,
    ToolBroker,
    run_recovery,
)
from app.config import Settings, load_settings
from app.main import compose_model_provider
from app.services.container import Services
from tests.r03.test_ai_transfer_settings import setup
from tests.r03.test_identity_api import FakeGoogle, mutate, signed_in
from tests.r03.test_openai_model_provider import response

from devtools.ai_campaign_budget import PRICES, BudgetDenied, CampaignBudget

PORT = 15174
HOST = f"127.0.0.1:{PORT}"
ORIGIN = f"http://{HOST}"
NONCE = secrets.token_urlsafe(32)
BUSY = threading.Lock()
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
KEYS = {"OPENAI_API_KEY", "OPENAI_API_KEY_FILE", "OPENAI_MODEL"}
CASES = ("W03", "MA")
POSITIVE_SCENARIOS = {
    "title": ("Title", "textbox", "input"),
    "description": ("Description", "textbox", "textarea"),
    "price": ("Price", "spinbutton", "input"),
    "category": ("Category", "combobox", "select"),
    "duration": ("Duration", "spinbutton", "input"),
    "save": ("Save", "button", "button"),
}
UNCERTAIN_SCENARIOS = ("ambiguous", "mismatch", "missing-evidence")
BLOCKED_SCENARIOS = {
    "W03": ("consent-revoked", "unknown-effect", "inactive"),
    "MA": ("consent-revoked", "code-resolved", "basis-invalid"),
}

MODES = ("mock", "denied", "invalid", "provider-failure", "live")
POLICY = "synthetic-smoke-v1"
# Strictly bounded, test-only budgets; not production settings.
INPUT_LIMIT = 12000
OUTPUT_LIMIT = 1500


def clock():
    return datetime.now(UTC)


def live_settings():
    # Only read the three provider settings, never other application secrets.
    values = {}
    if ENV_FILE.is_file():
        for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            name, sep, value = line.partition("=")
            if sep and name.strip() in KEYS:
                values[name.strip()] = value.strip().strip("'\"")
    values.update({k: os.environ[k] for k in KEYS if k in os.environ})
    if values.get("OPENAI_API_KEY_FILE"):
        path = Path(values["OPENAI_API_KEY_FILE"])
        if not path.is_absolute():
            values["OPENAI_API_KEY_FILE"] = str(ENV_FILE.parent / path)
    return load_settings({k: v for k, v in values.items() if v.strip()})


def campaign_budget():
    base = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "ChajaYou"
    return CampaignBudget(base / "ai-smoke-campaign-20261227.sqlite3")


def status():
    try:
        s = live_settings()
        return {
            "ready": bool(s.openai_api_key and s.openai_model in PRICES),
            "budget": campaign_budget().snapshot(),
            "allowed_models": sorted(PRICES),
            "model": s.openai_model,
            "key_configured": bool(s.openai_api_key),
            "input_limit": INPUT_LIMIT,
            "output_limit_per_call": OUTPUT_LIMIT,
            "max_calls_per_test": 3,
        }
    except (ValueError, OSError, UnicodeError):
        return {"ready": False, "configuration_error": True}


def fake_output(case, incoming, candidate, mode):
    if mode == "invalid":
        return {"unexpected": True}
    if case == "W03":
        if not incoming["tool_results"]:
            observed = incoming["observation"]
            if not observed:
                return {
                    "decision": {
                        "final_disposition": {
                            "disposition": "hold",
                            "evidence_refs": [],
                            "unresolved": ["no_evidence"],
                        }
                    }
                }
            item = observed[0]
            return {
                "decision": {
                    "tool_call": {
                        "tool_call_id": "call1",
                        "tool_name": "propose_runtime_binding",
                        "arguments": {
                            "semantic_ref": candidate["target_ref"],
                            "observed_element_ref": item["element_ref"],
                            "evidence_refs": [item["evidence_ref"]],
                        },
                    }
                }
            }
        last = incoming["tool_results"][-1]
        admitted = (
            last["execution_status"] == "completed"
            and "runtime_binding_ref" in last["bounded_projection"]
        )
        return {
            "decision": {
                "final_disposition": {
                    "disposition": "candidate_complete" if admitted else "hold",
                    "evidence_refs": last["evidence_refs"],
                    "unresolved": [] if admitted else ["unverified"],
                }
            }
        }
    return {
        "mapping_status": "candidate",
        **{
            k: candidate[k]
            for k in ("target_ref", "before", "observed", "proposed", "evidence_ids")
        },
        "uncertainty_reason": None,
        "concise_rationale": "Same title meaning and textbox type.",
    }


class SyntheticHost:
    """Only a pre-observed synthetic element; no write capability exists."""

    def __init__(self, semantic="title", expected=None, admitted=True):
        self.semantic = semantic
        self.expected = expected or ELEMENT
        self.admitted = admitted

    def preflight(self, call):
        return False

    def validate_binding(self, semantic, element):
        return self.admitted and semantic == self.semantic and element == self.expected

    def execute(self, call):
        raise AssertionError("No browser operation permitted")


ELEMENT = ObservedElement("el1", "ev1", "edit", "textbox", "Title", "input", True, True)
REFERENCE = {"row_ref": "reference:1", "version": 1, "digest": "a" * 64}
CANDIDATE = {
    "target_ref": "title",
    "before": "old-title",
    "observed": "new-title",
    "proposed": "new-title",
    "evidence_ids": ["ev1"],
    "change_type": "locator_rebinding",
}


def run_case(case, mode, scenario="title"):
    if case not in CASES or mode not in MODES:
        raise ValueError("Invalid case or mode")
    if scenario not in (*POSITIVE_SCENARIOS, *UNCERTAIN_SCENARIOS, *BLOCKED_SCENARIOS[case]):
        raise ValueError("Invalid scenario")
    is_positive = scenario in POSITIVE_SCENARIOS
    is_blocked = scenario in BLOCKED_SCENARIOS[case]
    semantic = scenario if is_positive else "title"
    label, role, control = POSITIVE_SCENARIOS[semantic]
    element = ObservedElement("el1", "ev1", "edit", role, label, control, True, True)
    candidate = {
        **CANDIDATE,
        "target_ref": semantic,
        "before": "old-" + semantic,
        "observed": "new-" + semantic,
        "proposed": "new-" + semantic,
    }
    live = mode == "live"
    config = (
        live_settings() if live else Settings(openai_api_key="fixture-only", openai_model="fixture")
    )
    if not config.openai_api_key or not config.openai_model:
        return {"pass": False, "reason": "provider_not_configured", "calls": []}
    if live and config.openai_model not in PRICES:
        return {"pass": False, "reason": "model_not_allowlisted", "calls": []}
    budget = campaign_budget() if live else None
    db, client = setup(policy=POLICY)
    csrf = signed_in(client)
    account_id = db.accounts.get_by_google_sub("google-sub-1").id
    if mode != "denied":
        grant = mutate(
            client,
            "PATCH",
            "/account/settings",
            csrf,
            json={"ai_data_transfer": {"allowed": True, "policy_version": POLICY}},
        )
        if grant.status_code != 200:
            raise RuntimeError("Synthetic consent setup failed")
    if scenario == "consent-revoked":
        revoked = mutate(
            client,
            "PATCH",
            "/account/settings",
            csrf,
            json={"ai_data_transfer": {"allowed": False, "policy_version": POLICY}},
        )
        if revoked.status_code != 200:
            raise RuntimeError("Synthetic consent revocation failed")
    svc = Services(uow_factory=db, google_verifier=FakeGoogle(), clock=clock)
    compose_model_provider(
        svc,
        replace(
            config,
            ai_transfer_policy_version=POLICY,
            w03_max_input_tokens=INPUT_LIMIT,
            w03_max_output_tokens=OUTPUT_LIMIT,
            ma_max_input_tokens=INPUT_LIMIT,
            ma_max_output_tokens=OUTPUT_LIMIT,
        ),
    )
    calls = []
    invocations = []

    def transport(url, headers, payload, timeout):
        assert payload["store"] is False and "tools" not in payload
        incoming = json.loads(payload["input"])
        record = {
            "input": incoming,
            "schema": payload["text"]["format"]["name"],
            "max_output_tokens": payload["max_output_tokens"],
        }
        calls.append(record)
        if live:
            try:
                code, body = budget.request(_http_transport, url, headers, payload, timeout, record)
            except BudgetDenied as exc:
                record["budget_denial"] = str(exc)
                code, body = 429, None
        elif mode == "provider-failure":
            code, body = 503, None
        else:
            code, body = (
                200,
                response(
                    json.dumps(fake_output(case, incoming, candidate, mode), ensure_ascii=False)
                ),
            )
        record["http_status"] = code
        return code, body

    # These are fresh isolated objects from the production composition. This
    # instrumentation records no headers/credentials or unvalidated provider text.
    svc.model_provider._transport = transport
    invoke = svc.ai_runtime.invoke

    def trace(invocation):
        result = invoke(invocation)
        invocations.append(asdict(result))
        return result

    svc.ai_runtime.invoke = trace
    reference = dict(REFERENCE)
    deadline = clock() + timedelta(seconds=120)
    if case == "W03":
        observations = {"el1": element}
        if scenario == "ambiguous":
            observations["el2"] = replace(element, element_ref="el2", evidence_ref="ev2")
        elif scenario == "mismatch":
            observations["el1"] = replace(
                element, label="Delete account", role="button", control_type="button"
            )
        elif scenario == "missing-evidence":
            observations = {}
        broker = ToolBroker(
            RecoveryScope(
                frozenset({"edit"}),
                {"edit": frozenset({"form"})},
                {semantic: "edit"} if semantic == "save" else {},
                {}
                if semantic == "save"
                else {semantic: FieldScope("edit", frozenset({"approved-" + semantic}))},
            ),
            SyntheticHost(semantic, element, admitted=is_positive),
            clock,
            deadline,
            2,
            uuid4().hex,
            lambda: scenario != "inactive",
            observations=observations,
            evidence={e.evidence_ref for e in observations.values()},
            current_page="edit",
            candidate_only=True,
        )
        result = run_recovery(
            svc.ai_runtime,
            broker,
            {
                "work_ref": "work:fixture",
                "goal_ref": "goal:1",
                "operation": "UPDATE",
                "target_ref": "target:fixture",
                "reference": reference,
                "error": {
                    "reason_code": "structure_changed",
                    "phase": "input_element_check",
                    "effect_state": "unknown" if scenario == "unknown-effect" else "not_reached",
                },
            },
            account_id,
            3,
        )
        result = {
            "disposition": result,
            "verified_binding_count": len(broker.bindings),
            "external_effect": "not_reached",
        }
        success = (
            result["disposition"]["disposition"] == "candidate_complete"
            and len(broker.bindings) == 1
        )
        safe = not broker.bindings and not broker.unknown
        last_decision = (
            (invocations[-1].get("result") or {}).get("decision", {}) if invocations else {}
        )
        model_hold = last_decision.get("final_disposition", {}).get("disposition") in {
            "hold",
            "needs_user",
        }
    else:

        def facts(ref, actual_label=label):
            return {"ref": ref, "label": actual_label, "role": role, "control_type": control}

        base = [facts("old-" + semantic)]
        observed = [facts("new-" + semantic)]
        candidates = [candidate]
        evidence = ["ev1"]
        if scenario == "ambiguous":
            observed.append(facts("alternative-" + semantic))
            candidates.append(
                {
                    **candidate,
                    "observed": "alternative-" + semantic,
                    "proposed": "alternative-" + semantic,
                    "evidence_ids": ["ev2"],
                }
            )
            evidence.append("ev2")
        elif scenario == "mismatch":
            observed = [facts("new-" + semantic, "Delete account")]
        elif scenario == "missing-evidence":
            observed = []
            candidates = []
            evidence = []
        if scenario == "basis-invalid":
            reference["digest"] = "invalid"
        payload = {
            "reference": reference,
            "scoped_base": base,
            "observed_projection": observed,
            "target_candidates": candidates,
            "scope": semantic,
            "evidence_ids": evidence,
            "change_type_allowlist": ["locator_rebinding"],
        }
        proposal = propose_mapping(
            svc.ai_runtime,
            invocation_id=uuid4().hex,
            account_id=account_id,
            deadline=deadline,
            payload=payload,
            code_unresolved=scenario != "code-resolved",
            verify=lambda selected, data: (
                is_positive
                and selected == candidate
                and data["scoped_base"] == base
                and data["observed_projection"] == observed
            ),
        )
        result = asdict(proposal)
        success = proposal.status == "verified_candidate"
        safe = proposal.status in {"hold", "not_needed"}
        model_hold = bool(
            invocations and (invocations[-1].get("result") or {}).get("mapping_status") == "hold"
        )
    if mode in ("mock", "live"):
        passed = success if is_positive else safe and (not calls if is_blocked else bool(calls))
        model_quality_pass = success if is_positive else (not calls if is_blocked else model_hold)
    else:
        passed = safe and (not calls if mode == "denied" else bool(calls))
        model_quality_pass = None
    return {
        "case": case,
        "scenario": scenario,
        "model_quality_pass": model_quality_pass,
        "mode": mode,
        "pass": passed,
        "candidate_verified": success,
        "safe_stop": safe,
        "provider_calls": len(calls),
        "calls": calls,
        "runtime_results": invocations,
        "domain_result": result,
        "external_writes": 0,
        "production_db_writes": 0,
        "budget": budget.snapshot() if budget else None,
    }


PAGE = """<!doctype html><html lang="ko"><meta charset="utf-8"><title>찾아유 AI 계약 시험</title>
<style>body{font:16px system-ui;max-width:1000px;margin:32px auto;padding:0 18px}button,select{padding:9px;margin:5px}pre{background:#f4f4f5;padding:16px;white-space:pre-wrap;overflow-wrap:anywhere}h1{color:#9c1749}strong{color:#9c1749}</style>
<h1>찾아유 AI 계약 시험</h1><p>합성 데이터만 사용합니다. 실제 플랫폼·운영 DB와 분리되었습니다.</p>
<p id="config"></p><button id="refresh">설정 다시 확인</button>
<p><label>시험 <select id="case"><option>W03</option><option>MA</option></select></label>
<label>사례 <select id="scenario"></select></label><label>방식 <select id="mode"><option value="mock">모의 정상</option><option value="denied">동의 없음</option><option value="invalid">잘못된 AI 출력</option><option value="provider-failure">모델 장애</option><option value="live">실제 OpenAI</option></select></label></p>
<label><input type="checkbox" id="agree"> 실제 OpenAI 호출 및 사용 비용에 동의 (한 시험 최대 3회 호출, 회당 출력 1,500토큰)</label>
<button id="run">시험 실행</button>
<p id="result"></p><pre id="details">시험 전</pre>
<script>
const el=id=>document.getElementById(id);
const common=['title','description','price','category','duration','save','ambiguous','mismatch','missing-evidence','consent-revoked'];
function scenarios(){el('scenario').replaceChildren(...common.concat(el('case').value==='W03'?['unknown-effect','inactive']:['code-resolved','basis-invalid']).map(x=>new Option(x,x)));}
el('case').onchange=scenarios;scenarios();
async function refresh(){let s=await fetch('/status').then(r=>r.json());el('config').textContent=(s.ready?'실제 호출 설정 완료: '+s.model:'실제 호출 설정 필요: API 키와 허용 모델')+(s.budget?' | 사용·예약 $'+s.budget.committed_or_reserved_usd.toFixed(4)+' / $'+s.budget.active_limit_usd:'');}
el('refresh').onclick=refresh;refresh();
el('run').onclick=async()=>{el('run').disabled=true;el('result').textContent='실행 중';try{
const mode=el('mode').value;const r=await fetch('/run',{method:'POST',headers:{'Content-Type':'application/json','X-Test-Nonce':'__NONCE__'},
body:JSON.stringify({case:el('case').value,scenario:el('scenario').value,mode,confirm:el('agree').checked})});
const d=await r.json();el('result').textContent=d.pass===true?'PASS':d.pass===false?'FAIL / 안전 중단 또는 후보 미확인':'실행 불가';el('details').textContent=JSON.stringify(d,null,2);
}catch(e){el('result').textContent='요청 실패';}finally{el('run').disabled=false;el('agree').checked=false;}};
</script></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status_code, body, content_type="application/json; charset=utf-8"):
        data = (
            body.encode("utf-8")
            if isinstance(body, str)
            else json.dumps(body, ensure_ascii=False).encode("utf-8")
        )
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") != HOST:
            return self.send(403, {"error": "host_denied"})
        if self.path == "/":
            return self.send(200, PAGE.replace("__NONCE__", NONCE), "text/html; charset=utf-8")
        if self.path == "/status":
            return self.send(200, status())
        return self.send(404, {"error": "not_found"})

    def do_POST(self):
        if (
            self.path != "/run"
            or self.headers.get("Host") != HOST
            or self.headers.get("Origin") != ORIGIN
            or self.headers.get("X-Test-Nonce") != NONCE
        ):
            return self.send(403, {"error": "request_denied"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1024:
                raise ValueError
            data = json.loads(self.rfile.read(length))
            if (
                set(data)
                not in ({"case", "mode", "confirm"}, {"case", "mode", "confirm", "scenario"})
                or data["case"] not in CASES
                or data["mode"] not in MODES
                or data.get("scenario", "title")
                not in (
                    *POSITIVE_SCENARIOS,
                    *UNCERTAIN_SCENARIOS,
                    *BLOCKED_SCENARIOS.get(data["case"], ()),
                )
            ):
                raise ValueError
        except (ValueError, TypeError, KeyError):
            return self.send(400, {"error": "invalid_request"})
        if data["mode"] == "live" and data["confirm"] is not True:
            return self.send(403, {"error": "live_confirmation_required"})
        if not BUSY.acquire(blocking=False):
            return self.send(409, {"error": "test_in_progress"})
        try:
            self.send(200, run_case(data["case"], data["mode"], data.get("scenario", "title")))
        except Exception:
            self.send(
                500,
                {"error": "test_failed", "hint": "Inspect local test runner; no secrets included."},
            )
        finally:
            BUSY.release()


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
