"""Reference-pinned native save-control recovery. No live activation by default.

The first claim can fail only in a read-only preflight. A second claim may use
an AI-proposed opaque binding, verified against a unique reviewed semantic
control. The model never writes, sends a URL, selector, or material value.
The original native executor performs the entire already-approved command.
"""

import json
import re
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import timedelta
from urllib.parse import urlsplit

from app.adapters.browser.navigation import page_access_failure
from app.adapters.browser.recovery_proof import (
    ReadOnlyEffectFence,
    capture_owned_create_scope,
    capture_soomgo_update_scope,
)
from app.adapters.browser.write_plan import WritePlanRejected, execution_selector
from app.ai.work_recovery import HostResult, ObservedElement, RecoveryScope, ToolBroker
from app.ports.external import AttemptEvidence, EffectState, WriteFailureStage
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import is_safe_business_url


@dataclass(frozen=True)
class SaveSpec:
    selector: str
    label: str
    control_type: str
    scope: str = "body"


# R05/R03 exact native paths (Reference seeds). CSS-ID platforms require a
# separately reviewed literal label/type, rather than guessing button text.
_NATIVE = {
    "https://kmong.com": ("CREATE", 'role=button[name="다음"]', "다음", "button"),
    "https://hiphople.com": ("CREATE", "css=#cmd_reg", None, None),
    "https://hiphopplaya.com": ("CREATE", "css=#submit_button", None, None),
    "https://prompie.com": ("CREATE", "css=#save-lesson", None, None),
    "https://soomgo.com": ("UPDATE", None, None, None),
}


def load_reviewed_scopes(raw: str | None):
    """Operator-reviewed exact read URLs and semantic facts, pinned by Reference digest.

    Cannot synthesize missing platform evidence or widen existing host policy.
    Empty configuration is disabled. Unknown/malformed entries fail closed.
    """
    if not raw:
        return {}
    try:
        value = json.loads(raw)
        if not isinstance(value, dict):
            return {}
        scopes = {}
        for origin, entry in value.items():
            if origin not in _NATIVE or not isinstance(entry, dict):
                continue
            if set(entry) - {"reference_digest", "read_urls", "save_label", "save_type"}:
                continue
            digest = entry.get("reference_digest")
            urls = entry.get("read_urls")
            if (
                not isinstance(digest, str)
                or len(digest) != 64
                or any(c not in "0123456789abcdef" for c in digest)
                or not isinstance(urls, list)
                or not 1 <= len(urls) <= 1024
                or not all(
                    isinstance(u, str) and is_safe_business_url(u) and urlsplit(u).scheme == "https"
                    for u in urls
                )
            ):
                continue
            label = entry.get("save_label")
            typ = entry.get("save_type")
            if label is not None and (not isinstance(label, str) or not 1 <= len(label) <= 80):
                continue
            if typ is not None and typ not in {"button", "input"}:
                continue
            if (label is None) != (typ is None):
                continue
            scopes[origin] = (digest, frozenset(urls), label, typ)
        return scopes
    except (ValueError, TypeError):
        return {}


def _fact(locator):
    # Static control labels only; never inspect business values or raw HTML.
    return locator.evaluate("""n=>{const t=n.tagName.toLowerCase();const typ=(n.getAttribute('type')||'').toLowerCase();
      if(t!=='button' && !(t==='input' && ['submit','button'].includes(typ)))return null;
      if(t==='button' && typ==='reset')return null;
      const label=(n.getAttribute('aria-label')||(t==='button'?n.textContent:n.value)||'').trim();
      return {role:'button',label,control_type:t};}""")


def _candidate(page, spec):
    root = page.locator(spec.scope)
    if root.count() != 1 or not root.is_visible():
        return None
    nodes = root.locator('button,input[type="submit"],input[type="button"]')
    if nodes.count() > 128:
        return None
    expected = {"role": "button", "label": spec.label, "control_type": spec.control_type}
    matches = [n for n in nodes.all() if n.is_visible() and _fact(n) == expected]
    return matches[0] if len(matches) == 1 else None


# Only recognized generic control vocabulary is eligible. Dynamic identifiers,
# absent stable attributes, arbitrary text and account-specific values are not
# a cross-account structure identity. Persist only the digest, never raw DOM.
_GENERIC_WORDS = frozenset({
    "save", "submit", "register", "publish", "button", "btn", "lesson", "gig",
    "profile", "form", "confirm", "apply", "create", "update", "edit", "native",
    "new", "changed", "service", "post", "write",
})


def _generic_control_digest(page, spec, profile, command, reference):
    candidate = _candidate(page, spec)
    if candidate is None or page.locator(execution_selector(spec.selector)).count() != 0:
        return None
    attrs = candidate.evaluate("""n=>({id:n.id||'',name:n.getAttribute('name')||'',
        test_id:n.getAttribute('data-testid')||'',type:n.getAttribute('type')||''})""")
    if not isinstance(attrs, dict) or set(attrs) != {"id", "name", "test_id", "type"}:
        return None
    facts = {}
    for k in ("id", "name", "test_id"):
        value = attrs[k]
        if not isinstance(value, str):
            return None
        if not value:
            continue
        # CamelCase is normalized only for validation, not hashing.
        words = re.sub(r"([a-z])([A-Z])", r"\1-\2", value).lower()
        if not re.fullmatch(r"[a-z]+(?:[-_][a-z]+)*", words) or not set(re.split(r"[-_]", words)) <= _GENERIC_WORDS:
            return None
        facts[k] = value
    if not facts or attrs["type"] not in {"", "button", "submit"}:
        return None
    return canonical_digest(["native-save-generic-v1", profile.origin, command.purpose.value,
        canonical_digest(reference), spec.selector, spec.scope, spec.label, spec.control_type,
        facts, attrs["type"]])


def _native_spec(profile, command, reference, entry):
    origin = profile.origin
    if origin not in _NATIVE or entry[0] != canonical_digest(reference):
        return None
    operation, selector, label, typ = _NATIVE[origin]
    if command.purpose.value != operation:
        return None
    if origin == "https://soomgo.com":
        from app.adapters.browser.soomgo_services import GROUP_SAVE, compile_soomgo_update

        groups = compile_soomgo_update(command, reference)
        if len(groups) != 1:
            return None
        group = next(iter(groups))
        selector = GROUP_SAVE[group]
        label = {"intro": "저장", "description": "저장하기", "faq": "등록하기"}.get(group)
        typ = "button"
        scope = '[role="dialog"]:has(input[name="nickName"])' if group == "intro" else "body"
        if entry[2] is not None and entry[3] is not None:
            label, typ = entry[2], entry[3]
        return SaveSpec(selector, label, typ, scope)
    if entry[2] is not None and entry[3] is not None:
        label, typ = entry[2], entry[3]
    if not label or not typ:
        return None
    return SaveSpec(selector, label, typ)


def _prepare(page, profile, command, reference):
    from urllib.parse import quote

    from app.adapters.browser.board import ROUTES, compile_board_plan
    from app.adapters.browser.prompie_lesson import (
        ADD,
        compile_prompie_plan,
        resolve_approved_service,
    )

    origin = profile.origin
    if origin == "https://soomgo.com":
        from app.adapters.browser.soomgo_services import _open_update_group, compile_soomgo_update

        groups = compile_soomgo_update(command, reference)
        _open_update_group(page, next(iter(groups)))
        return page.url
    if origin == "https://prompie.com":
        code = resolve_approved_service(page, reference, command.prompie_service)
        compile_prompie_plan(command, reference, code)
        url = ADD.format(service_code=quote(code, safe=""))
    elif origin in ROUTES:
        route = compile_board_plan(command, reference, origin).route
        url = route.create
    elif origin == "https://kmong.com":
        # Full composite native writer validates all approved inputs before any
        # draft creation; here only the already-pinned first-page action is read.
        url = "https://kmong.com/my-gigs/new"
        if not any(
            p.get("page_url") == url
            and any(
                i.get("locator", {}).get("fixed") == 'role=button[name="다음"]'
                and any(
                    a.get("type") == "CLICK" and a.get("effect", {}).get("operation") == "CREATE"
                    for a in i.get("actions", [])
                )
                for i in p.get("items", [])
            )
            for p in reference.get("pages", [])
        ):
            raise WritePlanRejected("reference_operation_missing")
    else:
        raise WritePlanRejected("purpose_not_writable")
    response = page.goto(url, wait_until="domcontentloaded")
    if page_access_failure(
        response.status if response is not None else None, exact_page=page.url == url
    ):
        raise WritePlanRejected("page_unavailable")
    return url


class NativeRecoveryCandidate:
    def __init__(self, context, profile, command, reference, spec, urls, clock, deadline, execute):
        self.context = context
        self.profile = profile
        self.command = command
        self.reference = reference
        self.spec = spec
        self.urls = urls
        self.clock = clock
        self.deadline = deadline
        self.execute_native = execute
        self.form_url = None
        self.proof = None
        self.generic_recovery_digest = None

    @contextmanager
    def _fenced(self, count):
        if self.clock() >= self.deadline:
            raise RuntimeError("recovery deadline")
        if any(p.url != "about:blank" for p in self.context.pages):
            raise RuntimeError("owner context not quiescent")
        pages = []
        fence = None
        try:
            pages = [self.context.new_page() for _ in range(count)]
            fence = ReadOnlyEffectFence(
                self.context, pages, self.urls, service_workers_blocked=True
            )
            yield pages, fence
        finally:
            # No recovery page or scoped request guard survives an IPC call.
            for p in pages:
                try:
                    p.close()
                except Exception:
                    pass
            if fence is not None:
                fence.close()

    def snapshot(self, page):
        if self.profile.origin == "https://soomgo.com":
            return capture_soomgo_update_scope(page, self.profile, self.command, self.reference)
        return capture_owned_create_scope(page, self.profile, self.command, self.reference)

    def _element(self, page):
        candidate = _candidate(page, self.spec)
        if candidate is None:
            return None
        identity = canonical_digest(
            ["form", "native-save", self.form_url, self.spec.label, self.spec.control_type]
        )[:24]
        return ObservedElement(
            "el:" + identity,
            "ev:" + identity,
            "form",
            "button",
            self.spec.label,
            self.spec.control_type,
            True,
            candidate.is_enabled(),
        )

    def stage(self):
        """Return actual first-attempt non-effect evidence only if proof is complete."""
        from app.adapters.browser.recovery_proof import PreEffectWitness

        try:
            with self._fenced(2) as ((form, observer), fence):
                before = self.snapshot(observer)
                if before is None or not fence.complete():
                    return None
                first = [before]
                witness = PreEffectWitness(
                    self.command,
                    before.scope_key,
                    lambda: (
                        first.pop()
                        if first
                        else self.snapshot(observer)
                        if fence.complete()
                        else None
                    ),
                )
                self.form_url = _prepare(form, self.profile, self.command, self.reference)
                old = form.locator(execution_selector(self.spec.selector))
                # A visible original binding, even disabled, is not locator drift.
                if old.count() > 0 or not fence.complete() or self._element(form) is None:
                    return None
                attempt = AttemptEvidence(
                    EffectState.NOT_REACHED,
                    self.command.claim_record_id,
                    reason_code="structure_changed",
                    failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK,
                )
                proof = witness.conclude(attempt)
                if proof is None or not fence.complete():
                    return None
                self.proof = proof
                self.generic_recovery_digest = _generic_control_digest(form, self.spec, self.profile, self.command, self.reference)
                return attempt
        except Exception:
            return None

    def _observe(self):
        try:
            with self._fenced(1) as (pages, fence):
                page = pages[0]
                if _prepare(page, self.profile, self.command, self.reference) != self.form_url:
                    return None
                result = self._element(page)
                if self.generic_recovery_digest is not None and _generic_control_digest(page, self.spec, self.profile, self.command, self.reference) != self.generic_recovery_digest:
                    return None
                return result if fence.complete() else None
        except Exception:
            return None

    def preflight(self, call):
        return (
            call.page_ref == "form"
            and call.tool_name in {"navigate", "observe"}
            and self.clock() < self.deadline
        )

    def execute(self, call):
        observed = self._observe()
        if observed is None:
            return HostResult("not_reached", "not_reached")
        if call.tool_name == "navigate":
            return HostResult("completed", "not_reached")
        if call.tool_name == "observe":
            return HostResult("completed", "not_reached", (observed.evidence_ref,), (observed,))
        return HostResult("not_reached", "not_reached")

    def validate_binding(self, semantic_ref, element):
        # Enabled status can change as approved fields are filled; exact control
        # semantic identity is independently revalidated at the native click.
        observed = self._observe()
        return (
            semantic_ref == "native-save"
            and observed is not None
            and observed.element_ref == element.element_ref
            and observed.evidence_ref == element.evidence_ref
        )

    def build(self, command, invocation, deadline):
        scope = RecoveryScope(
            frozenset({"form"}), {"form": frozenset({"save-control"})}, {"native-save": "form"}, {}
        )
        return ToolBroker(
            scope,
            self,
            self.clock,
            min(deadline, self.deadline),
            8,
            invocation,
            lambda: self.clock() < self.deadline,
            current_page="form",
            candidate_only=True,
        )

    def _unchanged(self):
        if self.proof is None:
            return False
        try:
            with self._fenced(1) as (pages, fence):
                observed = self.snapshot(pages[0])
                return (
                    observed is not None
                    and observed.complete
                    and fence.complete()
                    and canonical_digest({"scope": observed.scope_key, "facts": observed.facts})
                    == self.proof.before_digest
                )
        except Exception:
            return False

    def readback(self, command, broker):
        if self._unchanged():
            return AttemptEvidence(
                EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code="precondition_failed",
                failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK,
            )
        return AttemptEvidence(
            EffectState.UNKNOWN,
            command.claim_record_id,
            reason_code="response_lost",
            failure_stage=WriteFailureStage.UNKNOWN,
        )

    def continue_native(self, command, broker):
        bindings = list(broker.bindings.values())
        if (
            len(bindings) != 1
            or bindings[0][0] != "native-save"
            or not self.validate_binding(*bindings[0])
            or not self._unchanged()
        ):
            return self.readback(command, broker)

        # Code-owned resolver rechecks the unique semantic control in the native
        # writer's exact form, immediately before the ordinary guarded submit.
        def resolve(page, original):
            if page.url != self.form_url or original != self.spec.selector:
                raise WritePlanRejected("reference_locator_unresolved")
            matched = _candidate(page, self.spec)
            if matched is None or (self.generic_recovery_digest is not None and _generic_control_digest(page, self.spec, self.profile, self.command, self.reference) != self.generic_recovery_digest):
                raise WritePlanRejected("reference_locator_unresolved")
            if self.profile.origin == "https://hiphople.com":
                if matched.evaluate(
                    "n=>({action:n.form?.action,method:n.form?.method,type:n.type})"
                ) != {"action": "https://hiphople.com/", "method": "post", "type": "submit"}:
                    raise WritePlanRejected("reference_locator_unresolved")
            return matched

        return self.execute_native(command, resolve)


def try_stage_native_save(
    owner_page, runner, profile, command, reference, registry, reviewed, clock
):
    entry = reviewed.get(profile.origin)
    if (
        entry is None
        or command.materials
        or any(row.get("value_type") in {"file", "file[]"} for row in command.inputs)
    ):
        return None
    if not getattr(runner.settings, "block_service_workers", False):
        return None
    try:
        spec = _native_spec(profile, command, reference, entry)
        if spec is None:
            return None
        # Except for explicit existing CDN allowlists, no other origin can enter
        # recovery's exact read scope. Reject rather than silently widen it.
        hosts = profile.allowed_hosts
        from app.adapters.browser.writer import _PLAYA_EDITOR_ASSETS, _PLAYA_EDITOR_HOST

        def reviewed_host(url):
            parts = urlsplit(url)
            if parts.hostname in {"nid.naver.com", "accounts.google.com", "kauth.kakao.com"}:
                return False
            return parts.hostname in hosts or (
                profile.origin == "https://hiphopplaya.com"
                and parts.hostname == _PLAYA_EDITOR_HOST
                and parts.path in _PLAYA_EDITOR_ASSETS
                and not parts.query
            )

        if not all(reviewed_host(u) for u in entry[1]):
            return None
        if owner_page.url != "about:blank" or any(
            p.url != "about:blank" for p in owner_page.context.pages
        ):
            return None

        def execute(second, resolve):
            runner.recovery_sessions = None
            runner.recovery_save_resolver = resolve
            try:
                return runner.execute(second, reference)
            finally:
                runner.recovery_save_resolver = None

        candidate = NativeRecoveryCandidate(
            owner_page.context,
            profile,
            command,
            reference,
            spec,
            entry[1],
            clock,
            clock() + timedelta(seconds=90),
            execute,
        )
        attempt = candidate.stage()
        if attempt is None:
            return None
        registry.stage_on_owner_thread(
            command,
            attempt,
            candidate.proof,
            owner_page,
            candidate.deadline,
            candidate.build,
            candidate.readback,
            native_execute=candidate.continue_native,
            generic_recovery_digest=candidate.generic_recovery_digest,
        )
        return attempt
    except Exception:
        return None
