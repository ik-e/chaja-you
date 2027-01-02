"""Candidate single-record native Soomgo education update.

Only the exact own profile, existing ordered collection, and completed academic
record may be updated. Nothing is submitted directly; the actual native UI
must issue the exact one approved request, including the full unchanged
collection. A missing readback after sending is UNKNOWN.
"""
from __future__ import annotations

import logging
import re
import time
from urllib.parse import urlsplit
from playwright.sync_api import Error as PlaywrightError

from app.adapters.browser.soomgo_education_read_candidate import (
    EDUCATION_EDITOR, PROFILE_ENDPOINT, education_read_reference,
    observe_native_education,
)
from app.services.lesson.soomgo_education_candidate import (
    EDUCATION_RECORDS_FIELD, native_education_projection, single_education_delta,
    identify_native_education_update, native_postread_matches, native_update_matches,
)
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, WriteFailureStage
from app.ports.types import LinkedDetail, Purpose
from app.adapters.browser.write_plan import WritePlanRejected

LOG = logging.getLogger(__name__)
PUBLIC_READBACK_DELAY_SECONDS = 2

SAVE = 'role=button[name="저장하기"]'
MODAL_SAVE = 'css=button[form="education-post-form"][type="submit"]'
SELECTS = 'css=#education-post-form select'
SCHOOL = 'css=input[name="school"]'
MAJOR = 'css=input[name="major"]'
BINDING = {"page_url": EDUCATION_EDITOR, "locator": SAVE, "locator_kind": "fixed"}
VALUE_TYPE = "object[]"


def education_write_reference(reference):
    if not education_read_reference(reference):
        return False

    def has(selector, action, *, effect=False):
        actions = [a for p in reference.get("pages", []) if p.get("page_url") == EDUCATION_EDITOR
                   for i in p.get("items", []) if i.get("locator", {}).get("fixed") == selector
                   for a in i.get("actions", []) if a.get("type") == action
                   and (not effect or a.get("effect", {}).get("operation") == "UPDATE")]
        return len(actions) == 1

    return all((has(SCHOOL, "INPUT"), has(MAJOR, "INPUT"), has(SELECTS, "READ"),
                has(MODAL_SAVE, "CLICK"), has(SAVE, "CLICK", effect=True)))


def compile_education_update(command, reference):
    reject = lambda: WritePlanRejected("reference_plan_rejected")
    if (not education_write_reference(reference) or command.reference_version != 7
            or command.purpose is not Purpose.UPDATE or not isinstance(command.target, LinkedDetail)
            or not re.fullmatch(r"https://soomgo\.com/profile/users/[1-9][0-9]*(?:\?from=my_info_preview)?", command.target.url)
            or tuple(command.expected_effects) != ("EXTERNAL_UPDATE",) or command.materials
            or len(command.inputs) != 1):
        raise reject()
    row = command.inputs[0]
    if (row.get("field_id") != EDUCATION_RECORDS_FIELD or row.get("binding") != BINDING
            or row.get("value_type") != VALUE_TYPE or row.get("status") != "READY"
            or row.get("when_runtime_checks")):
        raise reject()
    try:
        index, old, new = single_education_delta(row.get("expected_previous"), row.get("value"))
    except ValueError:
        raise reject() from None
    # Only a completed-to-completed record is proven by the current public
    # readback parser. Other statuses remain unverified, not silently coerced.
    if old.ongoing or new.ongoing:
        raise reject()
    return index, old, new


def _row_text(fact):
    def date(month):
        y, m = month.split("-")
        return f"{int(y)}년 {int(m)}월"
    return " ".join(x for x in (fact.school, f"{date(fact.start_month)} - {date(fact.end_month)}", fact.major) if x)


def _one_visible(locator):
    matches = [node for node in locator.all() if node.is_visible()]
    if len(matches) != 1:
        raise ValueError("education control not unique")
    return matches[0]


def _verified_row_button(page, fact):
    # Native row text is separate from the icon-only delete button. Match
    # exact displayed school/period/major; never use only a title or row index.
    matches = [node for node in page.get_by_role("button").all() if node.is_visible()
               and " ".join(node.inner_text().split()) == _row_text(fact)]
    if len(matches) != 1:
        raise ValueError("education editor identity not unique")
    return matches[0]


def _form_facts(page, prior):
    form = page.locator("#education-post-form")
    form.wait_for(state="visible", timeout=15000)
    if form.count() != 1:
        raise ValueError("education form not unique")
    school = _one_visible(form.locator('input[name="school"]'))
    major = _one_visible(form.locator('input[name="major"]'))
    selects = [x for x in form.locator("select").all() if x.is_visible()]
    check = _one_visible(form.get_by_role("checkbox", name="현재 재학 중", exact=True))
    if len(selects) != 4 or check.is_checked():
        raise ValueError("education period editor unconfirmed")

    def observed_month(a, b):
        year, month = a.input_value(), b.input_value()
        if not year.isdigit() or not month.isdigit():
            raise ValueError("education months unconfirmed")
        return f"{int(year):04}-{int(month):02}"

    if (school.input_value() != prior.school or major.input_value() != prior.major
            or observed_month(*selects[:2]) != prior.start_month
            or observed_month(*selects[2:]) != prior.end_month):
        raise ValueError("education editor differs from native prior")
    return school, major, selects


def _stage_edit(page, prior, desired):
    _verified_row_button(page, prior).click()
    school, major, selects = _form_facts(page, prior)
    # Proof never touched. Current GET proof URL remains in expected full body.
    if prior.school != desired.school:
        school.fill(desired.school)
    if prior.major != desired.major:
        major.fill(desired.major)
    # Start/end dates use actual option values, not guessed hidden controls.
    sy, sm = desired.start_month.split("-")
    ey, em = desired.end_month.split("-")
    for i, value in enumerate((sy, sm, ey, em)):
        str_value = str(int(value))
        if int(selects[i].input_value()) != int(str_value):
            selects[i].select_option(value=str_value)
    _form_facts(page, desired)
    _one_visible(page.locator('button[form="education-post-form"][type="submit"]')).click()
    page.locator("#education-post-form").wait_for(state="hidden", timeout=15000)
    _verified_row_button(page, desired)


def execute_education_update(page, command, reference):
    from app.adapters.browser.soomgo_services import read_own_soomgo_profile_form

    index, prior, desired = compile_education_update(command, reference)
    item = command.inputs[0]
    target = command.target.url
    user_id = re.search(r"/users/([0-9]+)", target).group(1)
    endpoint = PROFILE_ENDPOINT.format(user_id=user_id)
    armed = False
    sent = False
    blocked = False
    expected = None

    def guard(route):
        nonlocal sent, blocked
        req = route.request
        if req.method in ("GET", "HEAD", "OPTIONS"):
            route.fallback()
            return
        try:
            if (armed and not sent and req.url == endpoint and req.method == "PUT"
                    and req.frame.page == page and req.frame == page.main_frame
                    and native_update_matches(req.post_data_json, expected)):
                sent = True
                route.fallback()
                return
            if req.url == endpoint:
                blocked = True
        except (PlaywrightError, ValueError, TypeError):
            blocked = True
        route.abort()

    def stop(reason, stage=WriteFailureStage.INPUT):
        return AttemptEvidence(EffectState.UNKNOWN if sent else EffectState.NOT_REACHED,
            command.claim_record_id, reason_code=reason,
            failure_stage=WriteFailureStage.SAVE if sent else stage)

    page.context.route("**/*", guard)
    try:
        before = read_own_soomgo_profile_form(page, reference, target)
        if before is None or before.get(EDUCATION_RECORDS_FIELD) != item["expected_previous"]:
            return stop("precondition_failed", WriteFailureStage.PAGE_ACCESS)
        native = observe_native_education(page, reference, target)
        if native is None:
            return stop("structure_changed", WriteFailureStage.PAGE_ACCESS)
        expected = identify_native_education_update(native, item["expected_previous"], item["value"])
        _stage_edit(page, prior, desired)
        if blocked:
            return stop("structure_changed")
        armed = True
        try:
            with page.expect_response(lambda res: res.url == endpoint and res.request.method == "PUT",
                                      timeout=15000) as pending:
                _one_visible(page.get_by_role("button", name="저장하기", exact=True)).click()
            response = pending.value
        finally:
            armed = False
        if not sent or blocked or not 200 <= response.status < 300:
            LOG.info("soomgo_education_postwrite phase=save_http confirmed=false")
            return stop("save_unconfirmed")
        # The native GET may change IDs or proof references; this is UNKNOWN.
        native_after = observe_native_education(page, reference, target)
        if not native_postread_matches(native_after, expected):
            LOG.info("soomgo_education_postwrite phase=native_collection confirmed=false")
            return stop("save_unconfirmed")
        LOG.info("soomgo_education_postwrite phase=native_collection confirmed=true")
        desired_form = {**before, EDUCATION_RECORDS_FIELD: item["value"]}
        verified = read_own_soomgo_profile_form(page, reference, target)
        # A successful exact native collection read can precede public projection
        # convergence. Only one fresh read is allowed; the PUT remains disarmed.
        # An observed unrelated difference is not a transient education mismatch.
        if verified is None or verified == before:
            LOG.info("soomgo_education_postwrite phase=public_readback confirmed=false fresh_read=true")
            time.sleep(PUBLIC_READBACK_DELAY_SECONDS)
            verified = read_own_soomgo_profile_form(page, reference, target)
        if verified != desired_form:
            LOG.info("soomgo_education_postwrite phase=public_readback confirmed=false")
            return stop("save_unconfirmed")
        LOG.info("soomgo_education_postwrite phase=public_readback confirmed=true")
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, target,
            ("EXTERNAL_UPDATE",), (ObservedField(EDUCATION_RECORDS_FIELD, FieldState.PRESENT,
                verified[EDUCATION_RECORDS_FIELD], "soomgo:own-public-profile"),))
    except (PlaywrightError, RuntimeError, ValueError, TypeError, OSError):
        return stop("save_unconfirmed" if sent else "structure_changed")
    finally:
        page.context.unroute("**/*", guard)
