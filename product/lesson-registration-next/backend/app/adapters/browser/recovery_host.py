"""Same-thread Playwright host for the bounded W03 recovery broker.

Caller supplies only Reference-pinned pages/scopes and approved semantic facts.
This adapter does not authorize external writes. An independently fenced native
executor may be supplied by the Browser Worker; absent that callback, every
effect-capable action is denied. Model-provided selectors/URLs are never used.
"""

from dataclasses import dataclass
from typing import Any, Callable

from app.ai.work_recovery import HostResult, ObservedElement, ResolvedCall
from app.services.operations.digest import canonical_digest


@dataclass(frozen=True)
class SemanticControl:
    page_ref: str
    scope_ref: str
    role: str
    label: str
    control_type: str
    pinned_selector: str | None = None  # trusted Reference only, never model text


# Fixed host-owned code reads labels/control types only. No current value, raw HTML, or credentials.
_FACTS = """element => {
 const tag=element.tagName.toLowerCase();
 const type=(element.getAttribute('type')||'').toLowerCase();
 if(tag==='input' && ['password','hidden','file'].includes(type)) return null;
 const explicit=(element.getAttribute('aria-label')||'').trim();
 const label=Array.from(element.labels||[]).map(n=>{const c=n.cloneNode(true);c.querySelectorAll('input,textarea,select,button').forEach(v=>v.remove());return (c.textContent||'').trim()}).join(' ').trim();
 const role=(element.getAttribute('role')||(tag==='button'?'button':tag==='select'?'combobox':tag==='textarea'||tag==='input'?'textbox':''));
 const text=tag==='button'?(element.textContent||'').trim():'';
 const name=(explicit||label||element.getAttribute('placeholder')||text||'').trim();
 return {role, label:name, control_type:tag};
}"""
_CONTROLS = "input,textarea,select,button,[role=button],[role=combobox],[role=textbox]"


class PlaywrightRecoveryHost:
    def __init__(
        self,
        page,
        *,
        pages: dict[str, str],
        scopes: dict[tuple[str, str], str],
        semantics: dict[str, SemanticControl],
        values: dict[str, Any],
        active: Callable[[], bool],
        read_guard_active: Callable[[], bool],
        effect_executor: Callable[[ResolvedCall, Any, Any], HostResult] | None = None,
    ):
        self.page = page
        self.pages = pages
        self.scopes = scopes
        self.semantics = semantics
        self.values = values
        self.active = active
        self.read_guard_active = read_guard_active
        self.effect_executor = effect_executor
        self._observed = {}
        self._validated = None

    def _exact_page(self, page_ref):
        return page_ref in self.pages and self.page.url == self.pages[page_ref]

    def _facts(self, locator):
        fact = locator.evaluate(_FACTS)
        if not fact or not fact["label"] or len(fact["label"]) > 160:
            return None
        return fact

    @staticmethod
    def _matches(spec, fact):
        return bool(
            fact
            and (spec.role, spec.label, spec.control_type)
            == (fact["role"], fact["label"], fact["control_type"])
        )

    def _scan(self, page_ref, scope_ref):
        selector = self.scopes.get((page_ref, scope_ref))
        if not selector or not self._exact_page(page_ref):
            return []
        root = self.page.locator(selector)
        if root.count() != 1 or not root.is_visible():
            return []
        nodes = root.locator(_CONTROLS)
        if nodes.count() > 64:
            return []
        rows = []
        expected = [
            s
            for s in self.semantics.values()
            if s.page_ref == page_ref and s.scope_ref == scope_ref
        ]
        for i in range(nodes.count()):
            node = nodes.nth(i)
            fact = self._facts(node)
            # Only labels already present in the Reference semantic scope can leave the browser.
            if not fact or not any(self._matches(spec, fact) for spec in expected):
                continue
            rows.append((node, fact, node.is_visible(), node.is_enabled()))
        return rows

    def _unique(self, spec):
        return [
            (node, fact)
            for node, fact, visible, enabled in self._scan(spec.page_ref, spec.scope_ref)
            if visible and enabled and self._matches(spec, fact)
        ]

    def _resolve_locator(self, call):
        spec = self.semantics.get(call.semantic_ref)
        if not spec or spec.page_ref != call.page_ref:
            return None
        candidates = self._unique(spec)
        if len(candidates) != 1:
            return None
        if call.element_ref is not None:
            old = self._observed.get(call.element_ref)
            if old is None or not self.validate_binding(call.semantic_ref, old):
                return None
            # Pin by verified semantic identity; do not replay unstable nth selectors.
            return candidates[0][0]
        if not spec.pinned_selector:
            return None
        location = self.page.locator(spec.pinned_selector)
        if location.count() != 1 or not location.is_visible() or not location.is_enabled():
            return None
        if not self._matches(spec, self._facts(location)):
            return None
        candidate_handle = candidates[0][0].element_handle()
        if candidate_handle is None:
            return None
        try:
            return (
                location
                if location.evaluate("(node, approved) => node === approved", candidate_handle)
                else None
            )
        finally:
            candidate_handle.dispose()

    def preflight(self, call):
        self._validated = None
        if not self.active() or not self.read_guard_active() or call.page_ref not in self.pages:
            return False
        if call.tool_name == "navigate":
            return True
        if not self._exact_page(call.page_ref):
            return False
        if call.tool_name == "observe":
            return (call.page_ref, call.scope_ref) in self.scopes
        if self.effect_executor is None or call.tool_name not in {"click", "fill", "select_option"}:
            return False
        if call.tool_name != "click" and call.approved_ref not in self.values:
            return False
        locator = self._resolve_locator(call)
        if locator is None:
            return False
        self._validated = call
        return True

    def validate_binding(self, semantic_ref, element):
        spec = self.semantics.get(semantic_ref)
        return bool(
            self.active()
            and self.read_guard_active()
            and spec
            and element.page_ref == spec.page_ref
            and self._observed.get(element.element_ref) == element
            and element.visible
            and element.enabled
            and (spec.role, spec.label, spec.control_type)
            == (element.role, element.label, element.control_type)
            and len(self._unique(spec)) == 1
        )

    def execute(self, call):
        if not self.active() or not self.read_guard_active():
            return HostResult("not_reached", "not_reached")
        if call.tool_name == "navigate":
            self._observed.clear()
            response = self.page.goto(self.pages[call.page_ref], wait_until="domcontentloaded")
            return (
                HostResult("completed", "not_reached")
                if response and response.status == 200 and self._exact_page(call.page_ref)
                else HostResult("not_reached", "not_reached")
            )
        if not self._exact_page(call.page_ref):
            return HostResult("not_reached", "not_reached")
        if call.tool_name == "observe":
            self._observed.clear()
            elements = []
            for i, (_node, fact, visible, enabled) in enumerate(
                self._scan(call.page_ref, call.scope_ref)
            ):
                identity = canonical_digest(
                    [call.page_ref, call.scope_ref, i, fact, visible, enabled]
                )[:24]
                e = ObservedElement(
                    "el:" + identity,
                    "ev:" + identity,
                    call.page_ref,
                    **fact,
                    visible=visible,
                    enabled=enabled,
                )
                self._observed[e.element_ref] = e
                elements.append(e)
            return HostResult(
                "completed", "not_reached", tuple(e.evidence_ref for e in elements), tuple(elements)
            )
        if self.effect_executor is None or self._validated != call:
            return HostResult("not_reached", "not_reached")
        # Check again immediately before the native code-owned effect gate.
        self._validated = None
        locator = self._resolve_locator(call)
        if locator is None:
            return HostResult("not_reached", "not_reached")
        return self.effect_executor(call, locator, self.values.get(call.approved_ref))
