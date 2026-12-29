"""DRAFT for R03 review: AttemptEvidence.failure, and R05's read-only builder for it.

Scope agreed with R03 (2026-12-21): only AttemptEvidence.failure. R03 decides whether and how these types go
into app/ports; until then they live here and nothing in app/ports refers to them. PlanProposal is untouched.

When the executor stops on a Reference step that does not match the page before any effect-capable step was
sent (AttemptEvidence effect=NOT_REACHED, reason_code=structure_changed), it attaches an AttemptFailure:
where it failed (I2 failure JSON fields, TASK-072 R03 contract summary 2.4) plus a masked list of the
interactive elements in the same form/container, with the attributes R03's candidate narrowing uses
(TASK-072 alternative path 2.1, 4.2 screen_snapshot). This moves the element list from R03's own re-observation
(alternative path 8, P2) to R05's failure evidence, as agreed on 2026-12-21.

Limits: max_elements=30 was agreed with R03. max_text_length is NOT decided by the team: it is a setting and
defaults to None (no cutting) until it is decided.

Masking: element values are never read (only whether a field is filled); hidden inputs are skipped; approved
input values, e-mail addresses and long digit runs in any text are replaced; URLs lose user info, query and
fragment. The builder only reads the page: no click, no input, no navigation.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
from urllib.parse import unquote, urlsplit, urlunsplit

from app.adapters.codes import ExecutorAction

DEFAULT_MAX_ELEMENTS = 30  # agreed R03/R05 2026-12-21
DEFAULT_MAX_TEXT_LENGTH: int | None = None  # undecided by the team; None = no cutting

MASK = "[masked]"
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
_LONG_DIGITS = re.compile(
    r"\d[\d\s-]{7,}\d"
)  # 9+ characters of digits/spaces/dashes: phone, account no.


class StepMismatch(str, Enum):
    """How the failed Reference step did not match the page (the I2 'observed' field, as a closed code)."""

    NOT_FOUND = "not_found"
    NOT_UNIQUE = "not_unique"
    NOT_VISIBLE = "not_visible"
    NOT_ENABLED = "not_enabled"


@dataclass(frozen=True)
class FailureLimits:
    max_elements: int = DEFAULT_MAX_ELEMENTS  # 1..DEFAULT_MAX_ELEMENTS (the agreed ceiling)
    max_text_length: int | None = DEFAULT_MAX_TEXT_LENGTH

    def __post_init__(self) -> None:
        if type(self.max_elements) is not int or not 1 <= self.max_elements <= DEFAULT_MAX_ELEMENTS:
            raise ValueError(f"max_elements must be an integer from 1 to {DEFAULT_MAX_ELEMENTS}")
        if self.max_text_length is not None and (
            type(self.max_text_length) is not int or self.max_text_length < 1
        ):
            raise ValueError("max_text_length must be a positive integer or None")


@dataclass(frozen=True)
class FailureElement:
    """One interactive element in the failed step's form/container (masked)."""

    order: int  # document order inside the scope: the relative position
    locator: str  # OpenAPI 17.5 locator (css=...) unique on the page when observed
    tag: str
    role: str | None
    input_type: str | None  # input type, "select", "textarea" or "contenteditable"
    label: str | None  # accessible name
    placeholder: str | None
    hint: str | None  # aria-describedby text
    stable_attrs: Mapping[str, str]  # id, name, type, data-testid only
    visible: bool
    enabled: bool
    filled: bool  # whether the field holds a value; the value itself is never read


@dataclass(frozen=True)
class AttemptFailure:
    """Draft AttemptEvidence.failure. reference_version and send state come from WriteCommand / AttemptEvidence."""

    step_index: int
    page_url: str  # without user info, query, fragment; personal data in the path masked
    failed_locator: str
    action_type: ExecutorAction
    observed: StepMismatch
    match_count: int
    scope_locator: (
        str | None
    )  # the form/dialog/main the elements were taken from; None = unknown, no elements
    elements: Sequence[FailureElement]
    elements_total: int  # elements in scope before the max_elements cut
    observed_at: datetime
    evidence_refs: Sequence[str] = ()
    limits: FailureLimits = field(default_factory=FailureLimits)


# Which element kinds fit which failed action, listed first so the max_elements cut keeps them (R03 2.1 step 2).
_STABLE_ATTRS = ("id", "name", "type", "data-testid")
_CLICKABLE = {"button", "link", "checkbox", "radio", "tab", "menuitem", "switch"}
_FILLABLE = {"textbox", "combobox", "searchbox", "spinbutton", "listbox"}

_COLLECT_JS = r"""
(root) => {
  const scope = root;
  const SEL = 'input,select,textarea,button,a[href],[role=button],[role=link],[role=checkbox],[role=radio],' +
              '[role=combobox],[role=tab],[role=menuitem],[role=switch],[role=textbox],[contenteditable=""],' +
              '[contenteditable=true]';
  const text = (el) => (el ? (el.innerText || el.textContent || '') : '').replace(/\s+/g, ' ').trim();
  const byIds = (ids) => (ids || '').split(/\s+/).filter(Boolean)
      .map((i) => text(document.getElementById(i))).filter(Boolean).join(' ');
  const implicitRole = (el) => {
    const t = el.tagName.toLowerCase(), type = (el.getAttribute('type') || 'text').toLowerCase();
    if (t === 'button') return 'button';
    if (t === 'a') return 'link';
    if (t === 'select') return el.multiple ? 'listbox' : 'combobox';
    if (t === 'textarea') return 'textbox';
    if (t === 'input') return ({checkbox: 'checkbox', radio: 'radio', submit: 'button', button: 'button',
      reset: 'button', image: 'button', number: 'spinbutton', search: 'searchbox', range: 'slider',
      file: 'button'})[type] || 'textbox';
    if (el.isContentEditable) return 'textbox';
    return null;
  };
  const labelOf = (el) => {
    if (el.getAttribute('aria-label')) return el.getAttribute('aria-label');
    const byLabelledby = byIds(el.getAttribute('aria-labelledby'));
    if (byLabelledby) return byLabelledby;
    if (el.labels && el.labels.length) return Array.from(el.labels).map(text).join(' ');
    const t = el.tagName.toLowerCase();
    if (t === 'button' || t === 'a' || el.getAttribute('role')) return text(el);
    if (t === 'input' && ['submit', 'button', 'reset'].includes((el.type || '').toLowerCase()))
      return el.getAttribute('value') || '';   // button caption, not user data
    return el.getAttribute('title') || '';
  };
  const unique = (sel) => { try { return document.querySelectorAll(sel).length === 1; } catch (e) { return false; } };
  const cssPath = (el, used) => {                       // `used`: raw attribute values the locator reveals
    if (el.id && unique('#' + CSS.escape(el.id))) { used.push(el.id); return '#' + CSS.escape(el.id); }
    const tid = el.getAttribute('data-testid');
    if (tid && unique('[data-testid="' + CSS.escape(tid) + '"]')) { used.push(tid); return '[data-testid="' + CSS.escape(tid) + '"]'; }
    const name = el.getAttribute('name'), t = el.tagName.toLowerCase();
    if (name && unique(t + '[name="' + CSS.escape(name) + '"]')) { used.push(name); return t + '[name="' + CSS.escape(name) + '"]'; }
    return position(el, used);
  };
  const position = (el, used) => {                      // used = null: positions only, no attribute values
    const parts = [];
    for (let n = el; n && n.nodeType === 1 && n !== document.documentElement; n = n.parentElement) {
      if (used && n.id && unique('#' + CSS.escape(n.id))) { used.push(n.id); parts.unshift('#' + CSS.escape(n.id)); break; }
      let i = 1; for (let s = n.previousElementSibling; s; s = s.previousElementSibling)
        if (s.tagName === n.tagName) i++;
      parts.unshift(n.tagName.toLowerCase() + ':nth-of-type(' + i + ')');
    }
    return parts.join(' > ');
  };
  const items = [];
  for (const el of scope.querySelectorAll(SEL)) {
    const t = el.tagName.toLowerCase(), type = (el.getAttribute('type') || '').toLowerCase();
    if (t === 'input' && type === 'hidden') continue;
    const style = getComputedStyle(el), rect = el.getBoundingClientRect();
    const visible = style.visibility !== 'hidden' && style.display !== 'none' && rect.width > 0 && rect.height > 0;
    const enabled = !el.disabled && el.getAttribute('aria-disabled') !== 'true';
    let filled = false;
    if (t === 'input' && (type === 'checkbox' || type === 'radio')) filled = el.checked;
    else if (t === 'input' && type === 'file') filled = !!(el.files && el.files.length);
    else if (t === 'input' || t === 'textarea') filled = el.value !== '';
    else if (t === 'select') filled = el.selectedIndex > 0;
    else if (el.isContentEditable) filled = text(el) !== '';
    const attrs = {}, used = [], locator = cssPath(el, used);
    for (const a of ['id', 'name', 'type', 'data-testid']) if (el.getAttribute(a)) attrs[a] = el.getAttribute(a);
    items.push({
      tag: t, role: el.getAttribute('role') || implicitRole(el),
      input_type: t === 'input' ? (type || 'text') : (t === 'select' || t === 'textarea') ? t
                  : (el.isContentEditable ? 'contenteditable' : null),
      label: labelOf(el), placeholder: el.getAttribute('placeholder'),
      hint: byIds(el.getAttribute('aria-describedby')), attrs, visible, enabled, filled,
      locator: 'css=' + locator, used, position: 'css=' + position(el, null),
    });
  }
  return items;
}
"""

_SCOPE_JS = r"""
(el) => {
  const box = el ? el.closest('form,dialog,[role=dialog],main') : null;
  if (!box) return null;
  const plain = box.tagName.toLowerCase() + (box.getAttribute('role') ? '[role="' + box.getAttribute('role') + '"]' : '');
  return [box.id ? '#' + CSS.escape(box.id) : plain, box.id, plain];
}
"""


def _page_locator(page: Any, locator: str) -> Any:
    """OpenAPI 17.5 locator -> Playwright Locator (read-only lookups only)."""
    kind, _, value = locator.partition("=")
    if kind in ("css", "xpath", "text", "role"):
        return page.locator(locator)
    if kind == "label":
        return page.get_by_label(value, exact=True)
    if kind == "placeholder":
        return page.get_by_placeholder(value, exact=True)
    if kind == "dialog":
        return page.locator("dialog, [role=dialog]").locator(value)
    raise ValueError(f"unsupported locator kind: {kind}")


def _sensitive(value: str, secrets: Iterable[str]) -> bool:
    return bool(value) and mask_text(value, secrets, None) != (" ".join(value.split()) or None)


def sanitize_url(url: str, secrets: Iterable[str] = ()) -> str:
    """Origin and path only. A path segment holding personal data (also percent-encoded) becomes MASK."""
    secrets = list(secrets)
    parts = urlsplit(url)
    host = parts.hostname or ""
    netloc = host + (f":{parts.port}" if parts.port else "")
    path = "/".join(
        MASK if _sensitive(unquote(segment), secrets) else segment
        for segment in parts.path.split("/")
    )
    return urlunsplit((parts.scheme, netloc, path, "", ""))


def mask_text(value: str | None, secrets: Iterable[str], max_length: int | None) -> str | None:
    if value is None:
        return None
    out = " ".join(value.split())
    for secret in sorted({s for s in secrets if s and len(s) >= 2}, key=len, reverse=True):
        out = out.replace(secret, MASK)
    out = _LONG_DIGITS.sub(MASK, _EMAIL.sub(MASK, out))
    if max_length is not None and len(out) > max_length:
        out = out[:max_length]
    return out or None


def _fits(action: ExecutorAction, role: str | None) -> bool:
    if action is ExecutorAction.CLICK:
        return role in _CLICKABLE
    if action in (ExecutorAction.INPUT, ExecutorAction.PRESS):
        return role in _FILLABLE or role in ("checkbox", "radio")
    return True


def collect_failure(
    page: Any,
    *,
    step_index: int,
    failed_locator: str,
    action_type: ExecutorAction,
    anchor_locator: str | None,
    observed_at: datetime,
    secret_values: Iterable[str] = (),
    limits: FailureLimits = FailureLimits(),
    evidence_refs: Sequence[str] = (),
) -> AttemptFailure | None:
    """Read the page and describe why the failed step does not match it. None when the step does match.

    anchor_locator: the last Reference step that did match (usually the previous step); its form/container is the
    scope, as in R03 2.1 step 1. If that scope cannot be determined (no such step, not found, ambiguous, outside
    any container) no elements are collected: the rest of the page is not ours to report (R03 review 2026-12-22).
    """
    secrets = list(secret_values)
    target = _page_locator(page, failed_locator)
    count = target.count()
    if count == 0:
        observed = StepMismatch.NOT_FOUND
    elif count > 1:
        observed = StepMismatch.NOT_UNIQUE
    elif not target.is_visible():
        observed = StepMismatch.NOT_VISIBLE
    elif not target.is_enabled():
        observed = StepMismatch.NOT_ENABLED
    else:
        return None

    root, scope, raw = None, None, []
    if anchor_locator:
        anchor = _page_locator(page, anchor_locator)
        if anchor.count() == 1:
            handle = anchor.element_handle()
            found = handle.evaluate(_SCOPE_JS)
            if found:
                named, box_id, plain = found
                scope = plain if _sensitive(box_id, secrets) else named
                root = handle.evaluate_handle(
                    "(el) => el.closest('form,dialog,[role=dialog],main')"
                )
                raw = page.evaluate(_COLLECT_JS, root)

    ranked = sorted(
        enumerate(raw), key=lambda pair: (not _fits(action_type, pair[1]["role"]), pair[0])
    )
    kept = sorted(ranked[: limits.max_elements], key=lambda pair: pair[0])
    n = limits.max_text_length
    elements = tuple(
        FailureElement(
            order=order,
            locator=item["position"]
            if any(_sensitive(v, secrets) for v in item["used"])
            else item["locator"],
            tag=item["tag"],
            role=item["role"],
            input_type=item["input_type"],
            label=mask_text(item["label"], secrets, n),
            placeholder=mask_text(item["placeholder"], secrets, n),
            hint=mask_text(item["hint"], secrets, n),
            stable_attrs={
                k: mask_text(v, secrets, n) or ""
                for k, v in item["attrs"].items()
                if k in _STABLE_ATTRS
            },
            visible=item["visible"],
            enabled=item["enabled"],
            filled=item["filled"],
        )
        for order, item in kept
    )
    return AttemptFailure(
        step_index=step_index,
        page_url=sanitize_url(page.url, secrets),
        failed_locator=mask_text(failed_locator, secrets, None) or MASK,
        action_type=action_type,
        observed=observed,
        match_count=count,
        scope_locator=f"css={scope}" if scope else None,
        elements=elements,
        elements_total=len(raw),
        observed_at=observed_at,
        evidence_refs=tuple(evidence_refs),
        limits=limits,
    )
