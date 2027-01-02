"""Reference-driven browser write path. It runs only when explicitly enabled by deployment policy."""

from __future__ import annotations

import base64
import hashlib
import logging
import re
import time
from collections.abc import Callable
from contextlib import contextmanager
from copy import copy
from dataclasses import replace
from urllib.parse import unquote, urlsplit
from uuid import UUID

from playwright.sync_api import BrowserContext, Route
from playwright.sync_api import Error as PlaywrightError

from app.adapters.browser.navigation import page_access_failure
from app.observability.external_http import context_metrics
from app.adapters.browser.profile import ReadProfile
from app.adapters.browser.reader import GuardLog, install_read_only_guard
from app.adapters.browser.session import browser_context
from app.adapters.browser.write_plan import (
    PlannedInput,
    _KMONG_TIMETABLE_FIELDS,
    KMONG_VIDEO_FIELD,
    kmong_file_readback,
    WritePlanRejected,
    compile_write_plan,
    execution_selector,
    resolve_kmong_edit_url,
)
from app.adapters.profile_store import ProfileStoreError
from app.ports.external import (
    AttemptEvidence,
    EffectState,
    FieldState,
    ObservedField,
    WriteFailureStage,
    WriteCommand,
)
from app.ports.types import CreateTarget, JsonObject, LinkedDetail, Purpose


_PLAYA_EDITOR_HOST = "dev.mania.kr"
_PLAYA_EDITOR_ASSETS = {
    "/common/module/tinymce/css/editor_appearance.min.css": "stylesheet",
    "/common/module/tinymce/css/editor_content.min.css": "stylesheet",
    "/common/module/tinymce/js/tinymce/tinymce.min.js": "script",
    "/common/module/tinymce/js/functions.min.js": "script",
    "/common/module/tinymce/js/tinymce/icons/default/icons.min.js": "script",
    "/common/module/tinymce/js/tinymce/langs/ko_KR.js": "script",
    "/common/module/tinymce/js/tinymce/models/dom/model.min.js": "script",
    "/common/module/tinymce/js/tinymce/plugins/autoresize/plugin.min.js": "script",
    "/common/module/tinymce/js/tinymce/plugins/code/plugin.min.js": "script",
    "/common/module/tinymce/js/tinymce/plugins/emoticons/plugin.min.js": "script",
    "/common/module/tinymce/js/tinymce/plugins/lists/plugin.min.js": "script",
    "/common/module/tinymce/js/tinymce/plugins/table/plugin.min.js": "script",
    "/common/module/tinymce/js/tinymce/themes/silver/theme.min.js": "script",
    "/common/module/tinymce/js/tinymce/plugins/emoticons/js/emojis.min.js": "script",
    "/common/module/tinymce/js/tinymce/skins/ui/mania-light/content.min.css": "stylesheet",
    "/common/module/tinymce/js/tinymce/skins/ui/mania-light/skin.min.css": "stylesheet",
}


def _playa_editor_asset(request) -> bool:
    """Only observed, read-only editor resources; never a document or API."""
    parts = urlsplit(request.url)
    return (
        parts.scheme == "https" and parts.netloc == _PLAYA_EDITOR_HOST
        and request.method in {"GET", "HEAD"}
        and _PLAYA_EDITOR_ASSETS.get(parts.path) == request.resource_type
    )


def install_write_host_guard(
    context: BrowserContext, allowed_hosts: frozenset[str], *, playa_editor: bool = False
):
    """Permit platform requests needed by an approved write; reject every other host."""
    metrics = context_metrics(context)
    def note(request, reason):
        if metrics is not None:
            metrics.guard(request, "write", reason)

    def guard(route: Route) -> None:
        url = route.request.url
        if urlsplit(url).hostname == _PLAYA_EDITOR_HOST:
            if playa_editor and _playa_editor_asset(route.request):
                note(route.request, "allowed")
                route.continue_()
            else:
                note(route.request, "editor_scope_denied")
                route.abort("blockedbyclient")
            return
        if (
            url.startswith(("data:", "blob:"))
            or urlsplit(url).hostname in allowed_hosts
        ):
            note(route.request, "allowed")
            route.continue_()
        else:
            note(route.request, "host_outside_scope")
            route.abort("blockedbyclient")

    context.route("**/*", guard)
    return guard


def _template_matches(template: str, actual: str) -> bool:
    escaped = re.escape(template)
    pattern = re.sub(r"\\\{[^{}]+\\\}", r"[^/?&#]+", escaped)
    return re.fullmatch(pattern, actual) is not None


def _value(locator) -> str | None:
    try:
        if locator.count() != 1 or not locator.is_visible():
            return None
        tag = locator.evaluate("node => node.tagName.toLowerCase()")
        if tag in {"input", "textarea", "select"}:
            return locator.input_value()
        if locator.evaluate("node => node.matches('.tiptap.ProseMirror[contenteditable=true]')"):
            # Kmong stores plain-text lines as ProseMirror paragraphs. Browser
            # innerText adds layout-dependent blank lines between paragraphs.
            # Reconstruct logical line breaks without collapsing actual blanks.
            return locator.evaluate(r"""node => {
                const paragraphs = [...node.children];
                if (!paragraphs.length || paragraphs.some(p => p.tagName !== 'P')) return null;
                const read = n => {
                    if (n.nodeType === Node.TEXT_NODE) return n.nodeValue;
                    if (n.nodeType !== Node.ELEMENT_NODE) return '';
                    if (n.tagName === 'BR')
                        return n.classList.contains('ProseMirror-trailingBreak') ? '' : '\n';
                    return [...n.childNodes].map(read).join('');
                };
                return paragraphs.map(p => [...p.childNodes].map(read).join('')).join('\n');
            }""")
        return locator.inner_text().strip()
    except PlaywrightError:
        return None


_KMONG_NUMERIC_OPTION_UNITS = {
    "KMONG-P08.3.1-F05": "일",
    "KMONG-P08.3.1-F06": "회",
    "KMONG-P08.3.1-F07": "분",
    "KMONG-P08.3.1-F08": "회",
}


def _selected_combobox(locator):
    """Read the visible selected label from the approved control, not its dummy input."""
    try:
        value = locator.evaluate("""node => {
          if (node.tagName === 'SELECT') return node.selectedOptions[0]?.textContent?.trim() || null;
          const parent = node.parentElement;
          if (!parent) return null;
          const candidates = [...parent.children].filter(e => e !== node &&
            (e.matches('p.truncate') || [...e.classList].some(x=>x.endsWith('-singleValue'))) &&
            e.getClientRects().length);
          return candidates.length === 1 ? candidates[0].innerText.trim() : null;
        }""")
        return value if value is not None else _value(locator)
    except PlaywrightError:
        return None


def _matches_numeric(observed, expected, unit=""):
    if observed is None:
        return False
    raw = observed
    if unit:
        if not raw.endswith(unit):
            return False
        raw = raw[:-len(unit)].strip()
    return bool(re.fullmatch(r"[0-9]+(?:,[0-9]{3})*", raw)) and int(raw.replace(",", "")) == int(expected)


def _wait_stable_timetable_value(page, locator, expected, *, timeout_ms=2400, stable_ms=600):
    """The dependent React select may replace/reset a value after a click."""
    deadline = time.monotonic() + timeout_ms / 1000
    stable_since = None
    while time.monotonic() < deadline:
        try:
            matches = (
                locator.count() == 1
                and locator.get_attribute("aria-expanded") == "false"
                and _selected_combobox(locator) == expected
            )
        except PlaywrightError:
            matches = False
        now = time.monotonic()
        if matches:
            stable_since = stable_since or now
            if now - stable_since >= stable_ms / 1000:
                return True
        else:
            stable_since = None
        page.wait_for_timeout(75)
    return False


def _timetable_control_matches(page, locator, planned):
    """Ensure a dependent time locator cannot silently resolve into a later row."""
    if locator.count() != 1 or locator.get_attribute("role") != "combobox":
        return False
    base = planned.selector.split("/following::", 1)[0]
    day = page.locator(base)
    if day.count() != 1:
        return False
    ids = day.evaluate("""node => {
        for (let parent=node.parentElement; parent; parent=parent.parentElement) {
            const controls=[...parent.querySelectorAll('input[role="combobox"]')];
            if (controls.length === 3 && controls[0] === node) return controls.map(x=>x.id);
            if (controls.length > 3 || parent.id === 'TIMETABLE') break;
        }
        return null;
    }""")
    pos = {"KMONG-P08.5-F05": 0, "KMONG-P08.5-F06": 1, "KMONG-P08.5-F07": 2}[planned.field_id]
    return bool(ids and all(ids) and len(set(ids)) == 3 and ids[pos] == locator.get_attribute("id"))


def _write_timetable_value(page, locator, value, planned):
    """Choose only the pinned row's option, then prove stable readback.

    One correction of a positively observed wrong UI selection is allowed before
    the final save; this is not a second CREATE, save or external work attempt.
    No correction on an unobservable selection/open menu or changed row.
    """
    for selection_attempt in range(2):
        locator.wait_for(state="attached", timeout=8000)
        if not _timetable_control_matches(page, locator, planned) or not locator.is_enabled():
            return False
        if _selected_combobox(locator) == value:
            if _wait_stable_timetable_value(page, locator, value):
                return True
        if locator.get_attribute("aria-expanded") != "false":
            return False
        parent = locator.locator("xpath=..")
        parent.wait_for(state="visible", timeout=8000)
        parent.click(timeout=8000)
        # Scope by the actual React-Select input identity, not a global match
        # in another menu on the form. Opening a dropdown is not a save.
        # Keep the dynamic DOM identity only in this browser, never persist it.
        input_id = locator.get_attribute("id")
        if not input_id or not re.fullmatch(r"react-select-[A-Za-z0-9_-]+-input", input_id):
            return False
        option_prefix = input_id[:-len("-input")] + "-option-"
        option = page.get_by_role("option", name=value, exact=True).and_(
            page.locator(f'css=[id^="{option_prefix}"]')
        )
        option.wait_for(state="visible", timeout=8000)
        if option.count() != 1 or not option.is_enabled() or locator.get_attribute("aria-expanded") != "true":
            return False
        option.click(timeout=8000)
        if _wait_stable_timetable_value(page, locator, value):
            return True
        # React can reset a dependent time to the nearest default after selecting.
        # Retry only a concretely observed nonmatching value in the same closed menu.
        if (not _timetable_control_matches(page, locator, planned)
                or locator.get_attribute("aria-expanded") != "false"
                or _selected_combobox(locator) is None):
            return False
    return False



_KMONG_RECRUITMENT_TYPES = frozenset({"개인레슨", "그룹교육", "기업강의"})


def _replace_kmong_recruitment_type(page, locator, before, desired):
    """The native observed metadata control toggles, rather than replaces, options."""
    if before not in _KMONG_RECRUITMENT_TYPES or desired not in _KMONG_RECRUITMENT_TYPES:
        return False
    if before == desired:
        return True
    input_id = locator.get_attribute("id")
    if not input_id or not re.fullmatch(r"react-select-gig-metadata-[0-9]+-input", input_id):
        return False
    prefix = input_id[:-len("-input")] + "-option-"
    options = page.locator(f'[role="option"][id^="{prefix}"]')

    def open_and_check(expected):
        if locator.count() != 1 or locator.get_attribute("id") != input_id:
            return False
        if locator.get_attribute("aria-expanded") == "false":
            locator.locator("xpath=..").click(timeout=8000)
        options.first.wait_for(state="visible", timeout=8000)
        if locator.get_attribute("aria-expanded") != "true" or options.count() != 3:
            return False
        selected = {}
        for option in options.all():
            label = option.inner_text().strip()
            checked = option.get_attribute("aria-selected")
            if label in selected or checked not in {"true", "false"} or not option.is_enabled():
                return False
            selected[label] = checked == "true"
        return set(selected) == _KMONG_RECRUITMENT_TYPES and {
            label for label, checked in selected.items() if checked
        } == expected

    def toggle(name):
        option = options.and_(page.get_by_role("option", name=name, exact=True))
        if option.count() != 1:
            return False
        option.click(timeout=8000)
        return True

    if not open_and_check({before}) or not toggle(desired):
        return False
    if not open_and_check({before, desired}) or not toggle(before):
        return False
    if locator.get_attribute("aria-expanded") == "true":
        locator.press("Escape")
    return _wait_stable_timetable_value(page, locator, desired)


def _write_value(page, locator, value: str, *, numeric=False, unit="") -> bool:
    """Fill a native control or choose one exact option from a button-backed field."""
    try:
        if not locator.is_enabled():
            return False
        tag = locator.evaluate(
            "node => node.tagName.toLowerCase() === 'button' || node.getAttribute('role') === 'button' "
            "|| Boolean(node.closest('button,[role=button]'))"
        )
        if tag:
            # Text bindings in the Kmong Reference identify the floating LABEL
            # inside its button, not the selected value itself. Keep the exact
            # binding, resolve its owning control, and verify the chosen value there.
            button = locator.locator("xpath=ancestor-or-self::*[self::button or @role='button'][1]")
            if button.count() != 1 or not button.is_enabled():
                return False
            button.click()
            choice = page.get_by_role("button", name=value, exact=True)
            choice.wait_for(state="visible", timeout=8000)
            if (
                choice.count() != 1
                or not choice.is_visible()
                or not choice.is_enabled()
            ):
                return False
            choice.click()
            selected = button.get_by_text(value, exact=True)
            selected.wait_for(state="visible", timeout=8000)
            return selected.count() == 1 and selected.is_visible()

        control = locator.evaluate("node => node.tagName.toLowerCase()")
        if locator.get_attribute("role") == "combobox":
            label = value + unit if numeric and unit else value
            if _selected_combobox(locator) == label:
                return True
            # React Select uses a visually off-screen, readonly input for its
            # option state. The visible value-container is the actual control.
            parent = locator.locator("xpath=..")
            if parent.count() != 1 or not parent.is_visible():
                return False
            parent.click()
            if control == "input" and locator.get_attribute("aria-readonly") != "true":
                if locator.is_editable():
                    locator.fill(value)
            option = page.get_by_role("option", name=label, exact=True)
            option.wait_for(state="visible", timeout=8000)
            if option.count() != 1 or not option.is_enabled():
                return False
            option.click()
            try:
                locator.press("Escape")
            except PlaywrightError:
                pass
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                if _selected_combobox(locator) == label:
                    return True
                page.wait_for_timeout(100)
            return False
        if control == "select":
            locator.select_option(label=value)
        else:
            locator.fill(value)
        return _matches_numeric(_value(locator), value) if numeric else _value(locator) == value
    except (PlaywrightError, AttributeError, TypeError, ValueError):
        return False


def _kmong_create_ready(page, inputs):
    """Confirm the app's controlled title counter and every selected category before Next."""
    by_id = {item.field_id: item for item in inputs}
    if set(by_id) != set(_KMONG_CREATE_FIELDS):
        return False
    title = by_id["KMONG-P07-F01"]
    locator = page.locator(title.selector)
    try:
        if locator.count() != 1 or not locator.is_visible():
            return False
        if title.max_length is None or not locator.evaluate("""(node, payload) => {
            const counter = node.parentElement?.innerText?.trim() || "";
            return node.value === payload.value && counter === String(payload.value.length) + "/" + String(payload.maximum)
                && node.getAttribute("aria-invalid") !== "true";
        }""", {"value": title.value, "maximum": title.max_length}):
            return False
        for field_id in _KMONG_CREATE_FIELDS:
            if field_id == title.field_id:
                continue
            field = by_id[field_id]
            button = page.locator(field.selector).locator("xpath=ancestor-or-self::*[self::button or @role='button'][1]")
            selected = button.get_by_text(field.value, exact=True)
            if button.count() != 1 or selected.count() != 1 or not selected.is_visible():
                return False
        return True
    except (PlaywrightError, ValueError, TypeError):
        return False


def _settle_kmong_create(page, inputs, timeout_ms):
    """No external write: allow one retry of the same title if hydration lost it."""
    title = next(item for item in inputs if item.field_id == "KMONG-P07-F01")
    locator = page.locator(title.selector)
    try:
        locator.press("Tab")
    except PlaywrightError:
        return False
    for attempt in range(2):
        deadline = time.monotonic() + min(timeout_ms, 2000) / 1000
        while time.monotonic() < deadline:
            if _kmong_create_ready(page, inputs):
                page.wait_for_timeout(100)
                if _kmong_create_ready(page, inputs):
                    return True
            page.wait_for_timeout(100)
        if attempt == 0:
            # Clear and restore only the approved title. Never click Next or
            # repeat a possible external effect during this recovery.
            try:
                locator.fill("")
                locator.fill(title.value)
                locator.press("Tab")
            except PlaywrightError:
                return False
    return False


def _pinned_file_payload(command: WriteCommand, url: str, loader: Callable) -> dict:
    """The trusted loader receives only an owner ID and an approved file UUID."""
    parts = urlsplit(url)
    match = re.search(r"/materials/([0-9a-f-]{36})$", parts.path)
    if parts.scheme not in {"http", "https"} or not parts.netloc or parts.query or parts.fragment or match is None:
        raise ValueError("invalid material reference")
    file_id = UUID(match[1])
    if str(file_id) != match[1]:
        raise ValueError("noncanonical material reference")
    matches = [pin for pin in command.materials if pin.get("file_id") == str(file_id)]
    if len(matches) != 1:
        raise ValueError("file is not uniquely pinned to the approved work")
    payload = loader(command.account_id, file_id)
    data = payload.get("buffer")
    if not isinstance(data, bytes) or not data:
        raise ValueError("missing upload bytes")
    actual = base64.b64encode(hashlib.sha256(data).digest()).decode("ascii")
    if actual != matches[0].get("sha256"):
        raise ValueError("upload bytes differ from the approved file")
    return payload



def _add_input_row(page, selector: str | None) -> bool:
    if selector is None:
        return False
    button = page.locator(selector)
    if button.count() > 1 or selector == 'css=#GIG_PLACE button:has-text("추가")':
        # A section can gain an image-add button after the first row; the
        # exact '추가' row action remains unique.
        button = button.filter(has_text=re.compile(r"^\s*추가\s*$"))
    if button.count() != 1 or not button.is_visible() or not button.is_enabled():
        return False
    button.click()
    return True


def _tag_values(locator):
    """Find an unambiguous chip collection next to the pinned keyword entry.
    Never search unrelated parts of the page or mutate an unrecognized chip.
    """
    try:
        return locator.evaluate("""input => {
          const visible = e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length);
          for(let scope=input.parentElement, level=0; scope && level<4; scope=scope.parentElement,level++) {
            const values=[];
            for(const button of scope.querySelectorAll('button,[role=button]')) {
              if(!visible(button) || button.contains(input)) continue;
              const own=button.textContent.trim();
              const parent=button.parentElement;
              if(!parent || parent.contains(input)) continue;
              const texts=[...parent.children].filter(x=>x!==button && !x.contains(button) && visible(x))
                  .map(x=>x.textContent.trim()).filter(Boolean);
              if(texts.length===1 && (!own || own==='×' || own==='x' || own==='삭제')) values.push(texts[0]);
            }
            if(values.length) return values;
          }
          return [];
        }""")
    except PlaywrightError:
        return None


def _apply_input(page, field: PlannedInput, load_file: Callable | None) -> bool:
    """Apply one compiled control or one ordered collection of existing controls."""
    locator = page.locator(field.selector)
    try:
        # An UPDATE need not type into a control already matching the approved value.
        # This also handles controls disabled after reaching their maximum (e.g. five tags).
        if field.kind == "tags" and isinstance(field.value, tuple) and _tag_values(locator) == list(field.value):
            return True
        if field.field_id in _KMONG_TIMETABLE_FIELDS:
            # Only a day field may add a previously approved row. Wait on
            # attached DOM controls: React Select's actual input is visually hidden.
            if field.field_id == "KMONG-P08.5-F05" and locator.count() == 0:
                if not _add_input_row(page, field.add_selector):
                    return False
            return isinstance(field.value, str) and _write_timetable_value(page, locator, field.value, field)
        if field.field_id == "KMONG-P08.2-F02" and locator.count() == 1:
            before = _selected_combobox(locator)
            if before in _KMONG_RECRUITMENT_TYPES:
                return isinstance(field.value, str) and _replace_kmong_recruitment_type(
                    page, locator, before, field.value
                )
            # An ambiguous combination cannot be treated as a blank CREATE control.
            if before and any(label in before for label in _KMONG_RECRUITMENT_TYPES):
                return False
        if field.kind not in {"file[]", "tags"}:
            expected = list(field.value) if isinstance(field.value, tuple) else field.value
            if _verify_saved_input(page, field.selector, expected, {}, field_id=field.field_id):
                return True
        if field.kind == "string[]":
            values = field.value
            if not isinstance(values, tuple):
                return False
            count = locator.count()
            while count < len(values):
                if not _add_input_row(page, field.add_selector):
                    return False
                locator.nth(count).wait_for(state="visible")
                if locator.count() != count + 1:
                    return False
                count += 1
            return count == len(values) and all(
                _write_value(page, locator.nth(index), value)
                for index, value in enumerate(values)
            )
        if field.field_id == "KMONG-P08.2.1-F05":
            locator.wait_for(state="visible", timeout=8000)
        if locator.count() == 0 and _add_input_row(page, field.add_selector):
            locator.wait_for(state="attached" if field.field_id in {"KMONG-P08.2.1-F01", "KMONG-P08.2.1-F01-ONLINE"} else "visible")
        if locator.count() != 1 or not locator.is_enabled():
            return False
        if field.kind == "tags":
            if not isinstance(field.value, tuple):
                return False
            current = _tag_values(locator)
            if current is None or len(set(current)) != len(current):
                return False
            # No unpinned chip deletion; only append a suffix to the existing ordered set.
            if list(field.value[:len(current)]) != current:
                return False
            for value in field.value[len(current):]:
                if not _write_value(page, locator, value):
                    return False
                locator.press("Enter")
                if _value(locator) != "":
                    return False
            return _tag_values(locator) == list(field.value)
        if field.kind == "file[]":
            if load_file is None or not isinstance(field.value, tuple):
                return False
            if locator.evaluate("node => node.tagName === 'INPUT' && node.type === 'file'") is not True:
                return False
            payloads = [load_file(url) for url in field.value]
            locator.set_input_files(payloads)
            return locator.evaluate("node => node.files.length") == len(payloads)
        if field.kind == "bool":
            desired = field.value
            if type(desired) is not bool:
                return False
            current = locator.evaluate("""node => {
                if (node instanceof HTMLInputElement &&
                    (node.type === 'checkbox' || node.type === 'radio')) return node.checked;
                if (!['checkbox','radio','switch'].includes(node.getAttribute('role'))) return null;
                const checked = node.getAttribute('aria-checked');
                return checked === 'true' ? true : checked === 'false' ? false : null;
            }""")
            if type(current) is not bool:
                return False
            if current != desired:
                is_native = locator.evaluate("node => node.matches('input[type=checkbox], input[type=radio]')")
                if is_native:
                    # Kmong uses visually hidden native controls and associated labels.
                    owner = locator.locator("xpath=ancestor::label[1]")
                    radio = locator.locator("xpath=ancestor::button[@role='radio'][1]")
                    if field.field_id in {"KMONG-P08.2.1-F01", "KMONG-P08.2.1-F01-ONLINE"} and radio.count() == 1 and radio.is_visible():
                        if desired is not True:
                            return False
                        radio.click()
                    elif owner.count() == 1 and owner.is_visible():
                        owner.click()
                    else:
                        locator.set_checked(desired)
                    deadline = time.monotonic() + 2
                    while time.monotonic() < deadline:
                        if locator.is_checked() == desired:
                            return True
                        page.wait_for_timeout(100)
                    return False
                locator.click()
                return locator.get_attribute("aria-checked") == ("true" if desired else "false")
            return True
        return _write_value(page, locator, str(field.value), numeric=field.kind == "int",
                            unit=_KMONG_NUMERIC_OPTION_UNITS.get(field.field_id, ""))
    except (OSError, PlaywrightError, ValueError, TypeError):
        return False


def create_readback_selectors(reference: JsonObject, field_ids: set[str]) -> dict[str, str] | None:
    """Return a complete, explicit result-page readback map or fail closed."""
    return _readback_selectors(reference, "CREATE", field_ids)


def _readback_selectors(
    reference: JsonObject, operation: str, field_ids: set[str]
) -> dict[str, str] | None:
    verification = reference.get("write_verification")
    if not isinstance(verification, dict):
        return None
    result = verification.get(operation)
    fields = result.get("fields") if isinstance(result, dict) else None
    if not isinstance(fields, dict) or set(fields) != field_ids:
        return None
    selectors: dict[str, str] = {}
    for field_id, locator in fields.items():
        if not isinstance(field_id, str) or not isinstance(locator, dict):
            return None
        selector = locator.get("fixed")
        if not isinstance(selector, str) or not selector or "=" not in selector:
            return None
        try:
            selectors[field_id] = execution_selector(selector)
        except WritePlanRejected:
            return None
    return selectors


_KMONG_CREATE_FIELDS = {
    "KMONG-P07-F01": "title",
    "KMONG-P07-F02": "category_1",
    "KMONG-P07-F03": "category_2",
    "KMONG-P07-F04": "category_3",
}
_KMONG_LIST_ROW = 'css=main .py-6:has(nav[aria-label="카테고리"])'
_SAFE_PLAN_REASONS = frozenset({
    "approved_effect_mismatch", "approved_file_loader_unavailable", "approved_input_binding_unresolved",
    "approved_input_invalid", "approved_input_reference_mismatch", "approved_inputs_not_on_effect_page",
    "auth_required", "purpose_not_writable", "reference_dialog_path_unresolved", "reference_locator_invalid",
    "reference_locator_unresolved", "reference_operation_ambiguous", "reference_operation_missing",
    "reference_page_url_invalid", "reference_page_url_parameter_unresolved", "reference_pages_missing",
    "reference_result_check_missing", "reference_result_readback_missing", "reference_result_url_invalid",
    "reference_url_outside_platform", "reference_version_mismatch", "required_create_input_missing",
})


def kmong_create_list_readback(reference: JsonObject, field_ids: set[str]) -> bool:
    """The pinned own-list row must expose the category nav, title, and gig ID."""
    if field_ids != _KMONG_CREATE_FIELDS.keys():
        return False
    needed = {
        _KMONG_LIST_ROW,
        _KMONG_LIST_ROW + " h3",
        _KMONG_LIST_ROW + r' span:text-matches("^#[0-9]+$")',
    }
    for page in reference.get("pages", []):
        if page.get("page_url") == "https://kmong.com/my-gigs":
            reads = {
                item.get("locator", {}).get("fixed")
                for item in page.get("items", [])
                if any(action.get("type") == "READ" for action in item.get("actions", []))
            }
            return needed <= reads
    return False


def _read_kmong_categories(row, approved: list[str]) -> list[str] | None:
    nav = row.locator('css=nav[aria-label="카테고리"]')
    if nav.count() != 1 or not nav.is_visible():
        return None
    return nav.evaluate("""(node, expected) => {
        const descendants = [...node.querySelectorAll('*')];
        const observed = [];
        let previous = -1;
        for (const value of expected) {
            const indices = descendants.flatMap((element, index) =>
                element.children.length === 0 && element.textContent.trim() === value ? [index] : []);
            if (indices.length !== 1 || indices[0] <= previous) return null;
            previous = indices[0];
            observed.push(descendants[previous].textContent.trim());
        }
        return observed;
    }""", approved)


def update_readback_selectors(
    reference: JsonObject, profile: ReadProfile, field_ids: set[str]
) -> dict[str, str] | None:
    """Read roles associate approved field IDs with pinned Reference READ actions."""
    roles = profile.update_readback
    if not field_ids or not field_ids <= roles.keys():
        return None
    selectors = {}
    for field_id in field_ids:
        target = roles[field_id]
        if not isinstance(target, list) or len(target) != 2:
            return None
        page_url, selector = target
        if (
            not isinstance(page_url, str)
            or not page_url.startswith("https://kmong.com/my-gigs/edit/")
            or not isinstance(selector, str)
            or not selector.startswith(("css=", "xpath=", "text=", "role=", "placeholder=", "label="))
        ):
            return None
        matches = [
            action
            for page in reference.get("pages", []) if page.get("page_url") == page_url
            for item in page.get("items", []) if item.get("locator", {}).get("fixed") == selector
            for action in item.get("actions", [])
            if action.get("type") == "READ" and action.get("property") in {"text", "value", "checked"}
        ]
        if len(matches) != 1:
            return None
        try:
            selectors[field_id] = execution_selector(selector)
        except WritePlanRejected:
            return None
    return selectors


def _edit_readback_contract(reference, profile, plan):
    """Resolve persisted verification by field. Standard controls reuse their exact
    approved INPUT bindings after reload; uploads require separately pinned READ evidence."""
    explicit = {}
    for field in {item.field_id for item in plan.inputs}:
        role = update_readback_selectors(reference, profile, {field})
        if role is not None:
            explicit.update(role)
    file_roles = {}
    for item in plan.inputs:
        if item.kind != "file[]":
            continue
        selector = kmong_file_readback(reference, item.field_id)
        if selector is None:
            return None
        file_roles[item.field_id] = selector
    return explicit, file_roles


_KMONG_GALLERY_UPLOAD = {
    "KMONG-P08.2-F03": "MAIN_GALLERY",
    "KMONG-P08.2-F04": "IMAGE_GALLERY",
}


def _gallery_evidence(page, selector, names, *, reveal=False):
    """Report exact platform identity and image availability independently."""
    images = page.locator(selector)
    summary = {"expected_count": len(names), "observed_count": images.count(), "identity_matches": False, "loaded": False, "hosts": []}
    if summary["observed_count"] != len(names) or len(set(names)) != len(names):
        return summary
    identity_ok, loaded_ok = True, True
    for image, name in zip(images.all(), names, strict=True):
        if not isinstance(name, str) or not name:
            return summary
        info = image.evaluate("""img => ({alt:img.alt, src:img.currentSrc || img.src,
            ready:img.complete && img.naturalWidth > 0})""")
        parts = urlsplit(info["src"])
        path = unquote(parts.path).lstrip("/")
        # The live Kmong UI renders response.fileName as both alt and the CDN path suffix.
        matched = parts.scheme == "https" and bool(parts.hostname) and (info["alt"] == name or path == name or path.endswith("/" + name))
        identity_ok = identity_ok and matched
        loaded_ok = loaded_ok and info["ready"]
        summary["hosts"].append(parts.hostname)
        if reveal and matched and not info["ready"]:
            # The real gallery uses loading=lazy; set_input_files does not scroll it into view.
            try:
                image.scroll_into_view_if_needed(timeout=500)
            except PlaywrightError:
                pass
    summary["identity_matches"] = identity_ok
    summary["loaded"] = loaded_ok
    return summary


def _gallery_matches(page, selector, names):
    evidence = _gallery_evidence(page, selector, names, reveal=True)
    return evidence["identity_matches"] and evidence["loaded"]


def _gallery_asset_digest(page, image, timeout_ms):
    """Read the exact rendered CDN image, never a URL derived from user input."""
    source=image.get_attribute("src")
    parts=urlsplit(source or "")
    if parts.scheme!="https" or parts.hostname!="static.cdn.kmong.com" or parts.username or parts.password or parts.fragment:
        return None
    metrics = context_metrics(page.context)
    if metrics is not None:
        metrics.direct_request(source, "image")
    try:
        response=page.context.request.get(source,timeout=timeout_ms,max_redirects=0)
    except PlaywrightError:
        if metrics is not None:
            metrics.direct_failure(source, "image")
        return None
    if metrics is not None:
        metrics.direct_response(source, "image", response.status)
    try:
        if not response.ok or not response.headers.get("content-type","").startswith("image/"):return None
        data=response.body()
        return hashlib.sha256(data).digest() if 0<len(data)<=20*1024**2 else None
    except PlaywrightError:return None


def _video_response_names(body):
    """Candidate platform identifiers only; never fetch the returned path."""
    if not isinstance(body, dict):
        return set()
    path = body.get("path")
    original = body.get("originalName")
    candidates = []
    if isinstance(path, str):
        candidates.append(unquote(urlsplit(path).path).rsplit("/", 1)[-1])
    if isinstance(original, str):
        candidates.append(original)
    return {name for name in candidates
            if re.fullmatch(r"[A-Za-z0-9_-]+[.]mp4", name, re.IGNORECASE)}


def _video_filename(body, observed, previous):
    """Bind the exact one new visible item to a native response identity."""
    if len(observed) != len(previous) + 1 or observed[:-1] != list(previous):
        return None
    name = observed[-1]
    if name in previous or name not in _video_response_names(body):
        return None
    return name


def _video_gallery_names(page, selector):
    """Read the stable gallery, not drag-and-drop classes that vary with item count."""
    gallery = page.locator(selector)
    if gallery.count() != 1:
        return None
    text = gallery.inner_text()
    counters = re.findall(r"\(\s*([0-6])\s*/\s*6\s*\)", text)
    names = [line.strip() for line in text.splitlines()
             if re.fullmatch(r"[A-Za-z0-9_-]+[.]mp4", line.strip(), re.IGNORECASE)]
    if len(counters) != 1 or int(counters[0]) != len(names) or len(set(names)) != len(names):
        return None
    return names


def _video_names_match(page, selector, names):
    observed = _video_gallery_names(page, selector)
    return observed == list(names)


def _upload_kmong_video(page, item, selector, load_file, uploaded_names, timeout_ms, reference=None):
    # A pinned delete control and exact observed native filename permit a bounded replacement. No original-byte claim.
    if load_file is None or not isinstance(item.value, tuple) or not (1 <= len(item.value) <= 6):
        return False
    section = page.locator("css=#VIDEO_GALLERY")
    section.scroll_into_view_if_needed(timeout=timeout_ms)
    existing=_video_gallery_names(page, selector)
    from app.services.kmong_media_delta import supports_gallery_replacement
    replace_one=(existing is not None and len(existing)==1 and len(item.value)==1
                 and supports_gallery_replacement(reference,getattr(item,"field_id",None)))
    if existing!=[] and not replace_one:
        return False
    payloads = [load_file(url) for url in item.value]
    if any(p.get("mimeType") != "video/mp4" or not p.get("buffer") for p in payloads):
        return False
    confirmed = list(existing)
    for url, payload in zip(item.value, payloads, strict=True):
        try:
            with page.expect_response(lambda response: (
                response.request.method == "POST"
                and response.url == "https://kmong.com/api/gig-module/v1/gig-modules/forms/VIDEO_GALLERY/files"
            ), timeout=timeout_ms) as event:
                page.locator(item.selector).set_input_files(payload, timeout=timeout_ms)
            response = event.value
            if not response.ok:
                return False
            body = response.json()
            log = logging.getLogger(__name__)
            candidates = _video_response_names(body)
            log.info("Kmong video response status=%s identity_candidates=%s", response.status, len(candidates))
            if not candidates:
                return False
            deadline = time.monotonic() + timeout_ms / 1000
            name = None
            while time.monotonic() < deadline:
                observed = _video_gallery_names(page, selector)
                name = _video_filename(body, observed, confirmed) if observed is not None else None
                if name is not None:
                    break
                page.wait_for_timeout(100)
            if name is None:
                log.warning("Kmong video identity not confirmed; expected_count=%s observed_count=%s candidate_count=%s",
                            len(confirmed)+1, len(observed) if observed is not None else None, len(candidates))
                return False
            confirmed.append(name)
            uploaded_names[url] = name
        except (PlaywrightError, ValueError, TypeError):
            return False
    if replace_one:
        gallery=page.locator(selector)
        rows=gallery.locator("li").filter(has_text=existing[0])
        if rows.count()!=1 or not _video_names_match(page,selector,confirmed):
            return False
        row=rows.first
        if [line.strip() for line in row.inner_text().splitlines() if re.fullmatch(r"[A-Za-z0-9_-]+[.]mp4",line.strip(),re.I)]!=existing:
            return False
        delete=row.get_by_role("button",name="삭제",exact=True)
        if delete.count()!=1 or not delete.is_visible() or not delete.is_enabled():
            return False
        delete.click(timeout=timeout_ms)
        deadline=time.monotonic()+timeout_ms/1000
        while time.monotonic()<deadline:
            if _video_names_match(page,selector,confirmed[1:]):
                return True
            page.wait_for_timeout(100)
        return False
    return True


def _curriculum_row(page, item):
    from app.adapters.browser.kmong_curriculum_image import ROW
    if item.row_index is None or item.row_description is None:
        return None
    row = page.locator(ROW.replace("{index}", str(item.row_index)))
    if row.count() != 1:
        return None
    description = row.locator('textarea[name="CURRICULUM.valueData.curriculums.%d.description"]' % item.row_index)
    if description.count()!=1 or description.input_value() != item.row_description:
        return None
    return row


def _curriculum_image_matches(page, item, identity, *, pre_save):
    row = _curriculum_row(page, item)
    if row is None or not isinstance(identity, tuple) or len(identity)!=2:
        return False
    original, persisted = identity
    img = row.locator('img[data-testid="thumbnail-img"]')
    if img.count()!=1:
        return False
    evidence = img.evaluate("img => ({title:img.title,src:img.getAttribute('src'),loaded:img.complete && img.naturalWidth>0})")
    # Native pre-save preview is a local blob; persisted editor renders a generic icon.
    # Filename is the independently observed attachment identity, not proof of image bytes.
    if pre_save and evidence["title"]==original and str(evidence["src"]).startswith("blob:"):
        return evidence["loaded"] is True
    return (evidence["title"]==persisted
            and evidence["src"]=="https://static.cdn.kmong.com/assets/icon/file/etc@2x.png")


def _upload_kmong_curriculum_image(page, item, load_file, uploaded_names, timeout_ms, reference=None):
    from app.adapters.browser.kmong_curriculum_image import UPLOAD, DELETE
    row = _curriculum_row(page, item)
    if row is None or load_file is None or not isinstance(item.value,tuple) or len(item.value)!=1:
        return False
    img=row.locator('img[data-testid="thumbnail-img"]')
    existing=img.count()
    if existing:
        from app.services.kmong_media_delta import supports_gallery_replacement
        if (existing!=1 or not supports_gallery_replacement(reference,item.field_id)
                or not re.fullmatch(r"[A-Za-z0-9_-]+[.](?:png|jpe?g)",img.get_attribute("title") or "",re.I)
                or img.get_attribute("src")!="https://static.cdn.kmong.com/assets/icon/file/etc@2x.png"):
            return False
        delete=page.locator(DELETE.replace("{index}",str(item.row_index)))
        if delete.count()!=1 or not delete.is_visible() or not delete.is_enabled():
            return False
    control = page.locator(item.selector)
    # Existing attachments natively disable the sole file input. It is expected
    # to become enabled only on removing that exact row's attachment.
    if control.count()!=1 or (not existing and not control.is_enabled()):
        return False
    if not control.evaluate("n => n.matches('input[type=file]') && !n.multiple && n.accept.split(',').map(x=>x.trim()).sort().join(',')==='image/jpeg,image/png'"):
        return False
    url=item.value[0]
    try:
        payload=load_file(url)
        if payload.get("mimeType") not in ("image/png","image/jpeg"):
            return False
        if existing:
            delete.click(timeout=timeout_ms)
            img.wait_for(state="detached",timeout=timeout_ms)
            deadline=time.monotonic()+timeout_ms/1000
            while time.monotonic()<deadline:
                if (_curriculum_row(page,item) is not None and control.count()==1 and control.is_enabled()
                        and control.evaluate("n => n.matches('input[type=file]') && !n.multiple && n.accept.split(',').map(x=>x.trim()).sort().join(',')==='image/jpeg,image/png'")):
                    break
                page.wait_for_timeout(100)
            else:
                return False
        with page.expect_response(lambda response: response.request.method=="POST" and response.url==UPLOAD, timeout=timeout_ms) as event:
            control.set_input_files(payload,timeout=timeout_ms)
        response=event.value
        if response.status!=200:
            return False
        body=response.json()
        if not isinstance(body,dict) or body.get("originalName")!=payload.get("name"):
            return False
        name=body.get("fileName")
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_-]+\.(?:png|jpe?g)",name,re.I) or len(name)>255:
            return False
        identity=(payload["name"],name)
        end=time.monotonic()+timeout_ms/1000
        while time.monotonic()<end:
            if _curriculum_image_matches(page,item,identity,pre_save=True):
                uploaded_names[url]=identity
                return True
            page.wait_for_timeout(100)
    except (PlaywrightError,ValueError,TypeError,KeyError):
        return False
    return False


def _upload_kmong_gallery(page, item, selector, load_file, uploaded_names, timeout_ms, reference=None):
    """Associate each approved upload with its own successful platform response.

    The live form posts one multipart file to this endpoint and stores
    response.fileName in its gallery items. A native file input is not proof
    of upload, and the server is free to rename the file.
    """
    from app.adapters.browser.kmong_curriculum_image import FIELD, curriculum_reference
    if item.field_id == FIELD:
        return bool(reference and curriculum_reference(reference) and _upload_kmong_curriculum_image(page,item,load_file,uploaded_names,timeout_ms,reference))
    if item.field_id == KMONG_VIDEO_FIELD:
        return _upload_kmong_video(page, item, selector, load_file, uploaded_names, timeout_ms, reference)
    module = _KMONG_GALLERY_UPLOAD.get(item.field_id)
    if module is None or load_file is None or not isinstance(item.value, tuple):
        return False
    existing=page.locator(selector).all()
    payloads=[load_file(url) for url in item.value]
    old_names=[];replace_one=False
    if existing:
        old_names=[image.get_attribute("alt") for image in existing]
        if any(not name for name in old_names) or len(set(old_names))!=len(old_names):return False
        digests=[_gallery_asset_digest(page,image,timeout_ms) for image in existing]
        if any(d is None for d in digests):return False
        expected=[hashlib.sha256(p["buffer"]).digest() for p in payloads]
        if digests==expected:
            if not _gallery_matches(page,selector,old_names):return False
            uploaded_names.update(zip(item.value,old_names,strict=True))
            return True
        from app.services.kmong_media_delta import supports_gallery_replacement
        replace_one=(len(existing)==len(payloads)==1 and supports_gallery_replacement(reference,item.field_id))
        if not replace_one:
            logging.getLogger(__name__).warning("Kmong existing gallery replacement not verified field=%s", item.field_id)
            return False
    path = f"/api/gig-module/v1/gig-modules/forms/{module}/files"
    # Reveal the actual gallery before selecting the approved file. No server action.
    page.locator(f"css=#{module}").scroll_into_view_if_needed(timeout=timeout_ms)
    confirmed = list(old_names)
    for url, payload in zip(item.value,payloads,strict=True):
        try:
            with page.expect_response(lambda response: (
                response.request.method == "POST"
                and urlsplit(response.url).scheme == "https"
                and urlsplit(response.url).hostname == "kmong.com"
                and urlsplit(response.url).path == path
            ), timeout=timeout_ms) as event:
                page.locator(item.selector).set_input_files(payload, timeout=timeout_ms)
            response = event.value
            if not response.ok:
                logging.getLogger(__name__).warning("Kmong gallery upload rejected field=%s status=%s", item.field_id, response.status)
                return False
            body = response.json()
            name = body.get("fileName") if isinstance(body, dict) else None
            if not isinstance(name, str) or not name or len(name) > 1024 or name in confirmed:
                logging.getLogger(__name__).warning("Kmong gallery response identity missing field=%s", item.field_id)
                return False
            confirmed.append(name)
            logging.getLogger(__name__).info("Kmong gallery upload accepted field=%s status=%s", item.field_id, response.status)
            deadline = time.monotonic() + timeout_ms / 1000
            while time.monotonic() < deadline:
                if _gallery_matches(page, selector, confirmed):
                    break
                page.wait_for_timeout(100)
            else:
                logging.getLogger(__name__).warning("Kmong gallery preview not confirmed field=%s evidence=%s", item.field_id, _gallery_evidence(page, selector, confirmed))
                return False
            uploaded_names[url] = name
        except (PlaywrightError, ValueError, TypeError):
            logging.getLogger(__name__).warning("Kmong gallery upload response unavailable field=%s", item.field_id)
            return False
    if replace_one:
        old_image=page.locator(selector).first
        row=old_image.locator('xpath=ancestor::*[(self::li or self::div) and count(.//img)=1 and .//button[normalize-space(.)="삭제"]][1]')
        delete=row.get_by_role("button",name="삭제",exact=True)
        if row.count()!=1 or delete.count()!=1 or not delete.is_visible() or not delete.is_enabled():return False
        if old_image.get_attribute("alt")!=old_names[0]:return False
        delete.click(timeout=timeout_ms)
        deadline=time.monotonic()+timeout_ms/1000
        while time.monotonic()<deadline:
            if _gallery_matches(page,selector,confirmed[1:]):return True
            page.wait_for_timeout(100)
        return False
    return bool(confirmed)


def _kmong_timetable_count_matches(page, plan, *, exact):
    # Every approved row must be represented; never leave extra unapproved rows.
    days = [item for item in plan.inputs if item.field_id == "KMONG-P08.5-F05"]
    if not days:
        return True
    actual = page.locator('xpath=//*[@id="TIMETABLE"]//div[label[starts-with(normalize-space(.),"요일")]]//input[@role="combobox"]').count()
    return actual == len(days) if exact else actual <= len(days)


def _kmong_location_rows_match(page, plan, *, exact):
    modes = {item.field_id for item in plan.inputs if item.field_id in
             {"KMONG-P08.2.1-F01", "KMONG-P08.2.1-F01-ONLINE"} and item.value is True}
    if len(modes) != 2:
        return True
    offs = page.locator('#GIG_PLACE input[type=radio][value="offline"]')
    ons = page.locator('#GIG_PLACE input[type=radio][value="online"]')
    if offs.count() != ons.count():
        return False
    if offs.count() == 2:
        return (offs.nth(0).is_checked() and not ons.nth(0).is_checked()
                and not offs.nth(1).is_checked() and ons.nth(1).is_checked())
    # Only the newly created blank/offline first row may be extended. Never
    # reverse an existing row or remove an extra row to force a match.
    return not exact and offs.count() == 1 and not ons.nth(0).is_checked()


def _verify_edit_fields(page, command, plan, contract, filenames, *, failed_fields=None, pre_save=False):
    def mismatch(field):
        if failed_fields is not None:
            failed_fields.append(field)
        return False
    if not _kmong_timetable_count_matches(page, plan, exact=True):
        return mismatch("KMONG-P08.5-F05")
    if not _kmong_location_rows_match(page, plan, exact=True):
        return mismatch("KMONG-P08.2.1-F01")
    explicit, file_roles = contract
    by_id = {}
    for item in plan.inputs:
        by_id.setdefault(item.field_id, []).append(item)
    for row in command.inputs:
        field = row["field_id"]
        items = by_id.get(field, [])
        if not items:
            return mismatch(field)
        from app.adapters.browser.kmong_curriculum_image import FIELD as CURRICULUM_IMAGE
        if field == CURRICULUM_IMAGE:
            if not all(len(item.value)==1 and _curriculum_image_matches(page,item,filenames.get(item.value[0]),pre_save=pre_save) for item in items):
                return mismatch(field)
        elif field in file_roles:
            expected = [filenames.get(url) for url in row["value"]]
            if None in expected or not (_video_names_match(page, file_roles[field], expected) if field == KMONG_VIDEO_FIELD else _gallery_matches(page, file_roles[field], expected)):
                return mismatch(field)
        elif field in explicit:
            if not _verify_saved_input(page, explicit[field], row["value"], filenames, field_id=field):
                return mismatch(field)
        elif len(items) == 1 and items[0].kind == "tags":
            if _tag_values(page.locator(items[0].selector)) != list(items[0].value):
                return mismatch(field)
        elif not all(_verify_saved_input(page, item.selector,
                    list(item.value) if isinstance(item.value, tuple) else item.value,
                    filenames, field_id=field) for item in items):
            return mismatch(field)
    return True


def _open_kmong_edit_sections(page, reference, plan, timeout_ms):
    """Expand only pinned non-effect UI sections and require stable open state.

    The initial React render can replace a button or swallow a click during
    hydration. Retry only a positively observed collapsed section, before
    any detail input. Never replay a write or toggle an already-open section.
    """
    fields = {item.field_id for item in plan.inputs}
    wanted = [(section, prefix) for section, prefix in (("core", "KMONG-P08.4-"), ("additional", "KMONG-P08.5-"))
              if any(field.startswith(prefix) for field in fields)]
    pages = [p for p in reference.get("pages", []) if p.get("page_url", "").startswith("https://kmong.com/my-gigs/edit/")]
    for section, _ in wanted:
        closed = f'css=section#{section} > button[aria-expanded="false"]'
        opened = f'css=section#{section} > button[aria-expanded="true"]'
        if not any(item.get("locator", {}).get("fixed") == closed and
                   any(action.get("type") == "CLICK" and not action.get("effect") and not action.get("to")
                       and any(change.get("target", {}).get("locator") == opened
                               and change.get("target", {}).get("property") == "visible"
                               and change.get("expected") is True for change in action.get("changes", []))
                       for action in item.get("actions", []))
                   for spec in pages for item in spec.get("items", [])):
            return False
    if not wanted:
        return True
    deadline = time.monotonic() + timeout_ms / 1000
    clicks = {section: 0 for section, _ in wanted}
    last_click = {section: -float("inf") for section, _ in wanted}
    stable_since = None
    while time.monotonic() < deadline:
        all_open = True
        for section, _ in wanted:
            try:
                current = page.locator(f'css=section#{section} > button[aria-expanded]')
                if current.count() != 1 or not current.is_visible():
                    all_open = False
                    continue
                if current.get_attribute("aria-expanded") == "true":
                    continue
                all_open = False
                # Recheck the exact closed locator after a short stable interval.
                # Limit UI-only retries and do not click a potentially delayed toggle again.
                if (current.get_attribute("aria-expanded") == "false" and clicks[section] < 3
                    and time.monotonic() - last_click[section] >= 0.65):
                    closed = page.locator(f'css=section#{section} > button[aria-expanded="false"]')
                    if closed.count() == 1 and closed.is_visible() and closed.is_enabled():
                        clicks[section] += 1
                        last_click[section] = time.monotonic()
                        closed.click(timeout=max(1, min(500, int((deadline-time.monotonic())*1000))))
            except PlaywrightError:
                all_open = False  # React may have replaced the node; observe again.
        if all_open:
            if stable_since is None:
                stable_since = time.monotonic()
            elif time.monotonic() - stable_since >= 0.2:
                return True
        else:
            stable_since = None
        page.wait_for_timeout(75)
    logging.getLogger(__name__).warning("Kmong edit sections not stable sections=%s attempts=%s", [s for s,_ in wanted], clicks)
    return False


def _kmong_scalar_difference(page, command, plan, contract):
    """Positive evidence of a differing, readable scalar on the original edit page.

    Missing controls, unrendered empty values, galleries and arrays are not
    evidence that an update changed anything. The result contains no actual
    business values outside the local stack.
    """
    explicit, file_roles = contract
    for row in command.inputs:
        field = row["field_id"]
        items = [item for item in plan.inputs if item.field_id == field]
        if field in file_roles or not items:
            continue
        for index, item in enumerate(items):
            expected = item.value
            if type(expected) not in (str, int) or item.kind in ("tags", "string[]", "file[]"):
                continue
            try:
                if field in explicit:
                    controls = page.locator(explicit[field])
                    if controls.count() != len(items):
                        continue
                    control = controls.nth(index)
                else:
                    control = page.locator(item.selector)
                if control.count() != 1 or not control.is_visible():
                    continue
                is_combo = control.get_attribute("role") == "combobox"
                actual = _selected_combobox(control) if is_combo else _value(control)
                if not isinstance(actual, str) or not actual.strip():
                    continue
                if type(expected) is int:
                    unit = _KMONG_NUMERIC_OPTION_UNITS.get(field, "") if is_combo else ""
                    if unit and not actual.endswith(unit):
                        continue
                    raw = actual[:-len(unit)].strip() if unit else actual
                    if not re.fullmatch(r"[0-9]+(?:,[0-9]{3})*", raw):
                        continue
                    differs = not _matches_numeric(actual, expected, unit)
                else:
                    differs = actual != expected
                if differs:
                    return (field, index, actual)
            except (PlaywrightError, ValueError, TypeError):
                continue
    return None


def _kmong_observed_change(page, command, plan, contract):
    first = _kmong_scalar_difference(page, command, plan, contract)
    if first is None:
        return False
    page.wait_for_timeout(150)
    return first == _kmong_scalar_difference(page, command, plan, contract)



def _wait_edit_fields(page, command, plan, contract, filenames, timeout_ms, *, phase="verification"):
    """Require stable, full form evidence (including asynchronously rendered upload previews)."""
    deadline = time.monotonic() + timeout_ms / 1000
    while time.monotonic() < deadline:
        try:
            if _verify_edit_fields(page, command, plan, contract, filenames, pre_save=phase=="pre_save"):
                page.wait_for_timeout(150)
                if _verify_edit_fields(page, command, plan, contract, filenames, pre_save=phase=="pre_save"):
                    return True
        except (PlaywrightError, ValueError, TypeError):
            pass  # DOM may have been replaced between checks
        page.wait_for_timeout(100)
    failed = []
    try:
        _verify_edit_fields(page, command, plan, contract, filenames, failed_fields=failed, pre_save=phase=="pre_save")
    except (PlaywrightError, ValueError, TypeError):
        pass
    logging.getLogger(__name__).warning(
        "Kmong edit fields not stable work=%s claim=%s phase=%s field=%s",
        command.work_record_id, command.claim_record_id, phase, failed[0] if failed else "unknown",
    )
    return False


def _verify_saved_input(page, selector: str, expected, filenames: dict[str, str], *, field_id="") -> bool:
    controls = page.locator(selector)
    if isinstance(expected, list):
        evidence = [filenames.get(value, value) if isinstance(value, str) else value for value in expected]
    else:
        evidence = [expected]
    if controls.count() != len(evidence):
        return False
    for index, value in enumerate(evidence):
        locator = controls.nth(index)
        if isinstance(value, bool):
            observed = locator.evaluate("""node => {
                if (node.matches('input[type=checkbox],input[type=radio]')) return node.checked;
                const checked = node.getAttribute('aria-checked');
                return checked === 'true' ? true : checked === 'false' ? false : null;
            }""")
            if observed is not value:
                return False
        else:
            is_combo = locator.get_attribute("role") == "combobox"
            observed = _selected_combobox(locator) if is_combo else _value(locator)
            if type(value) is int:
                if not _matches_numeric(observed, value, _KMONG_NUMERIC_OPTION_UNITS.get(field_id, "") if is_combo else ""):
                    return False
            elif observed != str(value):
                return False
    return True


def _own_list_row(page, profile: ReadProfile, created_url: str, gig_id: str):
    rows = page.locator(profile.list_item_selector)
    matching = []
    for index in range(rows.count()):
        row = rows.nth(index)
        if profile.item_number_selector:
            if _value(row.locator(profile.item_number_selector)) == f"#{gig_id}":
                matching.append(row)
        else:
            hrefs = row.locator("a[href]").evaluate_all("nodes => nodes.map(node => node.href)")
            if created_url in hrefs:
                matching.append(row)
    return matching[0] if len(matching) == 1 else None


class ReferenceBrowserWriter:
    """Execute only a single unambiguous Reference effect and verify its own-list readback.

    Unsupported multi-step or target-parameterized paths return NOT_REACHED. Once the effect
    click is sent, any timeout or unclear readback returns UNKNOWN and is never retried here.
    """

    def __init__(
        self,
        profiles: dict[int, ReadProfile],
        open_context: Callable,
        settings,
        enabled: bool = False,
        load_file: Callable | None = None,
        preview: Callable | None = None,
        live=None,
        require_live: bool = False,
    ):
        self.profiles, self.open_context, self.settings, self.enabled = (
            profiles,
            open_context,
            settings,
            enabled,
        )

        self.load_file = load_file
        self.preview = preview
        self.live = live
        self.require_live = require_live
        self._borrowed_context = None
        self._borrowed_scope = None
        self._retain_kmong_create = False
        self._retained_kmong_editor = None
        self._retained_kmong_read_guard = None
        self._scoped_guards = []
        self.recovery_sessions = None  # trusted native pre-effect staging only
        self.recovery_scopes = {}
        self.recovery_save_resolver = None

    @contextmanager
    def _browser_context(self, opener, account_id, anchor, work_id, settings, allowed_hosts):
        if self._borrowed_context is None:
            with browser_context(opener, account_id, anchor, work_id, settings, allowed_hosts) as context:
                yield context
            return
        if (account_id, anchor, work_id) != self._borrowed_scope:
            raise RuntimeError("borrowed browser scope mismatch")
        context = self._borrowed_context
        before = set(context.pages)
        start = len(self._scoped_guards)
        try:
            yield context
        finally:
            for tab in set(context.pages) - before:
                if self._retain_kmong_create and tab is self._retained_kmong_editor:
                    continue
                try:
                    tab.close()
                except PlaywrightError:
                    pass
            for guard in reversed(self._scoped_guards[start:]):
                context.unroute("**/*", guard)
            del self._scoped_guards[start:]
            if (self._retain_kmong_create and self._retained_kmong_editor is not None
                    and self._retained_kmong_read_guard is None):
                # Between authorized stages the retained browser is read-only.
                self._retained_kmong_read_guard = install_read_only_guard(context, allowed_hosts, GuardLog())

    def _write_guard(self, context, allowed_hosts, **options):
        guard = install_write_host_guard(context, allowed_hosts, **options)
        if self._borrowed_context is not None:
            self._scoped_guards.append(guard)

    def _read_guard(self, context, allowed_hosts, log):
        guard = install_read_only_guard(context, allowed_hosts, log)
        if self._borrowed_context is not None:
            self._scoped_guards.append(guard)

    def _save_edit_once(self, context, effect, saved, command, profile, reference,
                        plan, contract, filenames, prior_difference):
        """Send the native save exactly once, optionally do a read-only recovery."""
        click_completed = False
        try:
            effect.click()
            click_completed = True
            saved.wait_for(state="visible", timeout=self.settings.navigation_timeout_ms)
            return None  # normal receipt, caller performs normal persisted verification
        except PlaywrightError:
            if profile.origin != "https://kmong.com":
                raise
        logging.getLogger(__name__).warning(
            "Kmong save indication missing work=%s claim=%s",
            command.work_record_id, command.claim_record_id,
        )
        exact = self._kmong_independent_readback(
            context, command, profile, reference, plan, contract, filenames
        )
        logging.getLogger(__name__).info(
            "Kmong independent save readback work=%s claim=%s matched=%s prior_difference=%s click_completed=%s",
            command.work_record_id, command.claim_record_id, exact, bool(prior_difference), click_completed,
        )
        if not exact or not prior_difference or not click_completed:
            return AttemptEvidence(
                EffectState.UNKNOWN, command.claim_record_id, url=command.target.url,
                reason_code="current_values_match_effect_unknown" if exact else "response_lost",
                failure_stage=WriteFailureStage.SAVE,
            )
        # The native click returned and the current owner-linked persisted
        # projection changed from a stable differing field to the full
        # approved form. Equality alone never qualifies.
        return AttemptEvidence(
            EffectState.CONFIRMED, command.claim_record_id, url=command.target.url,
            effects=tuple(command.expected_effects),
            observed=tuple(
                ObservedField(row["field_id"], FieldState.PRESENT, row["value"],
                              f"browser:{command.target.platform_id}:{command.claim_record_id}:reload:{row['field_id']}")
                for row in command.inputs
            ),
        )

    @staticmethod
    def _price_guard(command):
        # This capability is issued only for a single exact UPDATE input.
        from app.services.kmong_reconcile import PRICE, package_witness, price_values
        rows=[i for i in command.inputs if "kmong_price_guard" in i]
        if not rows:return None
        if (len(command.inputs)!=1 or len(rows)!=1 or rows[0].get("field_id")!=PRICE
                or command.purpose is not Purpose.UPDATE or not isinstance(command.target,LinkedDetail)
                or command.materials or not price_values(rows[0].get("value"))
                or not isinstance(rows[0]["kmong_price_guard"],dict)
                or not price_values(rows[0]["kmong_price_guard"].get("price"))
                or rows[0].get("expected_previous")!=rows[0]["kmong_price_guard"]["price"]
                or rows[0]["value"]==rows[0]["expected_previous"]):
            raise WritePlanRejected("approved_input_invalid")
        guard = rows[0]["kmong_price_guard"]
        fields = guard.get("fields")
        if guard.get("price_proof_version") != 1 or not isinstance(fields, dict) or package_witness({
            **{key: {"state": "present", "value": value} for key, value in fields.items()},
            PRICE: {"state": "present", "value": guard["price"]},
        }) != {"fields": fields, "price": guard["price"]}:
            raise WritePlanRejected("approved_input_invalid")
        return guard

    @staticmethod
    def _normal_delta_guard(command):
        from app.services.kmong_delta import valid_guard, valid_observed_guard
        rows = [i for i in command.inputs if "kmong_delta_guard" in i]
        if not rows:
            return None
        guard = rows[0]["kmong_delta_guard"]
        if isinstance(guard,dict) and guard.get("version")==3:
            from app.services.kmong_media_delta import valid_media_guard, CURRICULUM_FIELD
            if (not valid_media_guard(guard) or len(rows)!=1 or len(command.inputs)!=1 or len(command.materials)!=1
                    or command.purpose is not Purpose.UPDATE or not isinstance(command.target,LinkedDetail)
                    or not re.fullmatch(r"https://kmong\.com/gig/[0-9]+",command.target.url)
                    or tuple(command.expected_effects)!=("EXTERNAL_UPDATE",)
                    or rows[0].get("field_id")!=guard["field"] or rows[0].get("value")!=guard["after"]
                    or rows[0].get("expected_previous")!=guard["before"]
                    or (guard["field"]==CURRICULUM_FIELD and rows[0].get("row_bindings")!=[guard["row_binding"]])
                    or command.materials[0].get("file_id")!=guard["after"][0].rsplit("/",1)[-1]):
                raise WritePlanRejected("approved_input_invalid")
            return guard
        if isinstance(guard, dict) and guard.get("version") == 2:
            if (not valid_observed_guard(guard) or command.materials
                    or command.purpose is not Purpose.UPDATE or not isinstance(command.target, LinkedDetail)
                    or not re.fullmatch(r"https://kmong\.com/gig/[0-9]+", command.target.url)
                    or tuple(command.expected_effects) != ("EXTERNAL_UPDATE",)
                    or len(rows) != len(command.inputs) or len(rows) != len(guard["after"])
                    or {r.get("field_id") for r in rows} != set(guard["after"])
                    or any(r.get("kmong_delta_guard") != guard
                           or r.get("value") != guard["after"][r["field_id"]]
                           or r.get("expected_previous") != guard["before"][r["field_id"]]
                           or "kmong_price_guard" in r for r in rows)):
                raise WritePlanRejected("approved_input_invalid")
            return guard
        if (len(command.inputs) != 1 or len(rows) != 1 or command.materials
                or command.purpose is not Purpose.UPDATE or not isinstance(command.target, LinkedDetail)
                or not re.fullmatch(r"https://kmong\.com/gig/[0-9]+", command.target.url)
                or tuple(command.expected_effects) != ("EXTERNAL_UPDATE",)
                or not valid_guard(guard) or rows[0].get("field_id") != guard["field"]
                or rows[0].get("value") != guard["after"] or rows[0].get("expected_previous") != guard["before"]
                or "kmong_price_guard" in rows[0]):
            raise WritePlanRejected("approved_input_invalid")
        return guard

    @staticmethod
    def _owner_delta_guard(row, profile, guard, *, after=False):
        from app.services.kmong_delta import TITLE
        title = guard["after"] if after and guard.get("field") == TITLE else guard["title"]
        mark = profile.list_status_selectors.get("registration_status")
        # Reference proves a TEMP save, not arbitrary published-gig updates.
        return bool(mark and _value(row.locator(mark)) == "승인 전"
                    and _value(row.locator(profile.item_title_selector)) == title
                    and _read_kmong_categories(row, guard["categories"]) is not None)

    def _normal_delta_matches(self, page, reference, guard, *, after):
        from app.adapters.browser.kmong_detail import read_kmong_price_form, read_kmong_form
        from app.services.kmong_delta import PRICE, NAMES, valid_values
        if guard.get("version")==3:
            form=read_kmong_form(page,reference,guard["title"],guard["categories"],self.settings.settle_timeout_ms)
            if not isinstance(form,dict):return False
            expected={**guard["context"],**({guard["field"]:guard["before"]} if not after else {})}
            present={k:v["value"] for k,v in form.items() if isinstance(v,dict) and v.get("state")=="present" and v.get("value") is not None}
            if after:
                present.pop(guard["field"],None)
            return present==expected
        if guard.get("version") == 2:
            form = read_kmong_form(page, reference, guard["title"], guard["categories"], self.settings.settle_timeout_ms)
            if not isinstance(form, dict):
                return False
            expected = {**guard["context"], **guard["after" if after else "before"]}
            from app.services.kmong_delta import OFFLINE_ADDRESS, OFFLINE_NEGOTIABLE
            def matches(k,v):
                if k == OFFLINE_ADDRESS and v is None:
                    return (not after and expected.get(OFFLINE_NEGOTIABLE) is True
                            and form.get(OFFLINE_ADDRESS, {}).get("state") in {"absent","not_applicable"})
                return form.get(k) == {"state": "present", "value": v}
            return (all(matches(k,v) for k, v in expected.items())
                    and (not guard["names"] or form.get(NAMES) == {"state": "present", "value": guard["after"].get(NAMES, guard["names"]) if after else guard["names"]}))
        form = read_kmong_price_form(page, reference, guard["title"], guard["categories"],
                                     self.settings.settle_timeout_ms, grade_count=len(guard["names"]))
        return (valid_values(form.get(PRICE, {}).get("value"))
                and form.get(NAMES) == {"state": "present", "value": guard["names"]}
                and form.get(PRICE) == {"state": "present", "value": guard["after" if after else "before"]})

    @staticmethod
    def _owner_price_guard(row, profile, guard):
        fields=guard["fields"]
        mark=profile.list_status_selectors.get("registration_status")
        return bool(mark and _value(row.locator(mark))=="승인 전"
                    and _value(row.locator(profile.item_title_selector))==fields["KMONG-P07-F01"]
                    and _read_kmong_categories(row,[fields[f"KMONG-P07-F0{i}"] for i in (2,3,4)]) is not None)

    def _price_form_matches(self,page,command,reference,guard,*,after):
        from app.adapters.browser.kmong_detail import read_kmong_price_form
        from app.services.kmong_reconcile import package_witness
        fields=guard["fields"]
        price=command.inputs[0]["value"] if after else guard["price"]
        def observed():
            return package_witness(read_kmong_price_form(page,reference,fields["KMONG-P07-F01"],
                [fields[f"KMONG-P07-F0{i}"] for i in (2,3,4)],self.settings.settle_timeout_ms))
        expected={"fields":fields,"price":price}
        if observed()!=expected:return False
        page.wait_for_timeout(150)
        return observed()==expected

    def _kmong_independent_readback(self, context, command, profile, reference, plan, contract, filenames):
        """One bounded, read-only fresh edit page and authenticated owner-list check."""
        self._read_guard(context, profile.allowed_hosts, GuardLog())
        readback = context.new_page()
        try:
            response = readback.goto(plan.page_url, wait_until="domcontentloaded")
            if (
                response is None or response.status != 200 or readback.url != plan.page_url
                or not _open_kmong_edit_sections(readback, reference, plan, self.settings.settle_timeout_ms)
                or not _wait_edit_fields(readback, command, plan, contract, filenames,
                    self.settings.navigation_timeout_ms if contract[1] else self.settings.settle_timeout_ms,
                    phase="independent_readback")
            ):
                return False
            price_guard=self._price_guard(command)
            if price_guard is not None and not self._price_form_matches(readback,command,reference,price_guard,after=True):
                return False
            normal_guard = self._normal_delta_guard(command)
            if normal_guard is not None and not self._normal_delta_matches(readback, reference, normal_guard, after=True):
                return False
            owner_response = readback.goto(profile.list_path, wait_until="domcontentloaded")
            if owner_response is None or owner_response.status != 200 or readback.url != profile.list_path:
                return False
            readback.locator(profile.logged_in_selector).wait_for(
                state="visible", timeout=self.settings.settle_timeout_ms)
            gid = command.target.url.rsplit("/", 1)[1]
            deadline = time.monotonic() + self.settings.settle_timeout_ms / 1000
            while time.monotonic() < deadline:
                owner_row=_own_list_row(readback, profile, command.target.url, gid)
                if owner_row is not None:
                    return ((price_guard is None or self._owner_price_guard(owner_row,profile,price_guard))
                            and (normal_guard is None or self._owner_delta_guard(owner_row, profile, normal_guard, after=True)))
                readback.wait_for_timeout(100)
            return False
        except (PlaywrightError, ValueError, TypeError):
            return False
        finally:
            readback.close()

    def _preview(self, page, stage):
        if self.preview is not None:
            try:
                self.preview(page, stage)
            except Exception:
                pass

    def _kmong_edit_links(
        self, command: WriteCommand, reference: JsonObject, profile: ReadProfile
    ) -> list[str]:
        if (
            profile.origin != "https://kmong.com"
            or profile.list_path != "https://kmong.com/my-gigs"
            or profile.list_item_selector != _KMONG_LIST_ROW
            or not profile.logged_in_selector
        ):
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        link_selector = 'css=a[href*="/my-gigs/edit/"]'
        button_selector = 'css=button:text-is("편집하기")'
        page_spec = next(
            (page for page in reference.get("pages", []) if page.get("page_url") == profile.list_path),
            None,
        )
        if not page_spec or not any(
            item.get("locator", {}).get("fixed") == link_selector
            and any(action.get("type") == "CLICK" for action in item.get("actions", []))
            for item in page_spec.get("items", [])
        ):
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        button_pinned = any(
            item.get("locator", {}).get("fixed") == profile.list_item_selector + " button:text-is(\"편집하기\")"
            and any(action.get("type") == "CLICK" for action in item.get("actions", []))
            for item in page_spec["items"]
        )
        with self._browser_context(
            self.open_context, command.account_id, profile.anchor, command.work_record_id,
            self.settings, profile.allowed_hosts,
        ) as context:
            self._read_guard(context, profile.allowed_hosts, GuardLog())
            page = context.new_page()
            response = page.goto(profile.list_path, wait_until="domcontentloaded")
            if response is None or response.status != 200 or page.url != profile.list_path:
                raise WritePlanRejected("reference_page_url_parameter_unresolved")
            try:
                page.locator(profile.logged_in_selector).wait_for(state="visible", timeout=self.settings.settle_timeout_ms)
            except PlaywrightError:
                raise WritePlanRejected("auth_required") from None
            match = re.fullmatch(r"/gig/([0-9]+)", urlsplit(command.target.url).path)
            deadline = time.monotonic() + self.settings.settle_timeout_ms / 1000
            row = _own_list_row(page, profile, command.target.url, match[1]) if match else None
            while match and row is None and time.monotonic() < deadline:
                page.wait_for_timeout(100)
                row = _own_list_row(page, profile, command.target.url, match[1])
            if row is None:
                raise WritePlanRejected("reference_page_url_parameter_unresolved")
            price_guard=self._price_guard(command)
            if price_guard is not None and not self._owner_price_guard(row,profile,price_guard):
                raise WritePlanRejected("precondition_failed")
            normal_guard = self._normal_delta_guard(command)
            if normal_guard is not None and not self._owner_delta_guard(row, profile, normal_guard):
                raise WritePlanRejected("precondition_failed")
            links = row.locator(link_selector).evaluate_all("nodes => nodes.map(node => node.href)")
            if links:
                return [resolve_kmong_edit_url(command.target.url, links)]
            button = row.get_by_role("button", name="편집하기", exact=True)
            if button_pinned:
                try:
                    button.wait_for(state="visible", timeout=self.settings.settle_timeout_ms)
                except PlaywrightError:
                    pass
            if not button_pinned or button.count() != 1 or not button.is_visible() or not button.is_enabled():
                raise WritePlanRejected("reference_page_url_parameter_unresolved")
            button.click()
            deadline = time.monotonic() + self.settings.navigation_timeout_ms / 1000
            while time.monotonic() < deadline:
                candidates = [tab.url for tab in context.pages if "/my-gigs/edit/" in tab.url]
                if candidates:
                    return [resolve_kmong_edit_url(command.target.url, candidates)]
                page.wait_for_timeout(75)
            raise WritePlanRejected("reference_page_url_parameter_unresolved")


    def _preflight_edit(self, command, reference, profile):
        # This is only an in-memory compiler probe. No browser or external URL is opened.
        provisional = LinkedDetail(command.target.platform_id, command.target.lesson_id,
                                   "https://kmong.com/gig/1")
        sample = replace(command, purpose=Purpose.UPDATE, target=provisional,
                         expected_effects=("EXTERNAL_UPDATE",))
        plan = compile_write_plan(
            sample, reference,
            own_list_links=["https://kmong.com/my-gigs/edit/1?rootCategoryId=1&subCategoryId=1&thirdCategoryId=1"],
        )
        if _edit_readback_contract(reference, profile, plan) is None:
            raise WritePlanRejected("reference_result_readback_missing")
        if any(item.kind == "file[]" for item in plan.inputs) and self.load_file is None:
            raise WritePlanRejected("approved_file_loader_unavailable")

    def _create_then_edit(self, command, reference, profile, new_inputs, edit_inputs):
        # The actual native CREATE already navigates to the editor. Keep only
        # that exact page within the same borrowed account/work browser lease
        # while a separate owner-list page verifies the new ID. No new write or
        # special authentication route is introduced.
        retain = self._borrowed_context is not None
        self._retain_kmong_create = retain
        try:
            return self._create_then_edit_impl(command, reference, profile, new_inputs, edit_inputs)
        finally:
            self._retain_kmong_create = False
            page, self._retained_kmong_editor = self._retained_kmong_editor, None
            if page is not None:
                try:
                    page.close()
                except PlaywrightError:
                    pass
            guard, self._retained_kmong_read_guard = self._retained_kmong_read_guard, None
            if guard is not None and self._borrowed_context is not None:
                self._borrowed_context.unroute("**/*", guard)

    def _create_then_edit_impl(self, command, reference, profile, new_inputs, edit_inputs):
        # Validate the entire approved form before creating anything.
        if len(new_inputs) + len(edit_inputs) != len(command.inputs):
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                                   reason_code="approved_inputs_not_on_effect_page",
                                   failure_stage=WriteFailureStage.BROWSER_CREATION)
        requested_title = next((i.get("value") for i in new_inputs if i.get("field_id") == "KMONG-P07-F01"), None)
        detail_title = next((i for i in edit_inputs if i.get("field_id") == "KMONG-EDIT-TITLE"), None)
        if detail_title is not None and detail_title.get("value") != requested_title:
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, reason_code="approved_input_reference_mismatch")
        # New-page title is already written by CREATE; do not open a separate
        # edit-title dialog merely to repeat the same value.
        detail_inputs = tuple(i for i in edit_inputs if i.get("field_id") != "KMONG-EDIT-TITLE")
        try:
            self._preflight_edit(replace(command, inputs=detail_inputs), reference, profile)
        except WritePlanRejected as exc:
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                                   reason_code=exc.reason, failure_stage=WriteFailureStage.BROWSER_CREATION)
        created = self.execute(replace(command, inputs=new_inputs), reference)
        if not created.url:
            return created
        linked = LinkedDetail(command.target.platform_id, command.target.lesson_id, created.url)
        if created.effect is not EffectState.CONFIRMED:
            # The exact new ID came from this attempt's post-click navigation.
            # A failed GET/readback must not cause another CREATE. Try only an
            # independent, read-only verification of that very same ID.
            if created.effect is not EffectState.UNKNOWN or not re.fullmatch(r"https://kmong\.com/gig/\d+", created.url):
                return created
            try:
                facts = self._category_observations(replace(command, target=linked), profile, new_inputs,
                                                    confirmed_title=requested_title)
            except (OSError, PlaywrightError, ProfileStoreError, RuntimeError, ValueError):
                facts = None
            if facts is None:
                return created
            created = replace(created, effect=EffectState.CONFIRMED, effects=tuple(command.expected_effects),
                              observed=facts, reason_code=None, failure_stage=None)
        try:
            edited = self.execute(replace(command, target=linked, purpose=Purpose.UPDATE, inputs=detail_inputs,
                                          expected_effects=("EXTERNAL_UPDATE",)), reference)
        except Exception:
            return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, url=created.url,
                                   observed=created.observed, reason_code="response_lost",
                                   failure_stage=WriteFailureStage.SAVE)
        if edited.effect is not EffectState.CONFIRMED or edited.url != created.url:
            # The new ID is verified, but the user's full registration was not.
            # Returning UNKNOWN prevents blind replay and preserves the created ID.
            return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, url=created.url,
                                   observed=created.observed,
                                   reason_code=("response_lost" if edited.reason_code == "current_values_match_effect_unknown"
                                                else edited.reason_code or "response_lost"),
                                   failure_stage=edited.failure_stage or WriteFailureStage.SAVE)
        try:
            facts = self._category_observations(replace(command, target=linked), profile, new_inputs,
                                                confirmed_title=requested_title)
        except (OSError, PlaywrightError, ProfileStoreError, RuntimeError, ValueError):
            facts = None
        if facts is None:
            return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, url=created.url,
                                   observed=created.observed, reason_code="response_lost",
                                   failure_stage=WriteFailureStage.SAVE)
        title_observation = (replace(facts[0], field_id="KMONG-EDIT-TITLE"),) if detail_title is not None else ()
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, url=created.url,
                               effects=tuple(command.expected_effects),
                               observed=(*facts, *title_observation, *edited.observed))

    def _category_observations(self, command, profile, new_inputs, *, confirmed_title=None):
        by_id = {i["field_id"]: i for i in new_inputs}
        ids = ("KMONG-P07-F01", "KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04")
        if set(ids) != set(by_id):
            return None
        target_id = re.fullmatch(r"/gig/(\d+)", urlsplit(command.target.url).path)
        if target_id is None:
            return None
        with self._browser_context(self.open_context, command.account_id, profile.anchor, command.work_record_id,
                             self.settings, profile.allowed_hosts) as ctx:
            self._read_guard(ctx, profile.allowed_hosts, GuardLog())
            page = ctx.new_page()
            response = page.goto(profile.list_path, wait_until="domcontentloaded")
            if response is None or response.status != 200 or page.url != profile.list_path:
                return None
            try:
                page.locator(profile.logged_in_selector).wait_for(state="visible", timeout=self.settings.settle_timeout_ms)
            except PlaywrightError:
                return None
            deadline = time.monotonic() + self.settings.settle_timeout_ms / 1000
            while True:
                row = _own_list_row(page, profile, command.target.url, target_id[1])
                categories = _read_kmong_categories(row, [by_id[key]["value"] for key in ids[1:]]) if row else None
                title = _value(row.locator(profile.item_title_selector)) if row else None
                if categories is not None and title is not None and (confirmed_title is None or title == confirmed_title):
                    break
                if time.monotonic() >= deadline:
                    return None
                page.wait_for_timeout(100)
            return tuple(ObservedField(key, FieldState.PRESENT, value,
                                       f"browser:{command.target.platform_id}:{command.claim_record_id}:own-list:{target_id[1]}:{key}")
                         for key, value in zip(ids, (title, *categories), strict=True))

    def _save_kmong_changed_title(self, page, command, reference, title, expected_previous):
        """Title confirm performs the complete draft PUT. Do not click normal save again."""
        opener='css=button:text-is("편집")';input_selector='css=[role="dialog"] input[placeholder="제목을 입력해 주세요"]';confirm='css=[role="dialog"] button:has-text("변경하기")'
        pins={i.get("locator",{}).get("fixed"):i.get("actions",[]) for p in reference.get("pages",[]) if p.get("page_url","").startswith("https://kmong.com/my-gigs/edit/") for i in p.get("items",[])}
        if not (any(a.get("type")=="CLICK" and not a.get("effect") for a in pins.get(opener,[])) and
                any(a.get("type")=="INPUT" for a in pins.get(input_selector,[])) and
                any(a.get("type")=="CLICK" and a.get("effect",{}).get("operation")=="UPDATE" for a in pins.get(confirm,[]))):return False
        button=page.get_by_role("button",name="편집",exact=True)
        if button.count()!=1 or not button.is_visible() or not button.is_enabled():return False
        button.click();control=page.locator(input_selector);control.wait_for(state="visible",timeout=self.settings.settle_timeout_ms)
        if control.count()!=1 or control.input_value()!=expected_previous:return False
        from app.adapters.browser.write_plan import validate_text_length
        maximum = validate_text_length(title, pins[input_selector])
        if maximum is None:
            return False
        control.fill(title);control.blur();dialog=page.get_by_role("dialog");expected_count=f"{len(title.encode('utf-16-le'))//2}/{maximum}"
        deadline=time.monotonic()+self.settings.settle_timeout_ms/1000
        while time.monotonic()<deadline:
            if control.count()==1 and control.input_value()==title and expected_count in dialog.inner_text():break
            page.wait_for_timeout(100)
        else:return False
        submit=dialog.get_by_role("button",name="변경하기",exact=True)
        if submit.count()!=1 or not submit.is_enabled():return False
        gid=command.target.url.rsplit("/",1)[-1]
        path=f"/gig-app/gig-module/v1/gig-modules/form/{gid}/draft"
        # This is one actual effect, never a retry. The exact same-target draft response is required.
        with page.expect_response(lambda response: response.request.method=="PUT" and urlsplit(response.url).scheme=="https" and urlsplit(response.url).hostname=="api.kmong.com" and urlsplit(response.url).path==path,timeout=self.settings.navigation_timeout_ms) as event:
            submit.click()
        response=event.value
        if not response.ok:return False
        dialog.wait_for(state="hidden",timeout=self.settings.navigation_timeout_ms)
        return page.get_by_text(title,exact=True).count()==1

    def _execute_kmong_title_delta(self, command, reference, profile, guard):
        sent = False
        try:
            url, = self._kmong_edit_links(command, reference, profile)
            with self._browser_context(self.open_context, command.account_id, profile.anchor,
                                       command.work_record_id, self.settings, profile.allowed_hosts) as ctx:
                self._write_guard(ctx, profile.allowed_hosts)
                page = ctx.new_page()
                response = page.goto(url, wait_until="domcontentloaded")
                if response is None or response.status != 200 or page.url != url:
                    raise WritePlanRejected("precondition_failed")
                # The helper compares the old dialog value, then submits one
                # exact draft PUT. Any ambiguous result after entry is UNKNOWN.
                sent = True
                if not self._save_kmong_changed_title(page, command, reference, guard["after"], guard["before"]):
                    raise WritePlanRejected("response_lost")
            with self._browser_context(self.open_context, command.account_id, profile.anchor,
                                       command.work_record_id, self.settings, profile.allowed_hosts) as ctx:
                self._read_guard(ctx, profile.allowed_hosts, GuardLog())
                page = ctx.new_page()
                response = page.goto(profile.list_path, wait_until="domcontentloaded")
                if response is None or response.status != 200 or page.url != profile.list_path:
                    raise WritePlanRejected("response_lost")
                page.locator(profile.logged_in_selector).wait_for(state="visible", timeout=self.settings.settle_timeout_ms)
                gid = command.target.url.rsplit("/", 1)[-1]
                deadline = time.monotonic() + self.settings.settle_timeout_ms / 1000
                while time.monotonic() < deadline:
                    row = _own_list_row(page, profile, command.target.url, gid)
                    if row is not None and self._owner_delta_guard(row, profile, guard, after=True):
                        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, command.target.url,
                            command.expected_effects, (ObservedField(guard["field"], FieldState.PRESENT, guard["after"],
                            f"browser:{command.target.platform_id}:{command.claim_record_id}:title-readback"),))
                    page.wait_for_timeout(100)
                raise WritePlanRejected("response_lost")
        except (WritePlanRejected, OSError, PlaywrightError, ProfileStoreError, RuntimeError, ValueError):
            return AttemptEvidence(EffectState.UNKNOWN if sent else EffectState.NOT_REACHED,
                command.claim_record_id, url=command.target.url,
                reason_code="response_lost" if sent else "precondition_failed",
                failure_stage=WriteFailureStage.SAVE if sent else WriteFailureStage.INPUT_ELEMENT_CHECK)

    def _update_full_form(self, command, reference, profile, new_inputs, edit_inputs):
        if len(new_inputs) + len(edit_inputs) != len(command.inputs):
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, reason_code="approved_inputs_not_on_effect_page")
        requested_title = next((i.get("value") for i in new_inputs if i.get("field_id") == "KMONG-P07-F01"), None)
        detail_title = next((i for i in edit_inputs if i.get("field_id") == "KMONG-EDIT-TITLE"), None)
        if detail_title is not None and detail_title.get("value") != requested_title:
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, reason_code="approved_input_reference_mismatch")
        detail_inputs = tuple(i for i in edit_inputs if i.get("field_id") != "KMONG-EDIT-TITLE")
        title_row=next((i for i in new_inputs if i.get("field_id")=="KMONG-P07-F01"),{})
        previous_title=title_row.get("expected_previous",requested_title)
        title_change=(requested_title,previous_title) if isinstance(previous_title,str) and previous_title!=requested_title else None
        try:
            self._preflight_edit(replace(command, inputs=detail_inputs), reference, profile)
            # Category changes reset form fields and remain outside this verified update path.
            if self._category_observations(command, profile, new_inputs, confirmed_title=previous_title) is None:
                return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, reason_code="reference_dialog_path_unresolved",
                                       failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
        except (WritePlanRejected, OSError, PlaywrightError, ProfileStoreError, RuntimeError, ValueError):
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, reason_code="structure_changed",
                                   failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
        edited = self.execute(replace(command, inputs=detail_inputs), reference, title_change=title_change) if title_change else self.execute(replace(command, inputs=detail_inputs), reference)
        current_match_only = edited.reason_code == "current_values_match_effect_unknown"
        if edited.effect is not EffectState.CONFIRMED and not current_match_only:
            return edited
        try:
            confirmed_title = next(i["value"] for i in new_inputs if i["field_id"] == "KMONG-P07-F01")
            facts = self._category_observations(command, profile, new_inputs, confirmed_title=confirmed_title)
        except (OSError, PlaywrightError, ProfileStoreError, RuntimeError, ValueError, StopIteration):
            facts = None
        if facts is None:
            return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, url=command.target.url,
                                   reason_code="response_lost", failure_stage=WriteFailureStage.SAVE)
        if current_match_only:
            return edited  # Current comparison does not settle historical effect or applied update.
        title_observation = (replace(facts[0], field_id="KMONG-EDIT-TITLE"),) if detail_title is not None else ()
        return replace(edited, observed=(*facts, *title_observation, *edited.observed))

    def _kmong_delete_temp(self, command, reference, profile):
        """Delete only the pinned, authenticated TEMP listing; one confirmation click."""
        target = command.target
        sent = False
        stage = WriteFailureStage.BROWSER_CREATION
        url = getattr(target, "url", None)
        def failure(reason):
            return AttemptEvidence(EffectState.UNKNOWN if sent else EffectState.NOT_REACHED,
                                   command.claim_record_id, url=url, reason_code=reason,
                                   failure_stage=stage)
        if not isinstance(target, LinkedDetail) or not isinstance(url, str) or not re.fullmatch(r"https://kmong\.com/gig/[0-9]+", url):
            return failure("reference_page_url_parameter_unresolved")
        if command.inputs or command.materials:
            return failure("approved_effect_mismatch")
        gid = url.rsplit("/", 1)[1]
        try:
            plan = compile_write_plan(command, reference)
            if (plan.page_url != profile.list_path or profile.list_path != "https://kmong.com/my-gigs"
                or profile.list_item_selector != _KMONG_LIST_ROW
                or plan.effect_selector != 'role=button[name="네"]' or not profile.list_total_selector
                or not profile.item_number_selector or not profile.logged_in_selector):
                return failure("reference_result_check_missing")
            spec = [p for p in reference.get("pages", []) if p.get("page_url") == profile.list_path]
            if len(spec) != 1:
                return failure("reference_operation_ambiguous")
            more_raw = profile.list_item_selector + ' button[aria-label="더보기"]'
            def pinned_click(locator, next_locator):
                return any(item.get("locator", {}).get("fixed") == locator and
                           any(action.get("type") == "CLICK" and not action.get("effect") and
                               any(change.get("target", {}).get("locator") == next_locator and
                                   change.get("target", {}).get("property") == "visible" and change.get("expected") is True
                                   for change in action.get("changes", []))
                               for action in item.get("actions", [])) for item in spec[0].get("items", []))
            if not pinned_click(more_raw, "text=삭제") or not pinned_click("text=삭제", plan.effect_selector):
                return failure("reference_locator_unresolved")
            deletion = [action for item in spec[0].get("items", []) if item.get("locator", {}).get("fixed") == plan.effect_selector
                        for action in item.get("actions", []) if action.get("type") == "CLICK" and
                        action.get("effect", {}).get("operation") == "DELETE"]
            if len(deletion) != 1 or deletion[0]["effect"].get("target") != "서비스 초안(TEMP)":
                return failure("approved_effect_mismatch")

            def full_ids(page, expected=None):
                deadline = time.monotonic() + self.settings.settle_timeout_ms / 1000
                while True:
                    total = _value(page.locator(profile.list_total_selector))
                    number = re.search(r"[0-9]+", (total or "").replace(",", ""))
                    rows = page.locator(profile.list_item_selector)
                    ids = [_value(row.locator(profile.item_number_selector)) for row in rows.all()]
                    if (page.url == profile.list_path and page.locator(profile.logged_in_selector).is_visible()
                            and number and int(number[0]) == len(ids)
                            and all(i and re.fullmatch(r"#[0-9]+", i) for i in ids) and len(set(ids)) == len(ids)):
                        facts = set(ids)
                        if expected is None or facts == expected:
                            return facts
                    if time.monotonic() >= deadline:
                        return None
                    page.wait_for_timeout(100)

            with self._browser_context(self.open_context, command.account_id, profile.anchor, command.work_record_id,
                                 self.settings, profile.allowed_hosts) as ctx:
                self._write_guard(ctx, profile.allowed_hosts)
                page = ctx.new_page()
                stage = WriteFailureStage.PAGE_ACCESS
                nav = page.goto(profile.list_path, wait_until="domcontentloaded")
                if nav is None or nav.status != 200: return failure("page_unavailable")
                before = full_ids(page)
                if before is None or "#"+gid not in before: return failure("precondition_failed")
                row = _own_list_row(page, profile, url, gid)
                if row is None: return failure("structure_changed")
                status_selector = (profile.list_status_selectors or {}).get("registration_status")
                # Kmong shows the pre-submission draft as 승인 전, and has both
                # edit and register controls. WAITING and public listings are excluded.
                more = row.get_by_role("button", name="더보기", exact=True)
                edit = row.get_by_role("button", name="편집하기", exact=True)
                register = row.get_by_role("button", name="등록하기", exact=True)
                stage = WriteFailureStage.INPUT_ELEMENT_CHECK
                for control in (more, edit, register):
                    try: control.wait_for(state="visible", timeout=self.settings.settle_timeout_ms)
                    except PlaywrightError: return failure("structure_changed")
                if not status_selector or _value(row.locator(status_selector)) != "승인 전" or not all(
                    button.count() == 1 and button.is_visible() and button.is_enabled()
                    for button in (more, edit, register)):
                    return failure("precondition_failed")
                self._preview(page, "delete_target_verified")
                more.click()
                menu = page.get_by_role("button", name="삭제", exact=True)
                menu.wait_for(state="visible", timeout=self.settings.settle_timeout_ms)
                if menu.count() != 1 or not menu.is_enabled(): return failure("structure_changed")
                menu.click()
                dialog = page.get_by_role("dialog").filter(has_text="서비스를 삭제하시겠어요?")
                dialog.wait_for(state="visible", timeout=self.settings.settle_timeout_ms)
                confirm = dialog.get_by_role("button", name="네", exact=True)
                if (dialog.count() != 1 or confirm.count() != 1 or not confirm.is_enabled()
                    or "서비스를 한 번 삭제하면 되돌릴 수 없어요" not in dialog.inner_text()):
                    return failure("structure_changed")
                self._preview(page, "delete_before_confirm")
                stage = WriteFailureStage.SAVE
                sent = True
                confirm.click()
                dialog.wait_for(state="hidden", timeout=self.settings.navigation_timeout_ms)
                self._preview(page, "delete_after_confirm")
                # Confirm a complete, fresh list with exactly this target removed.
                # A lost final response or changed unrelated listing is not proof.
                nav = page.goto(profile.list_path, wait_until="domcontentloaded")
                if nav is None or nav.status != 200: return failure("response_lost")
                if full_ids(page, before - {"#"+gid}) is None: return failure("save_unconfirmed")
                self._preview(page, "delete_verified")
                return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, url=url,
                                       effects=("EXTERNAL_DELETE",))
        except WritePlanRejected as exc:
            return failure(exc.reason if exc.reason in _SAFE_PLAN_REASONS else "reference_plan_rejected")
        except (OSError, ProfileStoreError, PlaywrightError, RuntimeError, ValueError):
            return failure("response_lost" if sent else "structure_changed")

    def execute(self, command: WriteCommand, reference: JsonObject, *, title_change=None) -> AttemptEvidence:
        if not self.enabled:
            return AttemptEvidence(
                EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code="browser_write_disabled",
                failure_stage=WriteFailureStage.BROWSER_CREATION,
            )
        profile = self.profiles.get(command.target.platform_id)
        if profile is None:
            return AttemptEvidence(
                EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code="platform_not_supported",
                failure_stage=WriteFailureStage.BROWSER_CREATION,
            )
        # Mule has a distinct owner-scoped native UI candidate. Its currently
        # unadmitted reference must never enter generic write/recovery staging.
        if profile.origin == "https://www.mule.co.kr":
            from app.adapters.browser.mule_ui_executor import execute_mule_owned_ui
            return execute_mule_owned_ui(command, reference)
        if self.live is not None:
            invoked = False
            def execute_in_context(page):
                nonlocal invoked
                invoked = True
                # Login input is closed by D8. Quiesce original pages before
                # enabling write routes; never let a login tab share the write guard.
                for tab in page.context.pages:
                    if tab != page:
                        tab.goto("about:blank")
                runner = copy(self)
                runner.live = None
                runner.require_live = False
                runner._borrowed_context = page.context
                runner._borrowed_scope = (command.account_id, profile.anchor, command.work_record_id)
                runner._scoped_guards = []
                from app.adapters.browser.soomgo_quote import quote_bookmark_id, quote_reference_supported
                quote_action=profile.origin=="https://soomgo.com" and quote_reference_supported(reference) and (
                    command.purpose is Purpose.CREATE or quote_bookmark_id(getattr(command.target,"url",None)) is not None)
                if (runner.recovery_sessions is not None and runner.recovery_scopes and title_change is None
                        and command.prompie_membership is None and not quote_action
                        and not any("kmong_delta_guard" in i for i in command.inputs)):
                    from app.adapters.browser.native_recovery import try_stage_native_save
                    staged = try_stage_native_save(page,runner,profile,command,reference,runner.recovery_sessions,runner.recovery_scopes,runner.recovery_sessions.clock)
                    if staged is not None:
                        return staged
                return runner.execute(command, reference, title_change=title_change)
            try:
                handled, evidence = self.live.run_authorized_write(
                    command.account_id, profile.platform_id, command.work_record_id, execute_in_context)
                if handled:
                    if isinstance(evidence, AttemptEvidence):
                        return evidence
                    return AttemptEvidence(EffectState.UNKNOWN if invoked else EffectState.NOT_REACHED,
                        command.claim_record_id, reason_code="response_lost" if invoked else "platform_unreachable",
                        failure_stage=WriteFailureStage.SAVE if invoked else WriteFailureStage.BROWSER_CREATION)
            except (OSError, ProfileStoreError, PlaywrightError, RuntimeError, ValueError):
                return AttemptEvidence(EffectState.UNKNOWN if invoked else EffectState.NOT_REACHED,
                    command.claim_record_id, reason_code="response_lost" if invoked else "platform_unreachable",
                    failure_stage=WriteFailureStage.SAVE if invoked else WriteFailureStage.BROWSER_CREATION)
        if self.require_live:
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                reason_code="access_unavailable", failure_stage=WriteFailureStage.BROWSER_CREATION)
        if profile.origin == "https://soomgo.com":
            from app.adapters.browser.soomgo_quote import quote_bookmark_id,quote_reference_supported,compile_quote_plan,execute_quote_page
            if quote_bookmark_id(getattr(command.target,"url",None)) is not None or (command.purpose is Purpose.CREATE and quote_reference_supported(reference)):
                complete=None;entered=False
                try:
                    compile_quote_plan(command,reference)
                    with self._browser_context(self.open_context,command.account_id,profile.anchor,
                                               command.work_record_id,self.settings,profile.allowed_hosts) as context:
                        self._write_guard(context,profile.allowed_hosts)
                        page=context.new_page();entered=True
                        complete=execute_quote_page(page,command,reference)
                        return complete
                except (OSError,ProfileStoreError,PlaywrightError,RuntimeError,ValueError):
                    if isinstance(complete,AttemptEvidence):return complete
                    return AttemptEvidence(EffectState.UNKNOWN if entered else EffectState.NOT_REACHED,command.claim_record_id,
                        reason_code="response_lost" if entered else "reference_plan_rejected",
                        failure_stage=WriteFailureStage.UNKNOWN if entered else WriteFailureStage.BROWSER_CREATION)
            from app.adapters.browser.soomgo_services import compile_soomgo_update, execute_soomgo_update
            entered = False
            completed = None
            try:
                from app.services.lesson.soomgo_education_candidate import EDUCATION_RECORDS_FIELD
                education = any(row.get("field_id") == EDUCATION_RECORDS_FIELD for row in command.inputs)
                if education:
                    from app.adapters.browser.soomgo_education_write_candidate import compile_education_update, execute_education_update
                    compile_education_update(command, reference)
                else:
                    compile_soomgo_update(command, reference)
                with self._browser_context(self.open_context, command.account_id, profile.anchor,
                                           command.work_record_id, self.settings, profile.allowed_hosts) as context:
                    self._write_guard(context, profile.allowed_hosts)
                    page = context.new_page()
                    entered = True
                    if education:
                        completed = execute_education_update(page, command, reference)
                    else:
                        completed = execute_soomgo_update(page, command, reference, resolve_save=self.recovery_save_resolver) if self.recovery_save_resolver is not None else execute_soomgo_update(page, command, reference)
                    return completed
            except (OSError, ProfileStoreError, PlaywrightError, RuntimeError, ValueError) as exc:
                if isinstance(completed, AttemptEvidence):
                    logging.getLogger(__name__).warning("write context cleanup failed (%s)", type(exc).__name__)
                    return completed
                return AttemptEvidence(EffectState.UNKNOWN if entered else EffectState.NOT_REACHED,
                    command.claim_record_id,
                    reason_code="response_lost" if entered else (
                        "reference_plan_rejected" if isinstance(exc, WritePlanRejected) else "platform_unreachable"),
                    failure_stage=WriteFailureStage.UNKNOWN if entered else WriteFailureStage.BROWSER_CREATION)
        if profile.origin == "https://prompie.com":
            from app.adapters.browser.prompie_lesson import compile_prompie_plan, execute_prompie_page, resolve_approved_service, resolve_curriculum_service
            permit={"url":None,"method":None,"used":False,"status":None}
            def run_page(page):
                # The authenticated context may still own a login page. Only the
                # dedicated action page may issue the exact armed native write.
                def context_guard(route):
                    req=route.request
                    if req.method in ("GET","HEAD","OPTIONS"):
                        route.fallback()
                    elif req.url==permit["url"] and req.method==permit["method"] and req.frame.page==page:
                        route.fallback()
                    else:
                        route.abort()
                page.context.route("**/*",context_guard)
                def guard(route):
                    request=route.request
                    if urlsplit(request.url).hostname not in profile.allowed_hosts and not request.url.startswith(("data:","blob:")):
                        route.abort()
                    elif request.method in ("GET","HEAD","OPTIONS"):
                        route.fallback()
                    elif not permit["used"] and request.method==permit["method"] and request.url==permit["url"]:
                        permit["used"]=True
                        route.fallback()
                    else: route.abort()
                def response(r):
                    if permit["used"] and r.request.method==permit["method"] and r.url==permit["url"]:
                        permit["status"]=r.status
                page.route("**/*",guard)
                page.on("response",response)
                try:
                    if command.prompie_membership is not None:
                        from app.adapters.browser.prompie_service_membership import execute_membership, plan_from_wire, SERVICES
                        from app.ports.types import PlatformList
                        if (not isinstance(command.target,PlatformList) or command.purpose is not Purpose.UPDATE
                                or tuple(command.expected_effects)!=("EXTERNAL_UPDATE",) or command.inputs or command.materials):
                            raise WritePlanRejected("approved_effect_mismatch")
                        service_plan=plan_from_wire(command.prompie_membership)
                        result=execute_membership(page,reference,service_plan,permit,command=command,settings=self.settings)
                        service_url=next(g["url"] for g in service_plan.before if g["label"]==service_plan.label) if service_plan.action=="INTRO" else SERVICES
                        effect=EffectState(result.status)
                        observed=() if effect is not EffectState.CONFIRMED else (
                            ObservedField("prompie_membership_result",FieldState.PRESENT,
                                {"groups":list(result.groups),"created_children":list(result.created_children),
                                 "removed_children":list(result.removed_children)},f"browser:{command.target.platform_id}:{command.claim_record_id}:membership"),)
                        return AttemptEvidence(effect,command.claim_record_id,
                            service_url if effect is EffectState.CONFIRMED else None,
                            command.expected_effects if effect is EffectState.CONFIRMED else (),observed,
                            None if effect is EffectState.CONFIRMED else "response_lost" if effect is EffectState.UNKNOWN else "precondition_failed",
                            None if effect is EffectState.CONFIRMED else WriteFailureStage.SAVE if effect is EffectState.UNKNOWN else WriteFailureStage.INPUT_ELEMENT_CHECK)
                    code=(resolve_approved_service(page,reference,command.prompie_service) if command.purpose is Purpose.CREATE
                          else resolve_curriculum_service(page,reference,command.target.url))
                    plan=compile_prompie_plan(command,reference,code)
                    return execute_prompie_page(page,plan,command,reference,self.settings,permit=permit,resolve_save=self.recovery_save_resolver) if self.recovery_save_resolver is not None else execute_prompie_page(page,plan,command,reference,self.settings,permit=permit)
                finally:
                    page.context.unroute("**/*",context_guard)
            try:
                with self._browser_context(self.open_context, command.account_id, profile.anchor,
                                     command.work_record_id, self.settings, profile.allowed_hosts) as context:
                    self._write_guard(context, profile.allowed_hosts)
                    return run_page(context.new_page())
            except (WritePlanRejected, OSError, ProfileStoreError, PlaywrightError, RuntimeError, ValueError):
                return AttemptEvidence(EffectState.UNKNOWN if permit["used"] else EffectState.NOT_REACHED, command.claim_record_id,
                    reason_code="response_lost" if permit["used"] else "platform_unreachable",
                    failure_stage=WriteFailureStage.SAVE if permit["used"] else WriteFailureStage.BROWSER_CREATION)
        from app.adapters.browser.board import ROUTES, compile_board_plan, execute_board_page
        if profile.origin in ROUTES:
            try:
                plan = compile_board_plan(command, reference, profile.origin)
            except WritePlanRejected as exc:
                return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                    reason_code=exc.reason if exc.reason in _SAFE_PLAN_REASONS else "reference_plan_rejected",
                    failure_stage=WriteFailureStage.BROWSER_CREATION)
            entered = False
            completed = None
            try:
                playa_editor = profile.origin == "https://hiphopplaya.com" and command.purpose is not Purpose.DELETE
                network_hosts = profile.allowed_hosts | ({_PLAYA_EDITOR_HOST} if playa_editor else set())
                with self._browser_context(self.open_context, command.account_id, profile.anchor,
                                     command.work_record_id, self.settings, frozenset(network_hosts)) as context:
                    self._write_guard(context, profile.allowed_hosts, playa_editor=playa_editor)
                    page = context.new_page()
                    entered = True
                    completed = execute_board_page(page, plan, command, reference, self.settings, resolve_save=self.recovery_save_resolver) if self.recovery_save_resolver is not None else execute_board_page(page, plan, command, reference, self.settings)
                    return completed
            except (OSError, ProfileStoreError, PlaywrightError, RuntimeError, ValueError) as exc:
                if isinstance(completed, AttemptEvidence):
                    logging.getLogger(__name__).warning("write context cleanup failed (%s)", type(exc).__name__)
                    return completed
                return AttemptEvidence(EffectState.UNKNOWN if entered else EffectState.NOT_REACHED,
                    command.claim_record_id, reason_code="response_lost" if entered else "platform_unreachable",
                    failure_stage=WriteFailureStage.UNKNOWN if entered else WriteFailureStage.BROWSER_CREATION)
        if profile.origin == "https://kmong.com" and command.purpose is Purpose.DELETE:
            return self._kmong_delete_temp(command, reference, profile)
        # A new listing and an existing listing share exactly the same detailed
        # edit executor. Only the creation prerequisite differs.
        if any("kmong_delta_guard" in row for row in command.inputs):
            try:
                from app.services.kmong_delta import TITLE
                normal_guard = self._normal_delta_guard(command)
                if (profile.origin != "https://kmong.com" or normal_guard is None
                        or reference.get("version") != command.reference_version):
                    raise WritePlanRejected("approved_input_invalid")
                if normal_guard.get("field") == TITLE:
                    from app.adapters.browser.write_plan import kmong_title_delta_supported
                    if not kmong_title_delta_supported(reference, normal_guard["after"]):
                        raise WritePlanRejected("approved_input_invalid")
                    return self._execute_kmong_title_delta(command, reference, profile, normal_guard)
            except WritePlanRejected:
                return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                    reason_code="approved_input_invalid", failure_stage=WriteFailureStage.BROWSER_CREATION)
        if profile.origin == "https://kmong.com":
            new_inputs = tuple(i for i in command.inputs if i.get("binding", {}).get("page_url") == "https://kmong.com/my-gigs/new")
            edit_inputs = tuple(i for i in command.inputs if i.get("binding", {}).get("page_url", "").startswith("https://kmong.com/my-gigs/edit/"))
            if command.purpose is Purpose.CREATE and new_inputs and edit_inputs:
                return self._create_then_edit(command, reference, profile, new_inputs, edit_inputs)
            if command.purpose is Purpose.UPDATE and new_inputs and edit_inputs:
                return self._update_full_form(command, reference, profile, new_inputs, edit_inputs)
        try:
            if any("kmong_price_guard" in i for i in command.inputs):
                if profile.origin != "https://kmong.com" or self._price_guard(command) is None:
                    raise WritePlanRejected("approved_input_invalid")
            edit_links = None
            if (
                command.purpose is Purpose.UPDATE
                and isinstance(command.target, LinkedDetail)
                and profile.origin == "https://kmong.com"
            ):
                retained = self._retained_kmong_editor if self._retain_kmong_create else None
                if retained is not None:
                    # A retained page exists solely after the initial create's
                    # independent owner-list identity check succeeded.
                    edit_links = [resolve_kmong_edit_url(command.target.url, [retained.url])]
                else:
                    edit_links = self._kmong_edit_links(command, reference, profile)
            plan = compile_write_plan(command, reference, own_list_links=edit_links)
            if plan.result_url is None:
                raise WritePlanRejected("reference_result_check_missing")
            readback_selectors = None
            kmong_list_readback = False
            if command.purpose.value == "CREATE":
                readback_selectors = create_readback_selectors(
                    reference, {item.field_id for item in plan.inputs}
                )
                kmong_list_readback = (
                    profile.origin == "https://kmong.com"
                    and profile.list_item_selector == _KMONG_LIST_ROW
                    and kmong_create_list_readback(reference, {item.field_id for item in plan.inputs})
                )
                if readback_selectors is None and not kmong_list_readback:
                    raise WritePlanRejected("reference_result_readback_missing")
            if plan.saved_selector:
                edit_readback = _edit_readback_contract(reference, profile, plan)
                if edit_readback is None:
                    raise WritePlanRejected("reference_result_readback_missing")
                if any(item.kind == "file[]" for item in plan.inputs) and self.load_file is None:
                    raise WritePlanRejected("approved_file_loader_unavailable")
            if any(
                row.selector.startswith("dialog=") for row in plan.inputs
            ) or plan.effect_selector.startswith("dialog="):
                raise WritePlanRejected("reference_dialog_path_unresolved")
            if not profile.owns_url(plan.page_url) or not profile.owns_url(
                plan.result_url
            ):
                raise WritePlanRejected("reference_url_outside_platform")
        except WritePlanRejected as exc:
            return AttemptEvidence(
                EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code=exc.reason if exc.reason in _SAFE_PLAN_REASONS else "reference_plan_rejected",
                failure_stage=WriteFailureStage.BROWSER_CREATION,
            )
        except (OSError, ProfileStoreError, PlaywrightError, RuntimeError, ValueError):
            return AttemptEvidence(
                EffectState.NOT_REACHED, command.claim_record_id,
                reason_code="platform_unreachable",
                failure_stage=WriteFailureStage.BROWSER_CREATION,
            )

        effect_sent = False
        created_url = None
        failure_stage = WriteFailureStage.BROWSER_CREATION
        try:
            with self._browser_context(
                self.open_context,
                command.account_id,
                profile.anchor,
                command.work_record_id,
                self.settings,
                profile.allowed_hosts,
            ) as context:
                failure_stage = WriteFailureStage.PAGE_ACCESS
                self._write_guard(context, profile.allowed_hosts)
                retained = self._retained_kmong_editor if self._retain_kmong_create and plan.saved_selector and profile.origin == "https://kmong.com" else None
                if retained is not None:
                    if retained.context is not context or retained.is_closed() or resolve_kmong_edit_url(command.target.url, [retained.url]) != plan.page_url:
                        return AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,reason_code="page_unavailable",failure_stage=WriteFailureStage.PAGE_ACCESS)
                    page = retained
                    reason = None
                    logging.getLogger(__name__).info("Kmong continued verified initial editor work=%s",command.work_record_id)
                else:
                    page = context.new_page()
                    response = page.goto(plan.page_url, wait_until="domcontentloaded")
                    reason = page_access_failure(response.status if response is not None else None,
                                                 exact_page=page.url == plan.page_url)
                # An HTTP error page is not evidence of changed form structure.
                # Stop before inspecting or operating any controls on that page.
                if reason is not None:
                    return AttemptEvidence(
                        EffectState.NOT_REACHED,
                        command.claim_record_id,
                        reason_code=reason,
                        failure_stage=WriteFailureStage.PAGE_ACCESS,
                    )

                self._preview(page, "page_loaded")
                failure_stage = WriteFailureStage.INPUT_ELEMENT_CHECK
                # Only the captured first CREATE page may use a runtime rebound
                # save control; later composite edit pages use normal Reference.
                rebound = self.recovery_save_resolver if kmong_list_readback and self.recovery_save_resolver is not None else None
                effect = rebound(page,plan.effect_selector) if rebound else page.locator(plan.effect_selector)
                if (
                    effect.count() != 1
                    or not effect.is_visible()
                ):
                    return AttemptEvidence(
                        EffectState.NOT_REACHED,
                        command.claim_record_id,
                        reason_code="structure_changed",
                        failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK,
                    )
                if plan.saved_selector and profile.origin == "https://kmong.com":
                    if not _open_kmong_edit_sections(page, reference, plan, self.settings.settle_timeout_ms):
                        self._preview(page, "edit_sections_unavailable")
                        return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                                               url=command.target.url, reason_code="structure_changed",
                                               failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
                    if not (_kmong_timetable_count_matches(page, plan, exact=False) and _kmong_location_rows_match(page, plan, exact=False)):
                        return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                                               url=command.target.url, reason_code="precondition_failed",
                                               failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
                    self._preview(page, "edit_sections_ready")
                price_guard=self._price_guard(command)
                if price_guard is not None and not self._price_form_matches(page,command,reference,price_guard,after=False):
                    return AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,url=command.target.url,
                        reason_code="precondition_failed",failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
                normal_guard = self._normal_delta_guard(command)
                if normal_guard is not None and not self._normal_delta_matches(page, reference, normal_guard, after=False):
                    return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, url=command.target.url,
                        reason_code="precondition_failed", failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
                fields = []
                uploaded_names = {}
                kmong_prewrite_difference = (
                    plan.saved_selector and profile.origin == "https://kmong.com"
                    and isinstance(command.target, LinkedDetail) and not title_change
                    and _kmong_observed_change(page, command, plan, edit_readback)
                )

                def load_approved_file(url):
                    payload = _pinned_file_payload(command, url, self.load_file)
                    if profile.origin != "https://kmong.com":
                        uploaded_names[url] = payload["name"]
                    return payload

                kmong_initial_create = (
                    command.purpose is Purpose.CREATE and plan.page_url == "https://kmong.com/my-gigs/new"
                    and {item.field_id for item in plan.inputs} == set(_KMONG_CREATE_FIELDS)
                )
                # A category choice can cause React to rerender the initial form.
                # Write title last, after dependent category controls have settled.
                ordered_inputs = (
                    tuple(item for item in plan.inputs if item.field_id != "KMONG-P07-F01")
                    + tuple(item for item in plan.inputs if item.field_id == "KMONG-P07-F01")
                    if kmong_initial_create else plan.inputs
                )
                for item in ordered_inputs:
                    failure_stage = WriteFailureStage.INPUT_ELEMENT_CHECK
                    self._preview(page, "before_" + item.field_id)
                    locator = page.locator(item.selector)
                    try:
                        # Dependent forms may reveal the next control only after a
                        # prior approved choice. Wait for each exact binding in the
                        # pinned W01 order instead of requiring all controls up front.
                        if item.kind == "string[]":
                            locator = locator.first
                        if item.add_selector is None:
                            locator.wait_for(
                                state="attached" if item.kind == "file[]" or item.field_id in _KMONG_TIMETABLE_FIELDS else "visible",
                                timeout=self.settings.settle_timeout_ms,
                            )
                    except PlaywrightError:
                        logging.getLogger(__name__).warning(
                            "Approved field control unavailable work=%s claim=%s stage=input_element_check field=%s",
                            command.work_record_id, command.claim_record_id, item.field_id,
                        )
                        return AttemptEvidence(
                            EffectState.UNKNOWN if effect_sent else EffectState.NOT_REACHED,
                            command.claim_record_id,
                            reason_code="response_lost" if effect_sent else "structure_changed",
                            failure_stage=failure_stage,
                        )
                    if item.kind == "file[]" or plan.saved_selector:
                        # Existing edit forms can autosave and uploads may start before the final click.
                        effect_sent = True
                    failure_stage = WriteFailureStage.INPUT
                    if item.kind == "file[]" and plan.saved_selector and profile.origin == "https://kmong.com":
                        input_ok = _upload_kmong_gallery(
                            page, item, edit_readback[1][item.field_id],
                            load_approved_file if self.load_file else None, uploaded_names,
                            self.settings.navigation_timeout_ms, reference,
                        )
                        self._preview(page, "after_" + item.field_id)
                    else:
                        input_ok = _apply_input(page, item, load_approved_file if self.load_file else None)
                    if not input_ok:
                        self._preview(page, "input_unconfirmed_" + item.field_id)
                        logging.getLogger(__name__).warning(
                            "Approved field input unconfirmed work=%s claim=%s stage=input field=%s kind=%s",
                            command.work_record_id, command.claim_record_id, item.field_id, item.kind
                        )
                        return AttemptEvidence(
                            EffectState.UNKNOWN if effect_sent else EffectState.NOT_REACHED,
                            command.claim_record_id,
                            reason_code=("input_unavailable" if item.field_id in _KMONG_TIMETABLE_FIELDS
                                         else "response_lost") if effect_sent else "structure_changed",
                            failure_stage=failure_stage,
                        )
                    if item.field_id in _KMONG_TIMETABLE_FIELDS:
                        self._preview(page, "after_" + item.field_id)

                failure_stage = WriteFailureStage.SAVE
                if kmong_initial_create and not _settle_kmong_create(page, plan.inputs, self.settings.settle_timeout_ms):
                    self._preview(page, "create_inputs_unconfirmed")
                    return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id,
                                           reason_code="precondition_failed", failure_stage=WriteFailureStage.INPUT)
                if plan.saved_selector and isinstance(command.target, LinkedDetail):
                    # Do not equate the last input action with a ready form:
                    # later dependent fields may reset prior values. Recheck
                    # the complete approved projection, without sending another input.
                    if not _wait_edit_fields(page, command, plan, edit_readback, uploaded_names,
                                             self.settings.navigation_timeout_ms if edit_readback[1] else self.settings.settle_timeout_ms,
                                             phase="pre_save"):
                        self._preview(page, "edit_inputs_unconfirmed")
                        return AttemptEvidence(EffectState.UNKNOWN if effect_sent else EffectState.NOT_REACHED,
                                               command.claim_record_id, url=command.target.url,
                                               reason_code="input_unavailable",
                                               failure_stage=WriteFailureStage.INPUT)
                if normal_guard is not None and normal_guard.get("version") in (2,3):
                    from app.services.kmong_delta import OFFLINE_REGION
                    if (normal_guard["version"]==3 or OFFLINE_REGION in normal_guard["after"]) and not self._normal_delta_matches(page,reference,normal_guard,after=True):
                        self._preview(page,"dependent_region_context_unconfirmed")
                        return AttemptEvidence(EffectState.UNKNOWN if effect_sent else EffectState.NOT_REACHED,
                                               command.claim_record_id,url=command.target.url,reason_code="input_unavailable",
                                               failure_stage=WriteFailureStage.INPUT)
                self._preview(page, "before_save")
                if rebound is not None:
                    effect = rebound(page,plan.effect_selector)
                if not effect.is_enabled():
                    return AttemptEvidence(
                        EffectState.UNKNOWN if effect_sent else EffectState.NOT_REACHED,
                        command.claim_record_id,
                        reason_code="response_lost" if effect_sent else "structure_changed",
                        failure_stage=failure_stage,
                    )

                if plan.saved_selector and isinstance(command.target, LinkedDetail):
                    saved = page.locator(plan.saved_selector)
                    if saved.count() and saved.first.is_visible():
                        return AttemptEvidence(
                            EffectState.UNKNOWN if effect_sent else EffectState.NOT_REACHED,
                            command.claim_record_id,
                            reason_code="response_lost" if effect_sent else "structure_changed",
                            failure_stage=WriteFailureStage.SAVE,
                        )
                    effect_sent = True
                    if title_change:
                        if not self._save_kmong_changed_title(page,command,reference,*title_change):
                            return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,url=command.target.url,reason_code="response_lost",failure_stage=WriteFailureStage.SAVE)
                    else:
                        uncertain = self._save_edit_once(
                            context, effect, saved, command, profile, reference,
                            plan, edit_readback, uploaded_names, kmong_prewrite_difference,
                        )
                        if uncertain is not None:
                            return uncertain
                    if price_guard is not None or normal_guard is not None:
                        if not self._kmong_independent_readback(context,command,profile,reference,plan,edit_readback,uploaded_names):
                            return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,url=command.target.url,
                                reason_code="response_lost",failure_stage=WriteFailureStage.SAVE)
                        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,url=command.target.url,
                            effects=tuple(command.expected_effects),observed=tuple(
                                ObservedField(row["field_id"],FieldState.PRESENT,row["value"],
                                    f"browser:{command.target.platform_id}:{command.claim_record_id}:reload:{row['field_id']}")
                                for row in command.inputs))
                    response = page.goto(plan.page_url, wait_until="domcontentloaded")
                    if (
                        response is None or response.status != 200 or page.url != plan.page_url
                        or not _open_kmong_edit_sections(page, reference, plan, self.settings.settle_timeout_ms)
                        or not _wait_edit_fields(page, command, plan, edit_readback, uploaded_names,
                                                   self.settings.navigation_timeout_ms if edit_readback[1] else self.settings.settle_timeout_ms,
                                                   phase="receipt_reload")
                    ):
                        return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id,
                                           url=command.target.url, reason_code="response_lost",
                                           failure_stage=WriteFailureStage.SAVE)
                    return AttemptEvidence(
                        EffectState.CONFIRMED, command.claim_record_id, url=command.target.url,
                        effects=tuple(command.expected_effects),
                        observed=tuple(
                            ObservedField(row["field_id"], FieldState.PRESENT, row["value"],
                                          f"browser:{command.target.platform_id}:{command.claim_record_id}:reload:{row['field_id']}")
                            for row in command.inputs
                        ),
                    )

                try:
                    with page.expect_navigation(
                        wait_until="domcontentloaded",
                        timeout=self.settings.navigation_timeout_ms,
                    ):
                        effect.click()
                    effect_sent = True
                    self._preview(page, "after_save_navigation")
                except PlaywrightError:
                    self._preview(page, "save_navigation_failed")
                    effect_sent = True  # click may have reached the platform before the response was lost
                    # A SPA may navigate without emitting the expected document event.
                    # Continue only if the exact reference result URL was observed;
                    # downstream ID/category/owner-list readback still must pass.
                    matched = kmong_initial_create and _template_matches(plan.result_url, page.url)
                    logging.getLogger(__name__).info("native save navigation event missing; reference result URL matched=%s", matched)
                    if not matched:
                        return AttemptEvidence(
                            EffectState.UNKNOWN,
                            command.claim_record_id,
                            reason_code="response_lost",
                            failure_stage=WriteFailureStage.SAVE,
                        )
                if not _template_matches(plan.result_url, page.url):
                    return AttemptEvidence(
                        EffectState.UNKNOWN,
                        command.claim_record_id,
                        reason_code="response_lost",
                        failure_stage=WriteFailureStage.SAVE,
                    )

                # A CREATE result must expose every approved field on the newly created edit
                # page. The selectors are explicit Reference data; never infer a readback.
                if command.purpose.value == "CREATE" and isinstance(
                    command.target, CreateTarget
                ):
                    title_inputs = [
                        item for item in plan.inputs if item.destination == "title"
                    ]
                    if (
                        len(title_inputs) != 1
                        or not profile.list_path
                        or not profile.item_url_template
                    ):
                        return AttemptEvidence(
                            EffectState.UNKNOWN,
                            command.claim_record_id,
                            url=page.url,
                            reason_code="response_lost",
                            failure_stage=WriteFailureStage.SAVE,
                        )
                    id_match = re.search(r"/edit/(\d+)(?:[/?#]|$)", page.url)
                    if id_match is None:
                        return AttemptEvidence(
                            EffectState.UNKNOWN,
                            command.claim_record_id,
                            url=page.url,
                            reason_code="response_lost",
                            failure_stage=WriteFailureStage.SAVE,
                        )
                    result_page_url = page.url
                    created_url = profile.item_url_template.replace("{gigId}", id_match.group(1))
                    self._preview(page, "created_draft")
                    # Kmong creation is verified against its persisted own-list,
                    # so do not reload the just-opened edit page only to discard it.
                    # Other explicit edit-page readbacks still reload as required.
                    if readback_selectors is not None:
                        response = page.goto(result_page_url, wait_until="domcontentloaded")
                        if response is not None and response.status >= 400:
                            return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id,
                                                   url=created_url, reason_code="response_lost",
                                                   failure_stage=WriteFailureStage.SAVE)
                    for item in plan.inputs if readback_selectors is not None else ():
                        selector = readback_selectors[item.field_id]
                        observed_value = _value(page.locator(selector))
                        if observed_value is None:
                            return AttemptEvidence(
                                EffectState.UNKNOWN,
                                command.claim_record_id,
                                url=page.url,
                                reason_code="response_lost",
                                failure_stage=WriteFailureStage.SAVE,
                            )
                        fields.append(
                            ObservedField(
                                item.field_id,
                                FieldState.PRESENT,
                                observed_value,
                                f"browser:{command.target.platform_id}:{command.claim_record_id}:result:{item.field_id}",
                            )
                        )
                    created_url = profile.item_url_template.replace(
                        "{gigId}", id_match.group(1)
                    )
                    editor = None
                    if self._retain_kmong_create and readback_selectors is None and kmong_list_readback:
                        # Validate the observed editor URL, then use separate page
                        # for list verification without destroying this draft view.
                        resolve_kmong_edit_url(created_url, [result_page_url])
                        editor = page
                        page = context.new_page()
                    page.goto(
                        profile.url(profile.list_path), wait_until="domcontentloaded"
                    )
                    # DOMContentLoaded is not proof that the SPA has rendered
                    # the new row, title and categories. Wait only on readback.
                    deadline = time.monotonic() + self.settings.settle_timeout_ms / 1000
                    by_id = {item.field_id: item for item in plan.inputs}
                    category_ids = tuple(field for field in _KMONG_CREATE_FIELDS if field != title_inputs[0].field_id)
                    needs_categories = readback_selectors is None and kmong_list_readback
                    while True:
                        row = _own_list_row(page, profile, created_url, id_match.group(1))
                        title = _value(row.locator(profile.item_title_selector)) if row else None
                        categories = (_read_kmong_categories(row, [str(by_id[field].value) for field in category_ids])
                                      if needs_categories and row and title == title_inputs[0].value else None)
                        if title == title_inputs[0].value and (not needs_categories or categories is not None):
                            break
                        if time.monotonic() >= deadline:
                            break
                        page.wait_for_timeout(100)
                    if title != title_inputs[0].value:
                        return AttemptEvidence(
                            EffectState.UNKNOWN,
                            command.claim_record_id,
                            url=created_url,
                            reason_code="response_lost",
                            failure_stage=WriteFailureStage.SAVE,
                        )
                    if readback_selectors is None and kmong_list_readback:
                        if categories is None:
                            return AttemptEvidence(
                                EffectState.UNKNOWN, command.claim_record_id,
                                url=created_url, reason_code="response_lost",
                                failure_stage=WriteFailureStage.SAVE,
                            )
                        fields.extend(
                            ObservedField(
                                field, FieldState.PRESENT, value,
                                f"browser:{command.target.platform_id}:{command.claim_record_id}:own-list:{id_match.group(1)}:{field}",
                            )
                            for field, value in zip((title_inputs[0].field_id, *category_ids),
                                                    (title, *categories), strict=True)
                        )
                    if editor is not None:
                        self._retained_kmong_editor = editor
                    return AttemptEvidence(
                        EffectState.CONFIRMED,
                        command.claim_record_id,
                        url=created_url,
                        effects=tuple(command.expected_effects),
                        observed=tuple(fields),
                    )

                return AttemptEvidence(
                    EffectState.UNKNOWN,
                    command.claim_record_id,
                    url=page.url,
                    reason_code="response_lost",
                    failure_stage=WriteFailureStage.SAVE,
                )
        except (OSError, ProfileStoreError, PlaywrightError, RuntimeError, ValueError):
            reason = "response_lost" if effect_sent else "platform_unreachable"
            return AttemptEvidence(
                EffectState.UNKNOWN if effect_sent else EffectState.NOT_REACHED,
                command.claim_record_id,
                url=created_url,
                reason_code=reason,
                failure_stage=failure_stage,
            )
