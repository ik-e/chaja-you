"""Observed Soomgo quote-template contract (not the public provider profile).

Observe authenticated native UI responses and guard exactly approved native
UI CRUD. Never initiate private endpoint requests directly. Activation is
separate and default-off in the local quote validation support policy.
"""
from dataclasses import dataclass
from typing import Callable, Literal


LIST_PAGE = "https://soomgo.com/mypage/quote-template"
OBSERVED_LIST = "https://api.soomgo.com/v2/quote/bookmarks"


@dataclass(frozen=True)
class QuoteIdentity:
    provider_id: int
    bookmark_id: int


@dataclass(frozen=True)
class QuoteFacts:
    identity: QuoteIdentity
    title: str
    description: str
    amount: int
    native_unit: str
    price_time_unit: Literal["TOTAL", "PER_HOUR"] | None
    attachment_count: int | None


def _positive_int(value):
    if type(value) is not int or value <= 0:
        raise ValueError("missing or invalid stable quote identity")
    return value


def quote_identity(row):
    if not isinstance(row, dict):
        raise ValueError("invalid quote row")
    return QuoteIdentity(_positive_int(row.get("providerId")),
                         _positive_int(row.get("quoteBookmarkId")))


def quote_owner_index(payload, *, provider_id):
    """Index only the current user's authenticated list, not editable titles."""
    _positive_int(provider_id)
    if not isinstance(payload, dict) or type(payload.get("code")) is not int or payload["code"] != 0:
        raise ValueError("unsuccessful quote list response")
    rows = payload.get("response")
    if not isinstance(rows, list):
        raise ValueError("invalid quote list response")
    result = {}
    for row in rows:
        identity = quote_identity(row)
        if identity.provider_id != provider_id or identity in result:
            raise ValueError("foreign or duplicate quote identity")
        result[identity] = row
    return result


class QuoteDetailInvalid(ValueError):
    """Static reason codes only; no provider data in diagnostics."""
    def __init__(self, reason):
        self.reason=reason
        super().__init__("quote detail identity mismatch" if reason=="detail_identity" else reason)


@dataclass(frozen=True)
class QuoteAttachmentWitness:
    identity: QuoteIdentity
    count: int


def _quote_detail_core(payload, *, expected_identity, owner_index):
    """Preserve exact identity and typed text/pricing; never infer unknown files."""
    if expected_identity not in owner_index:
        raise QuoteDetailInvalid("detail_owner_index")
    if not isinstance(payload,dict) or type(payload.get("code")) is not int or payload["code"]!=0:
        raise QuoteDetailInvalid("detail_envelope")
    row=payload.get("response")
    try:
        identity=quote_identity(row)
    except ValueError:
        raise QuoteDetailInvalid("detail_identity") from None
    if identity!=expected_identity:
        raise QuoteDetailInvalid("detail_identity")
    title,description,amount,unit,files=(row.get(k) for k in ("title","description","cost","unit","files"))
    if not isinstance(title,str) or not title.strip():
        raise QuoteDetailInvalid("detail_title")
    if not isinstance(description,str):
        raise QuoteDetailInvalid("detail_description")
    if type(amount) is not int or not 0<=amount<=9007199254740991:
        raise QuoteDetailInvalid("detail_amount")
    if not isinstance(unit,str) or not unit:
        raise QuoteDetailInvalid("detail_unit")
    if files is not None and not isinstance(files,list):
        raise QuoteDetailInvalid("detail_attachment_shape")
    if isinstance(files,list) and len(files)>10:
        raise QuoteDetailInvalid("detail_attachment_count")
    return QuoteFacts(identity,title,description,amount,unit,
                      {"F":"TOTAL","H":"PER_HOUR"}.get(unit),
                      len(files) if isinstance(files,list) else None)


def confirmed_quote_detail(payload, *, expected_identity, owner_index, attachment_witness=None):
    """Require an owner-bound detail and a positively observed attachment count.

    A missing/null native files field is NOT an empty list. Only an independently
    matched native editor counter can supplement its unknown count.
    """
    from dataclasses import replace
    facts=_quote_detail_core(payload,expected_identity=expected_identity,owner_index=owner_index)
    if attachment_witness is not None:
        if (not isinstance(attachment_witness,QuoteAttachmentWitness)
                or attachment_witness.identity!=expected_identity
                or type(attachment_witness.count) is not int or not 0<=attachment_witness.count<=10
                or (facts.attachment_count is not None and facts.attachment_count!=attachment_witness.count)):
            raise QuoteDetailInvalid("detail_attachment_witness")
        facts=replace(facts,attachment_count=attachment_witness.count)
    if facts.attachment_count is None:
        raise QuoteDetailInvalid("detail_attachment_unobserved")
    return facts


@dataclass(frozen=True)
class QuoteFormDraft:
    title: str
    description: str
    amount: int
    price_time_unit: Literal["TOTAL", "PER_HOUR"]


def quote_form_draft(*, title, description, amount, price_time_unit):
    """Produce only values with direct native controls, no silent truncation."""
    if (not isinstance(title, str) or not title.strip() or len(title) > 20
        or not isinstance(description, str) or not description.strip()
        or len(description) > 1000):
        raise ValueError("quote form requires title (20) and description (1000)")
    if type(amount) is not int or not 0 <= amount <= 9007199254740991:
        raise ValueError("quote amount must be a nonnegative integer")
    if not isinstance(price_time_unit, str) or price_time_unit not in {"TOTAL", "PER_HOUR"}:
        raise ValueError("quote form supports only total or hourly price")
    return QuoteFormDraft(title, description, amount, price_time_unit)


def quote_group_scope_equivalent(package):
    """Soomgo has no group-unit selector. For exactly one participant,
    per-person and per-group prices are numerically identical to the quote.
    Never infer scope in reverse conversion or collapse a variable group.
    """
    scope=package.get("pricing",{}).get("price_group_scope")
    participants=package.get("participants",{})
    return (scope is None or scope in ("PER_PERSON","PER_GROUP")
            and type(participants.get("min")) is int and type(participants.get("max")) is int
            and participants["min"]==participants["max"]==1
            and participants.get("max_unlimited") is not True)


def quote_form_from_lesson(content):
    """Project one canonical lesson into an independent frequent-quote draft.

    A quote has one amount and no schedule/session widgets. Reject ambiguous
    packages and price units instead of silently converting per-class or group
    prices into an hourly/total amount. This is conversion only, not execution.
    """
    from app.schemas.contract import CONTRACT, ContractViolation
    from app.services.operations.safety import assert_safe_payload, UnsafePayload
    try:
        CONTRACT.validate_component("Content", content)
    except (ContractViolation, UnsafePayload) as exc:
        raise ValueError("invalid quote source content") from exc
    lesson = content.get("lesson", {})
    packages = lesson.get("packages", [])
    if len(packages) != 1:
        raise ValueError("one selected pricing package is required for a quote")
    pricing = packages[0].get("pricing", {})
    if not quote_group_scope_equivalent(packages[0]):
        raise ValueError("quote does not establish a per-person or per-group price scope")
    draft = quote_form_draft(title=lesson.get("title"), description=lesson.get("description"),
                             amount=pricing.get("amount"), price_time_unit=pricing.get("price_time_unit"))
    try:
        assert_safe_payload({"title": draft.title, "description": draft.description,
                             "amount": draft.amount, "price_time_unit": draft.price_time_unit})
    except UnsafePayload as exc:
        raise ValueError("unsafe quote form content") from exc
    return draft


def project_quote_facts(facts):
    """Reverse independently confirmed owner quote facts, never profile data.

    A raw unknown pricing unit cannot enter canonical pricing, because an
    amount without its unit is invalid. Attachments remain native evidence
    only; no file URL or original bytes were proven in this contract.
    """
    from app.schemas.contract import CONTRACT, ContractViolation
    from app.services.operations.safety import assert_safe_payload, UnsafePayload
    from app.services.import_projection import ImportProjection

    if not isinstance(facts, QuoteFacts) or type(facts.attachment_count) is not int:
        raise ValueError("complete quote detail facts are required")
    lesson = {"title": facts.title}
    if facts.description.strip():
        lesson["description"] = facts.description
    limitations = ["QUOTE_NOT_PUBLIC_PROFILE", "DURATION_AND_CLASS_COUNT_NOT_OBSERVED"]
    if facts.price_time_unit is None:
        limitations.append("QUOTE_NATIVE_PRICE_UNIT_UNMAPPED")
    else:
        lesson["packages"] = [{"pricing": {"amount": facts.amount,
                                             "price_time_unit": facts.price_time_unit}}]
    if facts.attachment_count:
        limitations.append("QUOTE_ATTACHMENT_ORIGINAL_NOT_OBSERVED")
    result = {"lesson": lesson}
    try:
        CONTRACT.validate_component("Content", result)
        assert_safe_payload(result)
    except (ContractViolation, UnsafePayload) as exc:
        raise ValueError("quote facts cannot be projected into canonical content") from exc
    return ImportProjection(result, tuple(limitations))

# The following controls were directly observed in the native frequent quote
# ADD/EDIT form on 2026-12-31. They are not in the activated browser writer.
ADD_BUTTON = "견적 추가"  # Historical V5; not the current native marker.
V6_LIST_HEADING = "자주 쓰는 견적"
V6_ADD_BUTTON = "추가하기"
V6_CREATE_SUBMIT = 'css=form:has(.add-template) >> role=button[name="추가하기"]'
ACTIVE_QUOTE_REFERENCE_VERSION = 6

def quote_add_button(reference):
    return V6_ADD_BUTTON if reference.get("version") in (6,7) else ADD_BUTTON
EDIT_BUTTON = "견적 수정"
DELETE_BUTTON = "견적 삭제"
QUOTE_TITLE = 'input[name="title"]'
QUOTE_COST = 'input[name="cost"][type="text"]'
QUOTE_DESCRIPTION = 'textarea[name="description"]'
QUOTE_FILE = 'input[type="file"]'
QUOTE_UNIT_LABELS = {"TOTAL": "총 비용", "PER_HOUR": "시간 당"}
QUOTE_SUBMIT_LABELS = {"CREATE": "추가하기", "UPDATE": "수정하기"}


@dataclass(frozen=True)
class QuoteDomState:
    identity: QuoteIdentity | None
    title: str
    description: str
    amount: int | None
    price_time_unit: Literal["TOTAL", "PER_HOUR"]
    attachment_identities: tuple[str, ...]
    submit_enabled: bool


@dataclass(frozen=True)
class QuoteDomWitness:
    """Separately observed target and attachment identities.

    The quote form fields/title/file input do not prove target or persisted
    attachments. The caller must supply validated read-only witnesses for the
    *currently bound modal*. Synthetic fixture witnesses are not native proof.
    """
    read_identity: Callable[[object], QuoteIdentity | None]
    read_attachments: Callable[[object], tuple[str, ...]]


def _one_visible(scope, selector):
    candidates = scope.locator(selector)
    if candidates.count() != 1 or not candidates.is_visible():
        raise ValueError("missing or ambiguous quote control")
    return candidates


def _one_button(scope, label):
    candidates = scope.get_by_role("button", name=label, exact=True)
    if candidates.count() != 1 or not candidates.is_visible():
        raise ValueError("missing or ambiguous quote button")
    return candidates


def read_observed_quote_unit(modal):
    """Observed generated CSS classes are strict witnesses, not fuzzy hints."""
    selected = []
    for unit, label in QUOTE_UNIT_LABELS.items():
        button = _one_button(modal, label)
        classes = set((button.get_attribute("class") or "").split())
        flags = classes & {"css-16a9iey", "css-1y1vngw"}
        if len(flags) != 1:
            raise ValueError("quote selected-state class changed")
        if "css-16a9iey" in flags:
            selected.append(unit)
    if len(selected) != 1:
        raise ValueError("quote price mode is ambiguous")
    return selected[0]


def read_observed_attachment_count(modal):
    """Read the native counter and exact remove-control count, not identities."""
    import re
    counter = modal.get_by_text(re.compile(r"^\s*(?:[0-9]|10)/10\s*$"))
    if counter.count() != 1 or not counter.is_visible():
        raise ValueError("quote attachment counter not observed")
    count = int(counter.inner_text().split("/")[0].strip())
    removals = modal.get_by_role("button", name="파일 삭제", exact=True)
    if removals.count() != count or any(not b.is_visible() for b in removals.all()):
        raise ValueError("quote attachment counter and controls disagree")
    return count

def _quote_controls(page, modal, operation):
    if (page.url != LIST_PAGE or operation not in QUOTE_SUBMIT_LABELS
            or modal.count() != 1 or not modal.is_visible()):
        raise ValueError("wrong or ambiguous frequent-quote form")
    title = _one_visible(modal, QUOTE_TITLE)
    description = _one_visible(modal, QUOTE_DESCRIPTION)
    cost = _one_visible(modal, QUOTE_COST)
    if (title.get_attribute("maxlength") != "20" or description.get_attribute("maxlength") != "1000"
            or cost.get_attribute("placeholder") != "금액을 입력해주세요."):
        raise ValueError("quote form structure changed")
    file_input = modal.locator(QUOTE_FILE)
    # File input may be hidden by the native widget. We never interact with it.
    if file_input.count() != 1 or file_input.evaluate("el => el.files.length") != 0:
        raise ValueError("unexpected pending quote attachment")
    unit_buttons = {unit: _one_button(modal, label) for unit, label in QUOTE_UNIT_LABELS.items()}
    if any(button.get_attribute("type") != "button" for button in unit_buttons.values()):
        raise ValueError("quote price-mode control type changed")
    submit = _one_button(modal, QUOTE_SUBMIT_LABELS[operation])
    return title, description, cost, unit_buttons, submit


def _quote_dom_amount(value):
    import re
    if value == "":
        return None
    if not isinstance(value, str) or not re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)", value):
        raise ValueError("unrecognized quote amount display")
    amount = int(value.replace(",", ""))
    if not 0 <= amount <= 9007199254740991:
        raise ValueError("quote amount outside canonical integer bounds")
    return amount


def read_quote_modal(page, modal, operation, *, witness):
    """Read visible values and separately witnessed unit and attachments.

    The modal locator must have been established independently by the caller.
    This does not establish owner identity or a write result by itself.
    """
    title, description, cost, _, submit = _quote_controls(page, modal, operation)
    if not isinstance(witness, QuoteDomWitness) or not callable(witness.read_identity) or not callable(witness.read_attachments):
        raise ValueError("quote identity and attachment witnesses required")
    unit = read_observed_quote_unit(modal)
    identity = witness.read_identity(modal)
    if (operation == "CREATE" and identity is not None) or (operation == "UPDATE" and not isinstance(identity, QuoteIdentity)):
        raise ValueError("modal target identity not independently bound")
    attachments = witness.read_attachments(modal)
    if not isinstance(unit, str) or unit not in QUOTE_UNIT_LABELS:
        raise ValueError("selected quote price mode not independently verified")
    if (not isinstance(attachments, tuple) or len(attachments) > 10
            or not all(isinstance(x, str) and x for x in attachments)
            or len(set(attachments)) != len(attachments)):
        raise ValueError("ambiguous or changed quote attachment identity")
    if len(attachments) != read_observed_attachment_count(modal):
        raise ValueError("quote attachment identities and counter disagree")
    return QuoteDomState(identity, title.input_value(), description.input_value(),
                         _quote_dom_amount(cost.input_value()), unit, attachments,
                         submit.is_enabled())


def prepare_quote_modal(page, modal, operation, desired, *, witness,
                        expected_identity=None, owner_index=None, detail_payload=None, attachment_witness=None):
    """Prepare only the already opened quote modal; NO submit or delete.

    UPDATE requires an independently observed detail response for the exact
    owner-bound preview whose modal is being edited. The caller must tie that
    response to its current preview; title matching alone is not identity.
    CREATE must start from a blank, disabled form. Existing attachments are
    compared before/after; file input and all attachment controls stay untouched.
    This helper is not activated in production or development write admission.
    """
    if not isinstance(desired, QuoteFormDraft):
        raise ValueError("typed quote draft required")
    desired = quote_form_draft(title=desired.title, description=desired.description,
                               amount=desired.amount, price_time_unit=desired.price_time_unit)
    baseline = read_quote_modal(page, modal, operation, witness=witness)
    current = (baseline.title, baseline.description, baseline.amount, baseline.price_time_unit)
    target = (desired.title, desired.description, desired.amount, desired.price_time_unit)
    if baseline.submit_enabled:
        raise ValueError("quote modal not in observed pristine state")
    if operation == "UPDATE":
        if not isinstance(expected_identity, QuoteIdentity) or not isinstance(owner_index, dict):
            raise ValueError("owner-bound quote identity required")
        facts = confirmed_quote_detail(detail_payload, expected_identity=expected_identity, owner_index=owner_index,
                                       attachment_witness=attachment_witness)
        if baseline.identity != expected_identity:
            raise ValueError("quote modal target identity mismatch")
        if facts.price_time_unit is None:
            raise ValueError("native baseline pricing unit unresolved")
        if current != (facts.title, facts.description, facts.amount, facts.price_time_unit):
            raise ValueError("quote form no longer matches current owner detail")
        if len(baseline.attachment_identities) != facts.attachment_count:
            raise ValueError("quote attachment baseline changed or unobserved")
    elif operation == "CREATE":
        if (expected_identity is not None or owner_index is not None or detail_payload is not None or attachment_witness is not None
                or baseline.title or baseline.description or baseline.amount not in (None, 0)
                or baseline.attachment_identities):
            raise ValueError("new quote modal is not empty")
    else:
        raise ValueError("unsupported quote operation")
    if current == target:
        return baseline
    title, description, cost, unit_buttons, _ = _quote_controls(page, modal, operation)
    if baseline.title != desired.title:
        title.fill(desired.title)
    if baseline.price_time_unit != desired.price_time_unit:
        unit_buttons[desired.price_time_unit].click()
    if baseline.amount != desired.amount:
        if operation == "UPDATE":
            # The native editor displays a comma-formatted controlled input.
            # Replace its existing value using ordinary keyboard input, then
            # verify the exact typed amount and every unchanged field below.
            cost.press("ControlOrMeta+a")
            cost.press_sequentially(str(desired.amount))
            cost.press("Tab")
        else:
            cost.fill(str(desired.amount))
    if baseline.description != desired.description:
        description.fill(desired.description)
    after = read_quote_modal(page, modal, operation, witness=witness)
    if (after.title, after.description, after.amount, after.price_time_unit) != target:
        raise ValueError("quote form value readback mismatch")
    if baseline.identity != after.identity:
        raise ValueError("quote modal target identity changed unexpectedly")
    if baseline.attachment_identities != after.attachment_identities:
        raise ValueError("existing quote attachments changed unexpectedly")
    if not after.submit_enabled:
        raise ValueError("quote form not ready for explicit approval")
    return after

# V5 quote identity is the actually observed DETAIL response URL. It is never
# a navigation target or a public hyperlink; the native UI is the management page.
QUOTE_DETAIL_PATTERN = r"https://api\.soomgo\.com/v2/quote/bookmarks/([1-9][0-9]*)"
QUOTE_FIELDS = {
    "SOOMGO-QUOTE-TITLE": ("견적 제목", "title", "string", 'css=input[name="title"]', "/lesson/title"),
    "SOOMGO-QUOTE-DESCRIPTION": ("견적 설명", "description", "string", 'css=textarea[name="description"]', "/lesson/description"),
    "SOOMGO-QUOTE-AMOUNT": ("견적 금액", "amount", "integer", 'css=input[name="cost"][type="text"]', "/lesson/packages/0/pricing/amount"),
    "SOOMGO-QUOTE-UNIT": ("견적 금액 방식", "price_time_unit", "string", 'role=button[name="총 비용"]', "/lesson/packages/0/pricing/price_time_unit"),
}
QUOTE_ATTACH_COUNT = "SOOMGO-QUOTE-ATTACHMENT-COUNT"
QUOTE_NATIVE_UNIT = "SOOMGO-QUOTE-NATIVE-UNIT"


def quote_bookmark_id(url):
    import re
    match = re.fullmatch(QUOTE_DETAIL_PATTERN, url) if isinstance(url, str) else None
    return int(match[1]) if match else None


def quote_detail_url(identity):
    if not isinstance(identity, QuoteIdentity):
        raise ValueError("quote identity required")
    return f"{OBSERVED_LIST}/{_positive_int(identity.bookmark_id)}"


def quote_reference_supported(reference):
    if not isinstance(reference, dict) or reference.get("version") not in (5,6,7):
        return False
    if reference.get("version") == 7:
        from app.adapters.browser.soomgo_education_read_candidate import education_read_reference
        if not education_read_reference(reference):
            return False
    pages = [p for p in reference.get("pages", []) if p.get("page_url") == LIST_PAGE]
    if len(pages) != 1:
        return False
    available = {i.get("locator", {}).get("fixed") for i in pages[0].get("items", [])}
    required=({spec[3] for spec in QUOTE_FIELDS.values()} | {f'role=button[name="{label}"]' for label in
        (*QUOTE_UNIT_LABELS.values(), quote_add_button(reference), EDIT_BUTTON, DELETE_BUTTON, QUOTE_SUBMIT_LABELS["UPDATE"], "삭제")} |
        {"css=form:has(.add-template)","css=form:has(.edit-template)","text=이 견적을 삭제하시겠습니까?"})
    if reference["version"] in (6,7):
        required|={f'role=heading[name="{V6_LIST_HEADING}"]',V6_CREATE_SUBMIT}
        if f'role=button[name="{ADD_BUTTON}"]' in available:return False
    else:
        required.add(f'role=button[name="{QUOTE_SUBMIT_LABELS["CREATE"]}"]')
    return required <= available


def load_active_quote_reference():
    """One runtime candidate generation, historical fixture references remain immutable."""
    import json
    from pathlib import Path
    path=Path(__file__).parents[1]/"platform_seed/reference_candidates"/f"soomgo-v{ACTIVE_QUOTE_REFERENCE_VERSION}.json"
    reference=json.loads(path.read_text(encoding="utf8"))["reference"]
    if reference.get("version")!=ACTIVE_QUOTE_REFERENCE_VERSION or not quote_reference_supported(reference):
        raise ValueError("active Soomgo quote reference unavailable")
    return reference


def load_local_education_reference():
    """Exact local-only candidate; does NOT advance the reviewed release pin."""
    import json
    from pathlib import Path
    from app.services.operations.digest import canonical_digest
    from app.adapters.browser.soomgo_education_write_candidate import education_write_reference

    path = Path(__file__).parents[1] / "platform_seed/reference_candidates/soomgo-v7-education-observed.json"
    reference = json.loads(path.read_text(encoding="utf8"))["reference"]
    if ((reference.get("version"), canonical_digest(reference)) != (
            7, "563058159bc75828a63866c63fba8eda3598ead2a31a4a59986ddbdc53fa1720")
            or not quote_reference_supported(reference) or not education_write_reference(reference)):
        raise ValueError("local education candidate reference unavailable")
    return reference


def quote_observed_form(facts):
    if not isinstance(facts, QuoteFacts) or type(facts.attachment_count) is not int:
        raise ValueError("verified quote facts required")
    return {**{field: getattr(facts, spec[1]) for field,spec in QUOTE_FIELDS.items()},
            QUOTE_ATTACH_COUNT: facts.attachment_count, QUOTE_NATIVE_UNIT: facts.native_unit}


def project_quote_form(form):
    """Exact browser-observed quote-specific fields, not the shared profile."""
    from app.schemas.contract import CONTRACT, ContractViolation
    from app.services.operations.safety import assert_safe_payload, UnsafePayload
    from app.services.import_projection import ImportProjection
    if not isinstance(form, dict) or set(form) != set(QUOTE_FIELDS) | {QUOTE_ATTACH_COUNT, QUOTE_NATIVE_UNIT}:
        return None
    title, description, amount, unit = (form[key] for key in QUOTE_FIELDS)
    count, native = form[QUOTE_ATTACH_COUNT], form[QUOTE_NATIVE_UNIT]
    if (not isinstance(title,str) or not title.strip() or not isinstance(description,str)
            or type(amount) is not int or not 0 <= amount <= 9007199254740991
            or not isinstance(native,str) or not native
            or unit != {"F":"TOTAL","H":"PER_HOUR"}.get(native)
            or type(count) is not int or not 0 <= count <= 10):
        return None
    lesson={"title":title}
    if description.strip(): lesson["description"]=description
    limitations=["QUOTE_NOT_PUBLIC_PROFILE","DURATION_AND_CLASS_COUNT_NOT_OBSERVED"]
    if unit is None:
        limitations.append("QUOTE_NATIVE_PRICE_UNIT_UNMAPPED")
    else:
        lesson["packages"]=[{"pricing":{"amount":amount,"price_time_unit":unit}}]
    if count: limitations.append("QUOTE_ATTACHMENT_ORIGINAL_NOT_OBSERVED")
    content={"lesson":lesson}
    try:
        CONTRACT.validate_component("Content",content);assert_safe_payload(content)
    except (ContractViolation,UnsafePayload):
        return None
    return ImportProjection(content,tuple(limitations))


def _own_response(response, page, url):
    # Exact GET naturally initiated by current native UI, not direct API.
    from playwright.sync_api import Error as PlaywrightError
    try:
        return (response.url == url and response.request.method == "GET"
                and response.request.frame.page == page)
    except PlaywrightError:
        return False


def _fresh_quote_list_navigation(page):
    """Observe a list GET issued by the newly committed native main document.

    A save may itself begin an identical list GET. The old page and new page
    share the Playwright Page/Frame objects, so URL and frame equality alone
    are not sufficient. Tag requests only after the destination navigation
    starts and its exact main document commits; ignore older response events.
    """
    from playwright.sync_api import Error as PlaywrightError
    navigation_started=False
    committed=False
    fresh_requests=set()

    def request_started(request):
        nonlocal navigation_started,committed
        try:
            if request.frame != page.main_frame:
                return
            if request.is_navigation_request():
                navigation_started=request.url==LIST_PAGE
                committed=False
                fresh_requests.clear()
            elif committed and request.method=="GET" and request.url==OBSERVED_LIST:
                fresh_requests.add(request)
        except PlaywrightError:
            return

    def frame_committed(frame):
        nonlocal committed
        if frame==page.main_frame and navigation_started and frame.url==LIST_PAGE:
            committed=True

    def exact_fresh_response(response):
        return (_own_response(response,page,OBSERVED_LIST)
                and response.request in fresh_requests)

    page.on("request",request_started)
    page.on("framenavigated",frame_committed)
    try:
        with page.expect_response(exact_fresh_response,timeout=15000) as observed:
            nav=page.goto(LIST_PAGE,wait_until="domcontentloaded",timeout=30000)
        return nav,observed.value
    finally:
        page.remove_listener("request",request_started)
        page.remove_listener("framenavigated",frame_committed)


def read_quote_owner_list(page, reference):
    """Read authenticated native quote list by observing its ordinary response."""
    from playwright.sync_api import Error as PlaywrightError
    import logging
    logger=logging.getLogger("uvicorn.error")
    stage="reference"
    try:
        if not quote_reference_supported(reference):
            raise ValueError("quote reference unavailable")
        stage="native_list_get"
        nav,response=_fresh_quote_list_navigation(page)
        stage="native_list_http"
        if nav is None or nav.status != 200 or response.status != 200 or page.url != LIST_PAGE:
            raise ValueError("native quote list navigation failed")
        if reference["version"] in (6,7):
            stage="native_list_heading"
            heading=page.get_by_role("heading",name=V6_LIST_HEADING,exact=True)
            heading.wait_for(state="visible",timeout=15000)
            if heading.count()!=1:raise ValueError("quote page heading ambiguous")
        stage="native_add_marker"
        add=page.get_by_role("button",name=quote_add_button(reference),exact=True)
        add.wait_for(state="visible",timeout=15000)
        if add.count()!=1:
            raise ValueError("quote page marker ambiguous")
        stage="list_body_decode"
        payload=response.json()
        stage="list_envelope"
        if (not isinstance(payload,dict) or type(payload.get("code")) is not int
                or payload["code"]!=0 or not isinstance(payload.get("response"),list)):
            raise ValueError("quote list did not confirm")
        rows=payload["response"]
        if not rows:
            # No owner ID is inferred when the complete authenticated list is empty.
            logger.info("soomgo_quote_list stage=confirmed count=0")
            return {}
        stage="list_owner_identity"
        provider_id=quote_identity(rows[0]).provider_id
        index=quote_owner_index(payload,provider_id=provider_id)
        stage="list_title"
        for row in index.values():
            if not isinstance(row.get("title"),str) or not row["title"].strip():
                raise ValueError("missing quote list title")
        # Lists need only their own verified identity and title. A list can omit
        # detail-only fields; never pass it through the detail parser or invent
        # missing fields (particularly attachments). Import/update uses preview GET.
        logger.info("soomgo_quote_list stage=confirmed count=%d description_rows=%d cost_rows=%d unit_rows=%d files_rows=%d full_field_rows=%d",len(index),
            sum(isinstance(r.get("description"),str) for r in index.values()),
            sum(type(r.get("cost")) is int for r in index.values()),
            sum(isinstance(r.get("unit"),str) and bool(r["unit"]) for r in index.values()),
            sum(isinstance(r.get("files"),list) for r in index.values()),
            sum(isinstance(r.get("description"),str) and type(r.get("cost")) is int
                and isinstance(r.get("unit"),str) and bool(r["unit"])
                and isinstance(r.get("files"),list) for r in index.values()))
        return index
    except (PlaywrightError,ValueError,TypeError):
        logger.info("soomgo_quote_list stage=%s result=held",stage)
        raise


def open_owned_quote_preview(page, index, identity, *, require_attachments=True):
    """Open exact owned quote via native heading; reject duplicate labels.

    The heading is only an interaction locator; the independently observed
    detail URL + response owner/ID is the authority. No account or quote ID is
    inferred from heading and no request is sent directly to the API.
    """
    from playwright.sync_api import Error as PlaywrightError
    import logging
    stage="preview_owner_list"
    try:
        if page.url != LIST_PAGE or identity not in index:
            raise ValueError("quote unavailable in current owner list")
        stage="preview_title"
        row=index[identity]; title=row.get("title")
        if not isinstance(title,str) or not title.strip() or sum(r.get("title")==title for r in index.values())!=1:
            raise ValueError("quote preview heading ambiguous")
        heading=page.get_by_role("heading",name=title,exact=True)
        heading.wait_for(state="visible",timeout=10000)
        if heading.count()!=1:
            raise ValueError("quote preview heading ambiguous")
        stage="native_detail_get"
        url=quote_detail_url(identity)
        with page.expect_response(lambda r:_own_response(r,page,url),timeout=15000) as evidence:
            heading.click()
        response=evidence.value
        stage="native_detail_http"
        if response.status!=200 or page.url!=LIST_PAGE:
            raise ValueError("quote preview detail unavailable")
        stage="detail_body_decode"
        payload=response.json()
        stage="detail_core"
        facts=_quote_detail_core(payload,expected_identity=identity,owner_index=index)
        # Native preview actions must be present before treating this response as
        # the current modal's detail. No write action is taken here.
        stage="preview_actions"
        for label in (EDIT_BUTTON,DELETE_BUTTON):
            b=page.get_by_role("button",name=label,exact=True)
            b.wait_for(state="visible",timeout=10000)
            if b.count()!=1:
                raise ValueError("quote preview action ambiguous")
        modal=None
        attachment_witness=None
        if require_attachments and facts.attachment_count is None:
            logging.getLogger("uvicorn.error").info("soomgo_quote_detail stage=detail_attachment_metadata result=%s",
                "null" if "files" in payload["response"] else "missing")
            stage="detail_attachment_editor"
            # The exact target's preview is already independently identity-bound.
            # Opening its edit form is read-only: no input, save, file or deletion action.
            if page.locator(QUOTE_MODAL_SELECTORS["UPDATE"]).count()!=0 and page.locator(QUOTE_MODAL_SELECTORS["UPDATE"]).first.is_visible():
                raise QuoteDetailInvalid("detail_attachment_editor_already_open")
            _one_button(page,EDIT_BUTTON).click()
            modal=_modal_for(page,"UPDATE")
            controls=_quote_controls(page,modal,"UPDATE")
            title_input,description_input,cost_input,_,submit=controls
            stage="detail_attachment_baseline"
            baseline=(title_input.input_value(),description_input.input_value(),
                      _quote_dom_amount(cost_input.input_value()),read_observed_quote_unit(modal))
            expected=(facts.title,facts.description,facts.amount,facts.price_time_unit)
            if submit.is_enabled() or facts.price_time_unit is None or baseline!=expected:
                raise QuoteDetailInvalid("detail_attachment_baseline")
            stage="detail_attachment_counter"
            attachment_witness=QuoteAttachmentWitness(identity,read_observed_attachment_count(modal))
            facts=confirmed_quote_detail(payload,expected_identity=identity,owner_index=index,
                                         attachment_witness=attachment_witness)
            logging.getLogger("uvicorn.error").info("soomgo_quote_detail stage=attachment_editor result=observed count=%d",facts.attachment_count)
        return facts,payload,modal,attachment_witness
    except QuoteDetailInvalid as exc:
        logging.getLogger("uvicorn.error").info("soomgo_quote_detail stage=%s result=held reason=%s",stage,exc.reason)
        raise
    except (PlaywrightError,ValueError,TypeError):
        logging.getLogger("uvicorn.error").info("soomgo_quote_detail stage=%s result=held",stage)
        raise


def read_owned_quote(page, reference, target_url):
    """Return confirmed facts or None after an owned complete list excludes ID."""
    bookmark_id=quote_bookmark_id(target_url)
    if bookmark_id is None:
        raise ValueError("invalid quote target")
    index=read_quote_owner_list(page,reference)
    matches=[identity for identity in index if identity.bookmark_id==bookmark_id]
    if not matches:
        return None
    if len(matches)!=1:
        raise ValueError("quote owner identity ambiguous")
    return open_owned_quote_preview(page,index,matches[0])[0]

@dataclass(frozen=True)
class QuoteWritePlan:
    operation: str
    target_url: str | None
    before: dict | None
    desired: QuoteFormDraft | None
    changed_fields: tuple[str,...]


def compile_quote_plan(command, reference):
    """Verify the exact W01/W03 quote contract before opening the browser."""
    from app.ports.types import CreateTarget,LinkedDetail,Purpose
    from app.adapters.browser.write_plan import WritePlanRejected
    from app.services.lesson.soomgo_quote_conversion import quote_binding,quote_field_values
    def reject():raise WritePlanRejected("reference_plan_rejected")
    if (not quote_reference_supported(reference) or command.reference_version!=reference["version"] or command.materials
            or command.locator_bindings or command.prompie_service is not None or command.prompie_membership is not None
            or tuple(command.expected_effects)!=("EXTERNAL_"+command.purpose.value,)):
        reject()
    purpose=command.purpose
    target_url=getattr(command.target,"url",None)
    if purpose is Purpose.DELETE:
        if not isinstance(command.target,LinkedDetail) or quote_bookmark_id(target_url) is None or command.inputs:reject()
        return QuoteWritePlan("DELETE",target_url,None,None,())
    if purpose is Purpose.CREATE:
        if not isinstance(command.target,CreateTarget) or target_url is not None:reject()
    elif purpose is Purpose.UPDATE:
        if not isinstance(command.target,LinkedDetail) or quote_bookmark_id(target_url) is None:reject()
    else:reject()
    if not command.inputs:reject()
    guard=command.inputs[0].get("soomgo_quote_guard")
    if (not isinstance(guard,dict) or set(guard)!={"before","after","target_url","attachment_count"}
            or guard.get("target_url")!=target_url or type(guard.get("attachment_count")) is not int or guard["attachment_count"]!=0
            or any(r.get("soomgo_quote_guard")!=guard for r in command.inputs)):
        reject()
    before,after=guard["before"],guard["after"]
    if not isinstance(after,dict) or set(after)!=set(QUOTE_FIELDS):reject()
    try:desired=quote_form_draft(**{spec[1]:after[key] for key,spec in QUOTE_FIELDS.items()})
    except ValueError:reject()
    if purpose is Purpose.CREATE:
        if before is not None:reject()
        diffs=set(QUOTE_FIELDS)
    else:
        if not isinstance(before,dict) or set(before)!=set(QUOTE_FIELDS):reject()
        try:quote_form_draft(**{spec[1]:before[key] for key,spec in QUOTE_FIELDS.items()})
        except ValueError:reject()
        diffs={k for k in QUOTE_FIELDS if before[k]!=after[k]}
    if not diffs or len(command.inputs)!=len(diffs) or {r.get("field_id") for r in command.inputs}!=diffs:reject()
    for row in command.inputs:
        key=row["field_id"]
        if (row.get("status") not in ("READY","NEEDS_CONFIRM") or row.get("value")!=after[key]
                or type(row.get("value")) is not type(after[key]) or row.get("value_type")!=QUOTE_FIELDS[key][2]
                or row.get("when_runtime_checks") or row.get("binding")!=quote_binding(key,after[key])):reject()
        if purpose is Purpose.UPDATE and (row.get("expected_previous")!=before[key] or type(row.get("expected_previous")) is not type(before[key])):reject()
    return QuoteWritePlan(purpose.value,target_url,before,desired,tuple(sorted(diffs)))

QUOTE_MODAL_SELECTORS={"CREATE":"form:has(.add-template)","UPDATE":"form:has(.edit-template)"}
QUOTE_DELETE_MESSAGE="이 견적을 삭제하시겠습니까?"
QUOTE_WRITE_METHODS={"CREATE":"POST","UPDATE":"PATCH","DELETE":"DELETE"}
QUOTE_WRITE_WAIT_MS=15000


def quote_write_payload(draft):
    if not isinstance(draft,QuoteFormDraft):raise ValueError("quote draft required")
    return {"title":draft.title,"cost":draft.amount,"unit":{"TOTAL":"F","PER_HOUR":"H"}[draft.price_time_unit],
            "description":draft.description,"files":[],"quoteFormType":"D"}


def _snapshot_index(index):
    """Only list-observed, typed fields; full detail is separately read for the effect target."""
    snapshots={}
    for identity,row in index.items():
        observed={"SOOMGO-QUOTE-TITLE":row["title"]}
        if isinstance(row.get("description"),str):
            observed["SOOMGO-QUOTE-DESCRIPTION"]=row["description"]
        if type(row.get("cost")) is int and 0<=row["cost"]<=9007199254740991:
            observed["SOOMGO-QUOTE-AMOUNT"]=row["cost"]
        if isinstance(row.get("unit"),str) and row["unit"]:
            observed[QUOTE_NATIVE_UNIT]=row["unit"]
            observed["SOOMGO-QUOTE-UNIT"]={"F":"TOTAL","H":"PER_HOUR"}.get(row["unit"])
        if isinstance(row.get("files"),list):
            observed[QUOTE_ATTACH_COUNT]=len(row["files"])
        snapshots[identity]=observed
    return snapshots


def _zero_attachment_witness(modal):
    # Actual payload was verified only with empty files. Never silently remove,
    # upload, or reconstruct existing attachment identity on an update.
    if read_observed_attachment_count(modal)!=0:
        raise ValueError("quote attachment writes unverified")
    return ()


def _modal_for(page, operation):
    selector=QUOTE_MODAL_SELECTORS[operation]
    modal=page.locator(selector)
    modal.wait_for(state="visible",timeout=10000)
    if modal.count()!=1:
        raise ValueError("quote editor ambiguous")
    return modal


def _delete_confirmation(page):
    heading=page.get_by_role("heading",name=DELETE_BUTTON,exact=True)
    message=page.get_by_text(QUOTE_DELETE_MESSAGE,exact=True)
    message.wait_for(state="visible",timeout=10000)
    if heading.count()!=1 or not heading.is_visible() or message.count()!=1:
        raise ValueError("quote delete confirmation ambiguous")
    # Bind the exact message to its nearest ancestor with both observed action
    # controls. No unsupported native dialog type or selector is guessed.
    container=message.locator("xpath=ancestor::*[.//button[normalize-space(.)='삭제'] and .//button[normalize-space(.)='취소']][1]")
    if container.count()!=1 or not container.is_visible():
        raise ValueError("quote delete confirmation controls unavailable")
    _one_button(container,"취소")
    return _one_button(container,"삭제")


def execute_quote_page(page, command, reference):
    """Native quote CRUD. No direct private endpoint access or retry.

    The only admitted state-changing request is naturally emitted by the
    exact native submit/confirm action in this page. Its method, exact URL,
    owner-bound target and full body are checked before it leaves the browser.
    A receipt alone is insufficient: independently reload the native list and
    exact detail, confirming all and only the approved target changes.
    """
    from app.ports.external import AttemptEvidence,EffectState,ObservedField,FieldState,WriteFailureStage
    from app.adapters.browser.write_plan import WritePlanRejected
    from playwright.sync_api import Error as PlaywrightError
    from app.services.lesson.soomgo_quote_conversion import quote_field_values
    from app.services.operations.digest import canonical_digest
    from urllib.parse import urlsplit
    sent=False;armed=False;blocked=False
    stage=WriteFailureStage.INPUT_ELEMENT_CHECK
    def fail(reason):
        return AttemptEvidence(EffectState.UNKNOWN if sent else EffectState.NOT_REACHED,
            command.claim_record_id,reason_code=reason,failure_stage=WriteFailureStage.SAVE if sent else stage)
    try:plan=compile_quote_plan(command,reference)
    except (WritePlanRejected,ValueError):return fail("reference_plan_rejected")
    url=OBSERVED_LIST if plan.operation=="CREATE" else plan.target_url
    method=QUOTE_WRITE_METHODS[plan.operation]
    expected_body=quote_write_payload(plan.desired) if plan.desired is not None else None
    def guard(route):
        nonlocal sent,blocked
        request=route.request
        if request.method in ("GET","HEAD","OPTIONS"):
            route.fallback();return
        try:
            same_page=request.frame.page==page
        except PlaywrightError:
            same_page=False
        if not armed or sent or not same_page or request.method!=method or request.url!=url:
            # Never admit an unrelated effect, including a second native attempt.
            if armed and same_page and urlsplit(request.url).hostname=="api.soomgo.com" and "/quote/" in urlsplit(request.url).path:
                blocked=True
            route.abort();return
        if plan.operation=="DELETE":
            valid=request.post_data in (None,"")
        else:
            try:data=request.post_data_json
            except (PlaywrightError,ValueError):data=None
            valid=(isinstance(data,dict) and data==expected_body and type(data.get("cost")) is int)
        if not valid:
            blocked=True;route.abort();return
        sent=True
        route.fallback()
    page.context.route("**/*",guard)
    try:
        index=read_quote_owner_list(page,reference)
        before=_snapshot_index(index)
        if plan.desired is not None and any(row["title"]==plan.desired.title and (plan.target_url is None or quote_detail_url(ident)!=plan.target_url) for ident,row in index.items()):
            # A same-title native heading cannot be bound to exactly one fresh
            # detail response without another verified per-row UI locator.
            return fail("precondition_failed")
        if plan.operation=="CREATE":
            if page.locator(QUOTE_MODAL_SELECTORS["CREATE"]).count()!=0 and page.locator(QUOTE_MODAL_SELECTORS["CREATE"]).first.is_visible():
                return fail("precondition_failed")
            _one_button(page,quote_add_button(reference)).click()
            modal=_modal_for(page,"CREATE")
            witness=QuoteDomWitness(lambda _:None,_zero_attachment_witness)
            prepared=prepare_quote_modal(page,modal,"CREATE",plan.desired,witness=witness)
            submit=_one_button(modal,QUOTE_SUBMIT_LABELS["CREATE"])
        else:
            bookmark=quote_bookmark_id(plan.target_url)
            selected=[ident for ident in index if ident.bookmark_id==bookmark]
            if len(selected)!=1:return fail("precondition_failed")
            identity=selected[0]
            facts,detail_payload,opened_modal,attachment_witness=open_owned_quote_preview(
                page,index,identity,require_attachments=plan.operation!="DELETE")
            if plan.operation=="DELETE":
                _one_button(page,DELETE_BUTTON).click()
                submit=_delete_confirmation(page)
            else:
                observed=quote_observed_form(facts)
                if ({k:observed[k] for k in QUOTE_FIELDS}!=plan.before or facts.attachment_count!=0):
                    return fail("precondition_failed")
                if opened_modal is None and page.locator(QUOTE_MODAL_SELECTORS["UPDATE"]).count()!=0 and page.locator(QUOTE_MODAL_SELECTORS["UPDATE"]).first.is_visible():
                    return fail("precondition_failed")
                # Identity is bound by the immediately preceding native detail
                # GET response and the unique preview edit action. Duplicate
                # titles are rejected before preview; no other modal or page
                # can contribute an identity. Form baseline must match exactly.
                if opened_modal is None:
                    _one_button(page,EDIT_BUTTON).click()
                    modal=_modal_for(page,"UPDATE")
                else:
                    modal=opened_modal
                witness=QuoteDomWitness(lambda m:identity if m.count()==1 and m.is_visible() and page.url==LIST_PAGE else None,_zero_attachment_witness)
                prepared=prepare_quote_modal(page,modal,"UPDATE",plan.desired,witness=witness,
                    expected_identity=identity,owner_index=index,detail_payload=detail_payload,attachment_witness=attachment_witness)
                submit=_one_button(modal,QUOTE_SUBMIT_LABELS["UPDATE"])
        if not submit.is_enabled() or blocked:return fail("precondition_failed")
        stage=WriteFailureStage.SAVE;armed=True
        with page.expect_response(lambda r:r.url==url and r.request.method==method and r.request.frame.page==page,timeout=QUOTE_WRITE_WAIT_MS) as receipt:
            submit.click()
        response=receipt.value;armed=False
        if not sent or blocked or response.status!=200:return fail("save_unconfirmed")
        payload=response.json()
        if plan.operation=="UPDATE":
            if payload!={}:return fail("save_unconfirmed")
        elif not isinstance(payload,dict) or type(payload.get("code")) is not int or payload["code"]!=0:
            return fail("save_unconfirmed")
        elif plan.operation=="CREATE":
            row=payload.get("response")
            identity=quote_identity(row)
            if (any(prior.provider_id!=identity.provider_id for prior in index) or identity in index
                    or row.get("title")!=plan.desired.title or type(row.get("cost")) is not int
                    or row.get("cost")!=plan.desired.amount or row.get("unit")!=expected_body["unit"]):
                return fail("save_unconfirmed")
        elif payload.get("response")!={}:
            return fail("save_unconfirmed")
        fresh=read_quote_owner_list(page,reference);after=_snapshot_index(fresh)
        if plan.operation=="DELETE":
            if identity in fresh or set(fresh)!=set(index)-{identity} or after!={k:v for k,v in before.items() if k!=identity}:
                return fail("save_unconfirmed")
            return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,plan.target_url,command.expected_effects)
        if set(fresh)!=(set(index)|({identity} if plan.operation=="CREATE" else set())):
            return fail("save_unconfirmed")
        if {k:v for k,v in after.items() if k!=identity}!={k:v for k,v in before.items() if k!=identity}:
            return fail("save_unconfirmed")
        actual,_,_,_=open_owned_quote_preview(page,fresh,identity)
        values=quote_observed_form(actual)
        desired=quote_field_values(plan.desired)
        # Every observed list field must agree with the independently verified
        # target detail, but absent list fields are not invented or required.
        if ({k:values[k] for k in QUOTE_FIELDS}!=desired or actual.attachment_count!=0
                or any(values.get(k)!=v for k,v in after[identity].items())):
            return fail("save_unconfirmed")
        stamp=canonical_digest({"url":quote_detail_url(identity),"values":desired,"claim":command.claim_record_id})[:24]
        fields=tuple(ObservedField(key,FieldState.PRESENT,values[key],f"browser:{command.target.platform_id}:{stamp}") for key in plan.changed_fields)
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,quote_detail_url(identity),command.expected_effects,fields)
    except (PlaywrightError,ValueError,TypeError) as exc:
        # Never log native error text or request data. Only our fixed reason
        # literals distinguish local form-contract failures.
        import logging
        known = {
            "quote form value readback mismatch": "readback_mismatch",
            "quote form not ready for explicit approval": "submit_disabled",
            "quote modal not in observed pristine state": "baseline_submit_enabled",
            "quote form no longer matches current owner detail": "baseline_mismatch",
            "quote form structure changed": "form_structure",
            "quote attachment identities and counter disagree": "attachment_mismatch",
            "quote selected-state class changed": "unit_class",
            "unrecognized quote amount display": "amount_format",
            "missing or ambiguous quote control": "control_unavailable",
            "missing or ambiguous quote button": "button_unavailable",
        }
        reason = known.get(str(exc), "other_contract") if isinstance(exc, ValueError) else type(exc).__name__
        logging.getLogger("uvicorn.error").info(
            "soomgo_quote_write operation=%s stage=%s reason=%s sent=%s",
            plan.operation, stage.value, reason, sent)
        return fail("response_lost" if sent else "structure_changed")
    finally:
        page.context.unroute("**/*",guard)
