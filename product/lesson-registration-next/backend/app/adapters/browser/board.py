"""Reference-pinned normal board flow. No runtime support admission without live review.

The two boards publish on CREATE, unlike the private Kmong draft. Only ordinary
text/category inputs are admitted here; uploads, optional poll/visibility variants
and unobserved template transitions fail closed. No auto-retry after an effect.
"""
from dataclasses import dataclass, replace
import logging
import time
from html.parser import HTMLParser
from html import unescape
import re
from urllib.parse import parse_qs, urljoin, urlsplit

from playwright.sync_api import Error as PlaywrightError

from app.adapters.browser.navigation import page_access_failure
from app.adapters.browser.write_plan import WritePlanRejected, execution_selector
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, WriteFailureStage
from app.ports.types import CreateTarget, LinkedDetail, Purpose


@dataclass(frozen=True)
class BoardRoute:
    origin: str
    create: str
    detail: str
    edit: str
    owner_edit: str
    delete: str
    owner_delete: str
    submit: str
    title: str
    body: str
    category: str


LE = BoardRoute(
    "https://hiphople.com",
    "https://hiphople.com/index.php?mid=market&act=dispBoardWrite",
    "https://hiphople.com/market/{postId}",
    "https://hiphople.com/index.php?mid=market&document_srl={postId}&act=dispBoardWrite",
    'css=a[href*="act=dispBoardWrite"][href*="document_srl="]',
    "https://hiphople.com/index.php?mid=market&document_srl={postId}&act=dispBoardDelete",
    'css=a[href*="act=dispBoardDelete"][href*="document_srl="]',
    "css=#cmd_reg", 'css=[name="title"]', "css=iframe.cke_wysiwyg_frame", 'css=[name="category_srl"]',
)
PLAYA = BoardRoute(
    "https://hiphopplaya.com",
    "https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise",
    "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id}",
    "https://hiphopplaya.com/g2/bbs/write.php?w=u&bo_table=advertise&wr_id={id}",
    'css=a[href*="write.php?w=u"][href*="bo_table=advertise"]',
    "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id={id}",
    'css=a[href^="javascript:del("]',
    "css=#submit_button", 'css=[name="wr_subject"]', "css=iframe#editor_ifr", 'css=[name="ca_name"]',
)
ROUTES = {route.origin: route for route in (LE, PLAYA)}
_LOG = logging.getLogger(__name__)
_PLAYA_SAVE = "https://hiphopplaya.com/g2/bbs/write_update.php"


def _id(template, url):
    pattern = re.escape(template).replace(r"\{postId\}", r"([0-9]+)").replace(r"\{id\}", r"([0-9]+)")
    match = re.fullmatch(pattern, url)
    if match:
        return match.group(1)
    # R03 US2 and actual 2026-12-26 CREATE/UPDATE navigation: both
    # successful write_update.php responses land on this detail route with the
    # exact board and ID plus default presentation/search parameters.
    if template == PLAYA.detail:
        u=urlsplit(url)
        q=parse_qs(u.query,keep_blank_values=True)
        if ((u.scheme,u.netloc,u.path,u.fragment)!=("https","hiphopplaya.com","/g2/bbs/board.php","")
                or q.get("bo_table")!=["advertise"] or len(q.get("wr_id",[]))!=1
                or not re.fullmatch(r"[0-9]+",q["wr_id"][0])):
            return None
        ident=q["wr_id"][0]
        observed={"bo_table":["advertise"],"wr_id":[ident],"first_view":["yes"],
                  "page":["0","0"],"sca":[""],"sfl":[""],"stx":[""],"sst":[""],
                  "sod":[""],"spt":["0"],"mode":[""]}
        if q==observed:
            return ident
        if (set(q)<={"bo_table","wr_id","mode","first_view","page"}
                and q.get("mode",[""])==[""] and q.get("first_view",["yes"])==["yes"]
                and q.get("page",[""]) in ([""],["0"],["1"])):
            return ident
    return None



class _SaveScripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.inside=False
        self.scripts=[]

    def handle_starttag(self, tag, attrs):
        if tag=="script" and not dict(attrs).get("src"):
            self.inside=True
            self.scripts.append("")

    def handle_endtag(self, tag):
        if tag=="script":
            self.inside=False

    def handle_data(self, data):
        if self.inside:
            self.scripts[-1]+=data


def _playa_js_url(value):
    # Live owner links encode ampersands as JavaScript hex escapes. Decode
    # only URL separators, never arbitrary script or arbitrary escaped bytes.
    return (unescape(value).replace(r"\x26","&")
            .replace(r"\u0026","&").replace(r"\/","/"))


def _playa_script_target(body):
    """Only literal, same-board navigation in the write response, not page text.

    Never execute or retain response scripts. A fresh readback still must match.
    """
    if len(body)>256_000:
        return None
    parser=_SaveScripts()
    parser.feed(body)
    # Exact navigation forms used by ordinary form responses. A conflicting or
    # non-detail destination prevents this fallback.
    pattern=r"\s*(?:alert\(\s*(?:'[^'\r\n]*'|\"[^\"\r\n]*\")\s*\)\s*;\s*)?(?:(?:window\.|document\.)?location(?:\.href)?\s*=\s*(['\"])([^'\"\r\n]+)\1|(?:window\.)?location\.(?:replace|assign)\s*\(\s*(['\"])([^'\"\r\n]+)\3\s*\))\s*;?\s*"
    targets=[]
    for script in parser.scripts:
        match=re.fullmatch(pattern,script)
        if match:
            url=urljoin(_PLAYA_SAVE,_playa_js_url(match.group(2) or match.group(4)))
            targets.append(_id(PLAYA.detail,url))
        elif re.search(r"\blocation\b",script):
            return None
    return targets[0] if targets and None not in targets and len(set(targets))==1 else None


def _bind(template, ident):
    if not re.fullmatch(r"[0-9]+", ident):
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return template.replace("{postId}", ident).replace("{id}", ident)


def _actions(reference, template, selector, kind):
    return [action for page in reference.get("pages", []) if page.get("page_url")==template
            for item in page.get("items", []) if item.get("locator",{}).get("fixed")==selector
            for action in item.get("actions", []) if action.get("type")==kind]


def _require_action(reference, template, selector, kind, purpose=None):
    actions = _actions(reference, template, selector, kind)
    if purpose is not None:
        actions = [a for a in actions if a.get("effect",{}).get("operation")==purpose.value]
    if len(actions)!=1:
        raise WritePlanRejected("reference_operation_missing")
    return actions[0]


@dataclass(frozen=True)
class BoardPlan:
    route: BoardRoute
    target_url: str | None
    purpose: Purpose
    base: str
    rows: tuple


def compile_board_plan(command, reference, origin):
    route=ROUTES[origin]
    if (reference.get("version")!=command.reference_version or
        tuple(command.expected_effects)!=(f"EXTERNAL_{command.purpose.value}",)):
        raise WritePlanRejected("approved_effect_mismatch")
    purpose=command.purpose
    if purpose is Purpose.CREATE and isinstance(command.target,CreateTarget):
        target=None; base=route.create
    elif purpose in (Purpose.UPDATE,Purpose.DELETE) and isinstance(command.target,LinkedDetail):
        target=command.target.url
        if _id(route.detail,target) is None:
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        base=route.edit if purpose is Purpose.UPDATE else route.delete
    else:
        raise WritePlanRejected("purpose_not_writable")
    if purpose is Purpose.DELETE:
        if command.inputs:
            raise WritePlanRejected("approved_input_invalid")
        action=_require_action(reference,base,"css=button.ab-btn[type=submit]" if route.origin == LE.origin else "dialog=confirm","CLICK",purpose)
        _require_action(reference,route.detail,route.owner_delete,"CLICK")
        return BoardPlan(route,target,purpose,base,())
    pairs = command.locator_bindings
    if pairs:
        from app.services.reference.rebinding import _supported_selector
        seen_pages = set()
        for page_url,before,after in pairs:
            if (page_url not in {route.create,route.edit} or before != route.title or not _supported_selector(after)
                    or page_url in seen_pages or _actions(reference,page_url,before,"INPUT")
                    or len(_actions(reference,page_url,after,"INPUT")) != 1):
                raise WritePlanRejected("approved_input_reference_mismatch")
            seen_pages.add(page_url)
        replacement = next((after for page_url,before,after in pairs if page_url==base),None)
        if replacement is not None:
            route=replace(route,title=replacement)
    action=_require_action(reference,base,route.submit,"CLICK",purpose)
    if action.get("to")!=route.detail:
        raise WritePlanRejected("reference_result_check_missing")
    allowed={route.title,route.body,route.category}
    if route.origin == LE.origin:
        allowed |= {'css=[name="tags"]','css=[name="status"]','css=[name="extra_vars1"]'}
    seen=set(); rows=[]
    for item in command.inputs:
        binding=item.get("binding") or {}; selector=binding.get("locator"); val=item.get("value")
        if binding.get("page_url")!=base or binding.get("locator_kind")!="fixed" or selector not in allowed or selector in seen or not isinstance(val,str) or not val.strip():
            raise WritePlanRejected("approved_input_reference_mismatch")
        action=_require_action(reference,base,selector,"INPUT")
        if action.get("value_type") not in ("string",None):
            raise WritePlanRejected("approved_input_invalid")
        for c in action.get("constraints") or []:
            if c.get("kind")=="value_choices":
                choices={str(v.get("value",v.get("label"))) for v in c["value"]["values"]}
                if val not in choices:
                    raise WritePlanRejected("approved_input_invalid")
            if c.get("kind")=="string_length" and not c["value"].get("min",0)<=len(val)<=c["value"].get("max",10**9):
                raise WritePlanRejected("approved_input_invalid")
        if route.origin == PLAYA.origin and selector==route.body:
            from app.services.lesson.playa_html import sanitize_playa_markup
            markup=sanitize_playa_markup(val)
            # Reading and previewing image references is not yet equivalent to
            # a verified platform upload. Keep the live write boundary closed.
            if not _safe_playa_html(val) or markup is None or markup.images:
                raise WritePlanRejected("approved_input_invalid")
        previous=item.get("expected_previous")
        if purpose is Purpose.UPDATE and not isinstance(previous,str):
            raise WritePlanRejected("approved_input_invalid")
        seen.add(selector); rows.append((item["field_id"],selector,val,previous))
    if purpose is Purpose.CREATE and not {route.title,route.body,route.category}<=seen:
        raise WritePlanRejected("required_create_input_missing")
    if purpose is Purpose.UPDATE and not seen:
        raise WritePlanRejected("approved_input_invalid")
    return BoardPlan(route,target,purpose,base,tuple(rows))


def _safe_playa_html(value):
    from app.services.lesson.playa_html import safe_playa_html
    return safe_playa_html(value)


def _playa_write_html(page, route, value):
    if not _safe_playa_html(value):
        raise WritePlanRejected("approved_input_invalid")
    _editor(page, route.body)
    # TinyMCE's documented content API synchronizes its backing textarea.
    ok=page.evaluate("""html=>{
        const ed=window.tinymce?.get('editor');
        if(!ed || !ed.getBody() || ed.getBody().ownerDocument.defaultView.frameElement?.id!=='editor_ifr') return false;
        ed.setContent(html);
        ed.save();
        return true;
    }""",value)
    if not ok:
        raise WritePlanRejected("reference_locator_unresolved")



def _unique(page, selector):
    control=page.locator(execution_selector(selector))
    if control.count()!=1:
        raise WritePlanRejected("reference_locator_unresolved")
    return control


def _editor(page, selector):
    frame=_unique(page,selector).content_frame
    node=frame.locator("body[contenteditable=true]")
    if node.count()!=1 or not node.is_visible():
        raise WritePlanRejected("reference_locator_unresolved")
    return node


def _playa_draft_markers(page):
    # Do not click delete/restore or write to the shared autosave slot.
    # The live editor displays this marker for an earlier saved draft.
    marker = page.get_by_text(re.compile(r"\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s*에 저장된 글이 있습니다\."))
    delete = page.get_by_role("button", name="임시 저장된 글 삭제")
    marker_count = marker.count()
    delete_count = delete.count()
    def visible_count(locator,count):
        # Only the marker counts are diagnostic; a passive marker is not a
        # write failure. No timestamp, text, draft contents or IDs are logged.
        try:
            return sum(locator.nth(i).is_visible() for i in range(count))
        except PlaywrightError:
            return None
    return marker_count,delete_count,visible_count(marker,marker_count),visible_count(delete,delete_count)


def _playa_has_existing_draft(page):
    marker_count,delete_count,*_ = _playa_draft_markers(page)
    return marker_count > 0 or delete_count > 0


def _playa_published_values(page, route):
    """Current owned detail values, used only if an autosave marker is present."""
    from app.adapters.browser.playa_detail import public_playa_category, public_playa_body_markup
    title=page.locator("#writeSubject")
    body=page.locator("#resContents")
    # Use the same pinned category read as W02, including the owner-only
    # closed category menu observed in the native board detail.
    category=page.locator("#view_Contents .view_ca_link, #view_Contents .view_ca_slot .category-admin__current")
    fallback=category.inner_text().strip() if category.count()==1 else None
    category_value=public_playa_category(page,fallback)
    if (title.count()!=1 or not title.is_visible() or body.count()!=1
            or not body.is_visible() or not category_value):
        _LOG.warning("playa_published_form_unavailable title_visible=%s body_visible=%s category_present=%s",
                     title.count()==1 and title.is_visible(),body.count()==1 and body.is_visible(),bool(category_value))
        return None
    native_title=(title.text_content() or "").strip()
    native_body=public_playa_body_markup(body.evaluate("n=>n.innerHTML"))
    if not native_title or not native_body:
        return None
    return {route.title:native_title,route.body:native_body,route.category:category_value}


def _playa_draft_form_matches(page, plan, published):
    """Never restore/delete a draft or submit a stale draft into a real post."""
    route=plan.route
    if plan.purpose is Purpose.CREATE:
        # An unrelated passive marker is fine. Refuse a restored draft with
        # actual content; an empty TinyMCE placeholder is not draft content.
        return (_read(page,route,route.title)==""
                and _read(page,route,route.body) in {"","<br>","<p><br></p>",
                    '<p><br data-mce-bogus="1"></p>'})
    if published is None:
        return False
    checks={name:_board_read_matches(page,route,selector,published[selector]) for name,selector in (
        ("title",route.title),("body",route.body),("category",route.category))}
    if not all(checks.values()):
        _LOG.warning("playa_draft_form_mismatch title_matches=%s body_matches=%s category_matches=%s",
                     checks["title"],checks["body"],checks["category"])
    return all(checks.values())


def _radio_group(page, selector):
    group = page.locator(execution_selector(selector))
    if group.count() > 0 and group.evaluate_all(
        "nodes => nodes.every(n => n.tagName === 'INPUT' && n.type === 'radio')"
    ):
        return group
    return None


def _read(page, route, selector, expected=None):
    if selector==route.body:
        node=_editor(page,selector)
        if route.origin == PLAYA.origin:
            return node.evaluate("n=>n.innerHTML").strip()
        return node.inner_text().replace("\r\n","\n").strip()
    radios = _radio_group(page, selector)
    if radios is not None:
        selected = radios.evaluate_all("nodes => nodes.filter(n => n.checked).map(n => n.value)")
        if len(selected) > 1:
            raise WritePlanRejected("reference_locator_unresolved")
        return selected[0] if selected else ""
    control=_unique(page,selector)
    value=control.input_value().strip()
    if expected is not None and value!=expected and control.evaluate("n=>n.tagName")=="SELECT":
        label=control.evaluate("n=>n.selectedOptions[0]?.textContent?.trim() || null")
        if label==expected:
            return label
    return value


def _validate_owner_link(page, route, reference, target, purpose):
    ident=_id(route.detail,target)
    selector=route.owner_edit if purpose is Purpose.UPDATE else route.owner_delete
    _require_action(reference,route.detail,selector,"CLICK")
    control=_unique(page,selector)
    if not control.is_visible():
        raise WritePlanRejected("reference_locator_unresolved")
    if route.origin == PLAYA.origin and purpose is Purpose.DELETE:
        # Validate the exact target embedded in the native owner delete action.
        # A different ID or unfamiliar action shape cannot be confirmed.
        href=control.get_attribute("href") or ""
        match=re.fullmatch(r"javascript:del\((['\"])([^'\"]+)\1\);?",href)
        if match is None:
            raise WritePlanRejected("reference_dialog_path_unresolved")
        url=urlsplit(urljoin(target,_playa_js_url(match.group(2))))
        params=parse_qs(url.query)
        if (url.scheme!="https" or url.netloc!="hiphopplaya.com"
                or url.path!="/g2/bbs/delete.php" or params.get("bo_table")!=["advertise"]
                or params.get("wr_id")!=[ident]):
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        return control
    expected=_bind(route.edit if purpose is Purpose.UPDATE else route.delete,ident)
    actual=control.evaluate("a => a.href")
    if actual!=expected and not (route.origin == PLAYA.origin and purpose is Purpose.UPDATE and _playa_edit_matches(actual,expected)):
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return control


def _playa_listing_matches(actual):
    """Accept the exact board and the observed delete-return pagination only."""
    a=urlsplit(actual)
    if (a.scheme,a.netloc,a.path,a.fragment)!=("https","hiphopplaya.com","/g2/bbs/board.php",""):
        return False
    q=parse_qs(a.query,keep_blank_values=True)
    return q=={"bo_table":["advertise"]} or q=={"bo_table":["advertise"],"page":["0","0"],"mode":[""]}


def _playa_edit_matches(actual, expected):
    if actual==expected:
        return True
    # Observed owner link includes only these empty presentation parameters.
    a,b=urlsplit(actual),urlsplit(expected)
    base=parse_qs(b.query,keep_blank_values=True)
    return ((a.scheme,a.netloc,a.path,a.fragment)==(b.scheme,b.netloc,b.path,b.fragment)
            and parse_qs(a.query,keep_blank_values=True)=={**base,"page":[""],"mode":[""]})


def _board_read_matches(page,route,selector,expected):
    actual=_read(page,route,selector,expected.strip())
    if route.origin == PLAYA.origin and selector==route.body:
        from app.services.lesson.playa_html import comparable_playa_html
        return comparable_playa_html(actual)==comparable_playa_html(expected)
    return actual==expected.strip()


def _wait_edit(page,route,target,timeout):
    expected=_bind(route.edit,_id(route.detail,target))
    if route.origin == PLAYA.origin:
        page.wait_for_url(lambda url: _playa_edit_matches(url,expected),timeout=timeout)
    else:
        page.wait_for_url(expected,timeout=timeout)


def _wait_playa_editor(page, route, timeout):
    # URL readiness is not editor readiness, including the second load after save.
    page.locator(execution_selector(route.body)).wait_for(state="visible", timeout=timeout)
    page.frame_locator(execution_selector(route.body)).locator("body[contenteditable=true]").wait_for(state="visible", timeout=timeout)
    page.wait_for_function("() => !!window.tinymce?.get('editor')?.getBody()", timeout=timeout)



def _playa_delete_readback(page,route,target,timeout_ms):
    """One bounded, independent GET re-observation on transient navigation failure.

    Do not retry the DELETE, accept another confirmation, or reinterpret a
    contradictory detail page as absence. A fresh exact-target request is needed.
    """
    deadline=time.monotonic()+timeout_ms/1000
    for _ in range(2):
        remaining=int((deadline-time.monotonic())*1000)
        if remaining<=0:
            return False
        try:
            response=page.goto(target,wait_until="domcontentloaded",timeout=remaining)
            if response is not None and response.status in (404,410):
                return (_id(route.detail,response.url)==_id(route.detail,target)
                        and _id(route.detail,page.url)==_id(route.detail,target))
            if (response is None or response.status!=200 or not _playa_listing_matches(response.url)
                    or not _playa_listing_matches(page.url)):
                return False
            remaining=max(1,int((deadline-time.monotonic())*1000))
            page.locator("#list_table").wait_for(state="visible",timeout=remaining)
            return (_playa_listing_matches(page.url) and page.locator("#list_table").count()==1
                    and page.locator("#writeSubject").count()==0 and page.locator("#resContents").count()==0
                    and not any(_id(route.detail,link)==_id(route.detail,target)
                        for link in page.locator("#list_table a.list_subject_a").evaluate_all("nodes=>nodes.map(n=>n.href)")))
        except PlaywrightError:
            # The navigation may have been superseded by the successful delete's
            # redirect. Only repeat the exact safe read once within the deadline.
            continue
    return False

def _playa_delete_owned_readback(page, reference, target):
    """Verify absence only from a complete, authenticated owner-list observation.

    Called after the exact owned target and delete confirmation were verified.
    Partial/blocked listings and contradictory target presence never prove deletion.
    """
    from app.adapters.browser.board_read import read_playa_own
    from app.ports.external import ObservationStatus

    try:
        status, items = read_playa_own(page, reference)
    except PlaywrightError:
        return None
    ident = _id(PLAYA.detail, target)
    if ident is None:
        return None
    if any(_id(PLAYA.detail, item.get("url", "")) == ident for item in items):
        return False
    if status is not ObservationStatus.CONFIRMED:
        return None
    return True


def execute_board_page(page, plan, command, reference, settings, *, resolve_save=None):
    """One dedicated action page in the isolated browser, closed by its caller."""
    route=plan.route; touched=False; result_url=plan.target_url
    # Page-level gate keeps autosave and other side writes out of the input phase.
    write_permit={"armed":False,"used":False}
    save_response={"status":None,"target":None,"response":None,"navigation_ids":set()}
    stage="page_access"
    is_playa_write=route.origin == PLAYA.origin and plan.purpose is not Purpose.DELETE
    submit_started=False
    dialog_attached=False
    published=None
    def observe_dialog(dialog):
        # A native alert can precede or accompany an actual successful save.
        # Acknowledge an alert normally, dismiss unexpected confirmations, and
        # never use the alert text itself as effect or non-effect evidence.
        if dialog.type == "alert" and "\uc2e4\uba85 \uc815\ubcf4\uac00 \uc785\ub825\ub418\uc9c0 \uc54a\uc558\uc2b5\ub2c8\ub2e4" in dialog.message:
            _LOG.warning("playa_submit_notice claim=%s real_name_notice_present=true",command.claim_record_id)
        dialog.dismiss()
    def observe_save_response(response):
        if not write_permit["used"] or response.url != _PLAYA_SAVE or response.request.method != "POST":
            return
        save_response["status"]=response.status
        save_response["response"]=response
        # Only a response-bound redirect to the exact board/ID can identify
        # an object without a completed browser navigation. Never read cookies,
        # response bodies, request payloads, or log arbitrary URLs.
        if response.status in (302,303):
            try:
                location=response.header_value("location")
                if location:
                    save_response["target"]=_id(route.detail,urljoin(_PLAYA_SAVE,location))
            except (PlaywrightError,ValueError):
                pass
    def observe_result_navigation(frame):
        if frame==page.main_frame and write_permit["used"] and save_response["status"] is not None:
            ident=_id(route.detail,frame.url)
            if ident is not None:
                save_response["navigation_ids"].add(ident)

    def response_target():
        # HTTP 200 form-response scripts can provide the exact target even if
        # the browser never completes its redirect. Do not log response text.
        if save_response["status"]==200 and save_response["target"] is None:
            try:
                response=save_response["response"]
                if response.request.is_navigation_request() and response.request.frame==page.main_frame:
                    save_response["target"]=_playa_script_target(response.text())
            except (PlaywrightError,ValueError,TypeError):
                pass
        return save_response["target"]
    def form_write_gate(r):
        req=r.request
        if req.method in ("GET","HEAD","OPTIONS"):
            parts=urlsplit(req.url)
            if parts.hostname == "hiphopplaya.com" and parts.path in {
                "/g2/bbs/write_update.php", "/g2/bbs/delete.php",
                "/g2/bbs/ajax.autosave.php", "/g2/bbs/ajax.autosave_delete.php",
            }:
                r.abort()
            else:
                r.fallback()
        elif (write_permit["armed"] and not write_permit["used"]
              and req.method=="POST" and req.url==_PLAYA_SAVE and req.frame==page.main_frame):
            write_permit["used"]=True
            r.fallback()
        else:
            r.abort()
    if is_playa_write:
        page.route("**/*",form_write_gate)
        page.on("response",observe_save_response)
        page.on("framenavigated",observe_result_navigation)
    def evidence(state, reason=None, observed=()):
        if is_playa_write and reason:
            _LOG.warning("playa_write_result claim=%s purpose=%s step=%s admitted=%s response_status=%s redirect_id_present=%s reason=%s",
                      command.claim_record_id,plan.purpose.value,stage,write_permit["used"],
                      save_response["status"],save_response["target"] is not None,reason)
        failure_stage={"page_access":WriteFailureStage.PAGE_ACCESS,
                       "input_element_check":WriteFailureStage.INPUT_ELEMENT_CHECK,
                       "input":WriteFailureStage.INPUT}.get(stage,WriteFailureStage.SAVE)
        return AttemptEvidence(state,command.claim_record_id,url=result_url,
                               reason_code=reason,failure_stage=failure_stage if reason else None,
                               effects=tuple(command.expected_effects) if state is EffectState.CONFIRMED else (),
                               observed=tuple(observed))
    try:
        if plan.target_url:
            resp=page.goto(plan.target_url,wait_until="domcontentloaded")
            reason = page_access_failure(resp.status if resp is not None else None, exact_page=page.url == plan.target_url)
            if reason is not None:
                return evidence(EffectState.NOT_REACHED, reason)
            stage="input_element_check"
            link=_validate_owner_link(page,route,reference,plan.target_url,plan.purpose)
            if plan.purpose is Purpose.DELETE:
                # Permanently deleting a real board post requires separate user approval
                # at the product's execution gate; this path is not live-supported yet.
                if route.origin == PLAYA.origin:
                    accepted=[]
                    def confirm(dialog):
                        if dialog.type=="confirm" and not accepted:
                            accepted.append(True)
                            dialog.accept()
                        else:
                            dialog.dismiss()
                    page.once("dialog",confirm)
                    stage="save"
                    touched=True
                    try:
                        link.click()
                        page.wait_for_url(_playa_listing_matches,timeout=settings.navigation_timeout_ms)
                    except PlaywrightError:
                        if not accepted:
                            return evidence(EffectState.UNKNOWN,"response_lost")
                    if not accepted:
                        return evidence(EffectState.UNKNOWN,"response_lost")
                    # A complete authenticated owner list is stronger evidence than
                    # a public-board page. The same independent W02 reader proved
                    # absence after an actual deletion response was lost.
                    owner_absence = _playa_delete_owned_readback(page, reference, plan.target_url)
                    if owner_absence is True:
                        return evidence(EffectState.CONFIRMED)
                    if owner_absence is False:
                        return evidence(EffectState.UNKNOWN, "save_unconfirmed")
                    return evidence(EffectState.CONFIRMED) if _playa_delete_readback(page,route,plan.target_url,settings.navigation_timeout_ms) else evidence(EffectState.UNKNOWN,"response_lost")
                else:
                    link.click()
                    page.wait_for_url(_bind(route.delete,_id(route.detail,plan.target_url)),timeout=settings.navigation_timeout_ms)
                    effect=_unique(page,"css=button.ab-btn[type=submit]")
                    if not effect.is_visible() or not effect.is_enabled():
                        return evidence(EffectState.NOT_REACHED,"structure_changed")
                    stage="save"
                    touched=True; effect.click()
                    page.wait_for_url("https://hiphople.com/market",timeout=settings.navigation_timeout_ms)
                r=page.goto(plan.target_url,wait_until="domcontentloaded")
                if r is not None and r.status in (404,410):
                    return evidence(EffectState.CONFIRMED)
                return evidence(EffectState.UNKNOWN,"response_lost")
            if route.origin == PLAYA.origin:
                # Get exact owned-post values before entering the editor. This
                # does not mutate or restore the account's separate draft.
                page.wait_for_load_state("load",timeout=8_000)
                published=_playa_published_values(page,route)
            link.click()
            _wait_edit(page,route,plan.target_url,settings.navigation_timeout_ms)
        else:
            response=page.goto(plan.base,wait_until="domcontentloaded")
            reason = page_access_failure(response.status if response is not None else None, exact_page=page.url == plan.base)
            if reason is not None:
                return evidence(EffectState.NOT_REACHED, reason)
        if route.origin == PLAYA.origin:
            page.wait_for_load_state("load")
            # Wait for the editor before checking whether the actual form is
            # blank (CREATE) or still contains the exact owned post (UPDATE).
            # The page gate already denies autosave and draft deletion requests.
            stage="input_element_check"
            _wait_playa_editor(page,route,settings.navigation_timeout_ms)
            marker_count,delete_count,visible_markers,visible_delete = _playa_draft_markers(page)
            if marker_count > 0 or delete_count > 0:
                matches=_playa_draft_form_matches(page,plan,published)
                _LOG.info("playa_draft_precondition claim=%s purpose=%s marker_count=%s delete_control_count=%s visible_marker_count=%s visible_delete_control_count=%s form_matches=%s",
                          command.claim_record_id,plan.purpose.value,marker_count,delete_count,visible_markers,visible_delete,matches)
                if not matches:
                    return evidence(EffectState.NOT_REACHED, "precondition_failed")
        # Verify every prior value before touching any field.
        for _,selector,value,previous in plan.rows:
            if previous is not None and not _board_read_matches(page,route,selector,previous):
                return evidence(EffectState.NOT_REACHED,"structure_changed")
        stage="input"
        for _,selector,value,previous in plan.rows:
            touched=True  # board editors may auto-save drafts before submit
            if selector==route.body:
                if route.origin == PLAYA.origin:
                    _playa_write_html(page,route,value)
                else:
                    node=_editor(page,selector)
                    node.fill(value)
            else:
                radios = _radio_group(page, selector)
                if radios is not None:
                    matches = radios.evaluate_all("(nodes, value) => nodes.map((n,i) => n.value === value ? i : -1).filter(i => i >= 0)", value)
                    if len(matches) != 1:
                        return evidence(EffectState.UNKNOWN,"structure_changed")
                    control = radios.nth(matches[0])
                    if not control.is_enabled() or not control.is_visible():
                        return evidence(EffectState.UNKNOWN,"structure_changed")
                    control.check()
                    if _read(page, route, selector, value.strip()) != value.strip():
                        return evidence(EffectState.UNKNOWN,"structure_changed")
                    continue
                control=_unique(page,selector)
                if not control.is_enabled():
                    return evidence(EffectState.UNKNOWN if touched else EffectState.NOT_REACHED,"structure_changed")
                if control.evaluate("n=>n.tagName")== "SELECT":
                    try:control.select_option(value=value)
                    except PlaywrightError:control.select_option(label=value)
                else:control.fill(value)
            if not _board_read_matches(page,route,selector,value):
                return evidence(EffectState.UNKNOWN if touched else EffectState.NOT_REACHED,"structure_changed")
        submit=resolve_save(page,route.submit) if resolve_save is not None else _unique(page,route.submit)
        if not submit.is_enabled() or not submit.is_visible():
            return evidence(EffectState.UNKNOWN if touched else EffectState.NOT_REACHED,"structure_changed")
        if route.origin == PLAYA.origin:
            form=submit.evaluate("""(n,titleSelector)=>({action:n.form?.action||null, explicit:n.form?.getAttribute('action')??null,
                name:n.form?.name, method:n.form?.method, onsubmit:n.form?.getAttribute('onsubmit'),
                fields:!!(n.form?.querySelector(titleSelector)&&n.form?.querySelector('#editor'))})""", route.title.removeprefix("css="))
            # The live form has no action attribute and sets write_update.php in
            # fwrite_submit. The page gate below only permits that exact POST,
            # even if the dynamic handler attempts a different destination.
            dynamic=(form["explicit"] is None and form["action"]==page.url
                     and form["name"]=="fwrite" and form["method"]=="post"
                     and form["onsubmit"]=="return fwrite_submit(this);" and form["fields"])
            if form["action"]!="https://hiphopplaya.com/g2/bbs/write_update.php" and not dynamic:
                return evidence(EffectState.NOT_REACHED,"reference_result_check_missing")
            write_permit["armed"]=True
        stage="submit"
        if is_playa_write:
            page.on("dialog",observe_dialog)
            dialog_attached=True
        touched=True
        submit_started=True
        try:
            submit.click()
        except PlaywrightError:
            # A navigation exception can occur before an asynchronously delayed
            # save receipt is observed. Continue bounded verification once,
            # never click again and never infer failed publication from a dialog.
            if not is_playa_write:
                raise
        stage="result_navigation"
        # Same post ID, regardless of the observed cosmetic query suffix.
        try:
            page.wait_for_url(lambda u: (_id(route.detail,u) is not None and
                               (not plan.target_url or _id(route.detail,u)==_id(route.detail,plan.target_url))),
                              timeout=settings.navigation_timeout_ms)
            ident=_id(route.detail,page.url)
        except PlaywrightError:
            # The server-provided redirect is tied to this attempt's one POST.
            # A missing response or a later independent observation is insufficient.
            if not is_playa_write or (response_target() is None and len(save_response["navigation_ids"])!=1):
                raise
            ident=save_response["target"] or next(iter(save_response["navigation_ids"]))
        # A committed redirect can be observed before page.url catches up.
        # Use the response-bound ID, never an uncorrelated listing search.
        if is_playa_write:
            candidate=response_target()
            if ident is None:
                ident=candidate or (next(iter(save_response["navigation_ids"])) if len(save_response["navigation_ids"])==1 else None)
        if ident is None or (plan.target_url and ident!=_id(route.detail,plan.target_url)):
            return evidence(EffectState.UNKNOWN,"response_lost")
        if is_playa_write and (not write_permit["used"] or save_response["status"] is None
                or not 200<=save_response["status"]<400
                or (save_response["target"] is not None and save_response["target"]!=ident)
                or (save_response["navigation_ids"] and save_response["navigation_ids"]!={ident})):
            return evidence(EffectState.UNKNOWN,"response_lost")
        result_url=_bind(route.detail,ident)
        stage="result_detail"
        response=page.goto(result_url,wait_until="domcontentloaded")
        if is_playa_write and (response is None or response.status!=200 or _id(route.detail,page.url)!=ident):
            return evidence(EffectState.UNKNOWN,"save_unconfirmed")
        link=_validate_owner_link(page,route,reference,result_url,Purpose.UPDATE)
        link.click()
        stage="result_readback"
        _wait_edit(page,route,result_url,settings.navigation_timeout_ms)
        if is_playa_write:
            _wait_playa_editor(page,route,settings.navigation_timeout_ms)
        observed=[]
        for field,selector,value,_ in plan.rows:
            if not _board_read_matches(page,route,selector,value):
                return evidence(EffectState.UNKNOWN,"save_unconfirmed")
            observed.append(ObservedField(field,FieldState.PRESENT,value,
                    f"browser:{command.target.platform_id}:{command.claim_record_id}:board-readback:{field}"))
        return evidence(EffectState.CONFIRMED,observed=observed)
    except (PlaywrightError,WritePlanRejected,ValueError,TypeError):
        # Before a PLAYA submit the exact gate excludes writes. After starting
        # submit, absence of a receipt or an alert is not proof of non-effect;
        # conservatively hold UNKNOWN for independent reconciliation, no retry.
        possible_effect=(write_permit["used"] or submit_started) if is_playa_write else touched
        return evidence(EffectState.UNKNOWN if possible_effect else EffectState.NOT_REACHED,
                        "response_lost" if possible_effect else "structure_changed")
    finally:
        if is_playa_write:
            # Close the permit before releasing observation listeners. Keep the
            # disarmed page guard until the dedicated action page is closed by
            # its caller, so a delayed script cannot escape after our outcome.
            write_permit["armed"]=False
            if dialog_attached:
                page.remove_listener("dialog",observe_dialog)
            page.remove_listener("response",observe_save_response)
            page.remove_listener("framenavigated",observe_result_navigation)
