"""Candidate exact native education read, gated by an observed Reference generation.

No private endpoint is called directly: the authenticated education page issues
the GET. Only the validated business projection leaves this function.
"""
from urllib.parse import urlsplit

from playwright.sync_api import Error as PlaywrightError

from app.services.lesson.soomgo_education_candidate import (
    EDUCATION_RECORDS_FIELD, native_education_projection,
    public_completed_education, education_to_credential,
)

EDUCATION_EDITOR = "https://soomgo.com/profile/education"
EDUCATION_PUBLIC = "https://soomgo.com/profile/users/{id}?from=my_info_preview"
PUBLIC_LIST = "#about .profile-education .education-list-item"
PUBLIC_DATE = "#about .profile-education .education-list-item .date-info"
PROFILE_ENDPOINT = "https://api.soomgo.com/v2/user/{user_id}/profile?role=provider"


def education_read_reference(reference):
    """Only the explicit new observed bindings, never infer support from V6."""
    if not isinstance(reference, dict) or reference.get("version") != 7:
        return False
    return all(any(
        p.get("page_url") == url and any(
            i.get("locator", {}).get("fixed") == selector and any(
                a.get("type") == "READ" for a in i.get("actions", []))
            for i in p.get("items", []))
        for p in reference.get("pages", []))
        for url, selector in (
            (EDUCATION_PUBLIC, "css=" + PUBLIC_LIST),
            (EDUCATION_PUBLIC, "css=" + PUBLIC_DATE),
            (EDUCATION_EDITOR, 'role=heading[name="학력"]'),
        ))


def public_education_projection(page):
    """Completed periods only, from the exact observed public row structure."""
    rows = page.locator(PUBLIC_LIST).all()
    if len(rows) > 10:
        raise ValueError("education public count invalid")
    result = []
    for row in rows:
        if not row.is_visible():
            raise ValueError("education public item not visible")
        school = row.locator(".contents h3")
        major = row.locator(".contents .description")
        dates = row.locator(".contents .date-info")
        if school.count() != 1 or dates.count() != 1 or major.count() > 1:
            raise ValueError("education public structure changed")
        if not school.is_visible() or not dates.is_visible() or major.count() and not major.is_visible():
            raise ValueError("education public data unavailable")
        fact = public_completed_education(
            school.inner_text().strip(), major.inner_text().strip() if major.count() else "",
            dates.inner_text().strip(),
        )
        result.append(education_to_credential(fact))
    return result


def observe_native_education(page, reference, target_url):
    """Observe the native GET on education-page navigation; transient only.

    The caller must first prove the exact own-profile target. This function is
    not a direct request adapter and cannot emit a write.
    """
    import re

    if not education_read_reference(reference):
        return None
    match = re.fullmatch(r"https://soomgo\.com/profile/users/([1-9][0-9]*)(?:\?from=my_info_preview)?", target_url)
    if not match:
        return None
    endpoint = PROFILE_ENDPOINT.format(user_id=match.group(1))
    try:
        with page.expect_response(
            lambda response: response.url == endpoint and response.request.method == "GET"
            and response.request.frame == page.main_frame,
            timeout=15000,
        ) as pending:
            loaded = page.goto(EDUCATION_EDITOR, wait_until="domcontentloaded", timeout=30000)
            if loaded is None or loaded.status != 200 or page.url != EDUCATION_EDITOR:
                return None
            heading = page.get_by_role("heading", name="학력", exact=True)
            heading.wait_for(state="visible", timeout=15000)
            if heading.count() != 1:
                return None
        response = pending.value
        if response.status != 200:
            return None
        body = response.json()
        if not isinstance(body, dict) or type(body.get("code")) is not int or body["code"] != 0:
            return None
        row = body.get("response")
        if not isinstance(row, dict) or row.get("role") != "provider":
            return None
        from app.services.lesson.soomgo_education_candidate import native_existing_rows
        education = row.get("education")
        native_existing_rows(education)
        return education
    except (PlaywrightError, ValueError, TypeError):
        return None


def read_own_education_projection(page, reference, target_url, *, public_projection):
    """Prove current private collection against an independent public detail.

    Caller must have already independently verified the exact own profile URL.
    Reference and exact expected GET are required. No raw record is returned.
    """
    if urlsplit(page.url).path != urlsplit(target_url).path:
        return None
    education = observe_native_education(page, reference, target_url)
    if education is None:
        return None
    private = native_education_projection(education)
    # A missing public row is not evidence of deletion. Ongoing public display
    # remains on hold until observed.
    return private if private == public_projection else None
