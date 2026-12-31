"""Normal Prompie curriculum form, separate from shared profile/service settings.

A service-scoped creation uses the exact authenticated add link and a new lesson
ID in the returned list. A targeted edit/delete uses the already approved ID,
never a title match alone. Current support remains disabled until live writes
and price semantics are reviewed.
"""
from dataclasses import dataclass
import logging
import re
from urllib.parse import quote, urlsplit, parse_qs

from playwright.sync_api import Error as PlaywrightError
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, WriteFailureStage
from app.ports.types import CreateTarget, LinkedDetail, Purpose
from app.adapters.browser.navigation import page_access_failure
from app.adapters.browser.write_plan import WritePlanRejected

ORIGIN="https://prompie.com"
LIST=ORIGIN+"/partners/profile/me/service-intro/?service_code={service_code}"
ADD=ORIGIN+"/partners/profile/me/service-intro/{service_code}/lesson/add/"
EDIT=ORIGIN+"/partners/profile/me/lesson/{lessonId}/"
PRICE=ORIGIN+"/partners/profile/me/lesson-price/"
DELETE_API=ORIGIN+"/api/partners/profile/me/lesson/{lessonId}/"
ROW_LINK='#serviceLessonDetail div[id^="lesson"] a.modify-btn'
ADD_LINK='#serviceLessonDetail a[href$="/lesson/add/"]'
ID_RE=re.compile(r"https://prompie[.]com/partners/profile/me/lesson/([A-Za-z0-9_-]{1,80})/")
SCALARS=("title","purpose","level","location","period","description")
DURATION="select.price-time-input"
PRICE_INPUT="input.price-price-input"
STAGE_TITLE="input.step-title-input"
STAGE_TEXT="textarea.step-text-input"


@dataclass(frozen=True)
class PrompiePlan:
    operation: Purpose
    service_code: str
    target_url: str | None
    rows: tuple
    price_rows: tuple
    stages: tuple
    previous: dict


def _has(reference,page,selector,kind,operation=None):
    matches=[a for pg in reference.get("pages",[]) if pg.get("page_url")==page
             for item in pg.get("items",[]) if item.get("locator",{}).get("fixed")==selector
             for a in item.get("actions",[]) if a.get("type")==kind
             and (operation is None or a.get("effect",{}).get("operation")==operation.value)]
    return len(matches)==1


def compile_prompie_plan(command,reference,service_code):
    if reference.get("version")!=command.reference_version or tuple(command.expected_effects)!=(f"EXTERNAL_{command.purpose.value}",):
        raise WritePlanRejected("approved_effect_mismatch")
    if not isinstance(service_code,str) or not re.fullmatch(r"[A-Za-z0-9가-힣_-]{1,80}",service_code):
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    op=command.purpose
    if op is Purpose.CREATE and isinstance(command.target,CreateTarget):target=None;base=ADD
    elif op in (Purpose.UPDATE,Purpose.DELETE) and isinstance(command.target,LinkedDetail) and ID_RE.fullmatch(command.target.url):
        target=command.target.url;base=EDIT
    else:raise WritePlanRejected("purpose_not_writable")
    if op is Purpose.DELETE:
        if command.inputs:raise WritePlanRejected("approved_input_invalid")
        pattern='dialog=confirm:[{lessonTitle}] 레슨을 삭제 하시겠습니까?'
        if not any(pg.get("page_url")==PRICE and any(
            item.get("locator",{}).get("pattern")==pattern and any(a.get("type")=="CLICK" and a.get("effect",{}).get("operation")=="DELETE" for a in item.get("actions",[]))
            for item in pg.get("items",[])) for pg in reference.get("pages",[])):
            raise WritePlanRejected("reference_dialog_path_unresolved")
        return PrompiePlan(op,service_code,target,(),(),(),{})
    if not _has(reference,base,"css=#save-lesson","CLICK",op):
        raise WritePlanRejected("reference_operation_missing")
    rows={};previous={}
    for row in command.inputs:
        binding=row.get("binding") or {}; field=row.get("field_id"); selector=binding.get("locator"); val=row.get("value")
        if binding.get("page_url")!=base or binding.get("locator_kind")!="fixed" or not isinstance(field,str):
            raise WritePlanRejected("approved_input_reference_mismatch")
        if selector in rows or not _has(reference,base,selector,"INPUT"):
            raise WritePlanRejected("approved_input_reference_mismatch")
        if op is Purpose.UPDATE:
            if "expected_previous" not in row:raise WritePlanRejected("approved_input_invalid")
            previous[field]=row["expected_previous"]
        rows[selector]=(field,val)
    scalar_bindings={f'css=input[name="{k}"]' if base==ADD else f"css=#id_{k}":k for k in SCALARS if k!="description"}
    moved_title=None
    if command.locator_bindings and op is Purpose.CREATE:
        from app.services.reference.rebinding import _supported_selector
        if len(command.locator_bindings)!=1:
            raise WritePlanRejected("approved_input_reference_mismatch")
        page_url,before,after=command.locator_bindings[0]
        if (page_url!=ADD or before!='css=input[name="title"]' or not _supported_selector(after)
                or not after.startswith("css=") or _has(reference,ADD,before,"INPUT")
                or not _has(reference,ADD,after,"INPUT")):
            raise WritePlanRejected("approved_input_reference_mismatch")
        if base==ADD:
            scalar_bindings.pop(before)
            scalar_bindings[after]="title"
            moved_title=after

    scalar_bindings['css=textarea[name="description"]' if base==ADD else 'css=#id_description']="description"
    scalars=[]
    for selector,name in scalar_bindings.items():
        if selector not in rows:
            if op is Purpose.CREATE:raise WritePlanRejected("required_create_input_missing")
            continue
        field,value=rows.pop(selector)
        if not isinstance(value,str) or not value.strip() or len(value)>(10000 if name=="description" else 20):
            raise WritePlanRejected("approved_input_invalid")
        from app.adapters.browser.write_plan import validate_text_length
        validate_text_length(value, [a for pg in reference.get("pages", []) if pg.get("page_url") == base
                                    for item in pg.get("items", []) if item.get("locator", {}).get("fixed") == selector
                                    for a in item.get("actions", [])])
        scalars.append((field,moved_title if name=="title" and moved_title else f'#id_{name}',value))
    if base==ADD:
        choice=rows.pop('css=input[type=radio][name="type"]',None)
        if not choice or choice[1] not in ("private","small_group","big_group"):
            raise WritePlanRejected("approved_input_invalid")
        scalars.append((choice[0],"radio:type",choice[1]))
    else:
        choices=[]
        for i,val in enumerate(("private","small_group","big_group")):
            c=rows.pop(f"css=#id_type_{i}",None)
            if c is None:
                continue
            if type(c[1]) is not bool:raise WritePlanRejected("approved_input_invalid")
            if c[1]:choices.append(val)
            scalars.append((c[0],f"#id_type_{i}",c[1]))
        if choices and len(choices)!=1:raise WritePlanRejected("approved_input_invalid")
        if op is Purpose.CREATE and len(choices)!=1:raise WritePlanRejected("approved_input_invalid")
    def pair(left,right,limit,valid_left,valid_right):
        a=rows.pop("css="+left,None);b=rows.pop("css="+right,None)
        if op is Purpose.CREATE and (not a or not b):raise WritePlanRejected("required_create_input_missing")
        if not a and not b:return None
        av=(a[1] if isinstance(a[1],list) else [a[1]]) if a else []
        bv=(b[1] if isinstance(b[1],list) else [b[1]]) if b else []
        counts=[len(values) for values in (av,bv) if values]
        if (not counts or min(counts)<1 or max(counts)>limit or len(set(counts))>1
                or a and not all(valid_left(x) for x in av)
                or b and not all(valid_right(y) for y in bv)):
            raise WritePlanRejected("approved_input_invalid")
        count=max(counts)
        return (a[0] if a else None,b[0] if b else None,
                tuple((av[i] if av else None,bv[i] if bv else None) for i in range(count)),
                bool(a and isinstance(a[1],list)),bool(b and isinstance(b[1],list)))
    prices=pair(DURATION,PRICE_INPUT,10,
        lambda x:isinstance(x,str) and x in {str(n)+"분" for n in (15,30,45,60,90,120,150,180,240,300)},
        lambda y:isinstance(y,str) and re.fullmatch(r"[0-9]{1,10}",y))
    stages=pair(STAGE_TITLE,STAGE_TEXT,10,
        lambda x:isinstance(x,str) and 1<=len(x)<=50,lambda y:isinstance(y,str) and len(y)<=1000)
    if rows:raise WritePlanRejected("approved_input_invalid")
    return PrompiePlan(op,service_code,target,tuple(scalars),prices,stages,previous)


def _one(page,selector):
    loc=page.locator(selector)
    if loc.count()!=1:raise WritePlanRejected("reference_locator_unresolved")
    return loc


def _links(page):
    _one(page, "#serviceLessonDetail")
    links=page.locator(ROW_LINK).evaluate_all("nodes=>nodes.map(a=>a.href)")
    if any(not ID_RE.fullmatch(url) for url in links) or len(links)!=len(set(links)):
        raise WritePlanRejected("reference_result_readback_missing")
    return set(links)


def _read_value(page,selector):
    if selector=="radio:type":
        return _one(page,'input[name="type"]:checked').input_value()
    control=_one(page,selector)
    if selector.startswith("#id_type_"):return control.is_checked()
    return control.input_value()


def canonical_price_input(value):
    """Normalize only the observed thousands separator, never infer a price."""
    if not isinstance(value, str):
        raise WritePlanRejected("approved_input_invalid")
    if re.fullmatch(r"[0-9]{1,10}", value):
        return value
    if re.fullmatch(r"[1-9][0-9]{0,2}(?:,[0-9]{3})+", value):
        digits = value.replace(",", "")
        if len(digits) <= 10:
            return digits
    raise WritePlanRejected("approved_input_invalid")


def _read_pairs(page,scope,first,second):
    rows=page.locator(scope)
    return [(_one(rows.nth(i),first).input_value(),_one(rows.nth(i),second).input_value()) for i in range(rows.count())]


def execute_prompie_page(page,plan,command,reference,settings, *, permit=None, resolve_save=None):
    result_url=plan.target_url;touched=False
    stage = "owner_list"
    def result(effect,reason=None,fields=()):
        if reason:
            _READ_LOG.info("prompie write stopped operation=%s checkpoint=%s reason=%s effect=%s receipt_status=%s",
                           plan.operation.value, stage, reason, effect.value,
                           permit.get("status") if permit is not None else None)
        return AttemptEvidence(effect,command.claim_record_id,url=result_url,
            effects=tuple(command.expected_effects) if effect is EffectState.CONFIRMED else (),
            observed=tuple(fields),reason_code=reason,failure_stage=WriteFailureStage.SAVE if reason else None)
    list_url=LIST.format(service_code=quote(plan.service_code,safe=""))
    add_url=ADD.format(service_code=quote(plan.service_code,safe=""))
    try:
        response=page.goto(list_url,wait_until="domcontentloaded")
        reason = page_access_failure(response.status if response is not None else None, exact_page=page.url == list_url)
        if reason is not None:
            return result(EffectState.NOT_REACHED, reason)
        page.locator(LIST_SCOPE).wait_for(state="attached", timeout=_READ_SETTLE_MS)
        page.locator(ADD_LINK).wait_for(state="attached", timeout=_READ_SETTLE_MS)
        before=_links(page)
        if plan.operation is Purpose.DELETE:
            stage = "delete_target"
            if plan.target_url not in before:return result(EffectState.NOT_REACHED,"structure_changed")
            ident=ID_RE.fullmatch(plan.target_url).group(1)
            response=page.goto(PRICE,wait_until="domcontentloaded")
            reason = page_access_failure(response.status if response is not None else None, exact_page=page.url == PRICE)
            if reason is not None:
                return result(EffectState.NOT_REACHED, reason)
            control=_one(page,f'.delete-btn[data-lesson-key="{ident}"]')
            title=control.get_attribute("data-lesson-title")
            if not title or not control.is_visible():return result(EffectState.NOT_REACHED,"structure_changed")
            accepted=[]
            def confirm(dialog):
                if dialog.type=="confirm" and dialog.message==f"[{title}] 레슨을 삭제 하시겠습니까?":
                    if permit is not None:
                        permit["url"]=DELETE_API.format(lessonId=ident)
                        permit["method"]="DELETE"
                    accepted.append(True);dialog.accept()
                else:dialog.dismiss()
            page.once("dialog",confirm);touched=True
            stage="delete_receipt"
            try:
                control.click()
            except PlaywrightError:
                # Native confirmation and exact DELETE receipt may survive a click/navigation race.
                if not (accepted and permit is not None and permit["used"] and permit.get("status") in (200,204)):
                    raise
            deadline=__import__("time").monotonic()+settings.navigation_timeout_ms/1000
            while __import__("time").monotonic()<deadline:
                if accepted and (permit is not None and permit["used"] and permit.get("status") in (200,204)
                                 or permit is None and page.locator(f'.delete-btn[data-lesson-key="{ident}"]').count()==0):
                    break
                page.wait_for_timeout(100)
            else:
                possible=permit["used"] if permit is not None else touched
                return result(EffectState.UNKNOWN if possible else EffectState.NOT_REACHED,
                              "response_lost" if possible else "structure_changed")
            if permit is not None and (not permit["used"] or permit.get("status") not in (200,204)):
                return result(EffectState.UNKNOWN if permit["used"] else EffectState.NOT_REACHED,
                              "response_lost" if permit["used"] else "structure_changed")
            stage="delete_owner_list"
            response=page.goto(list_url,wait_until="domcontentloaded")
            if response is None or response.status!=200 or page.url!=list_url:
                return result(EffectState.UNKNOWN,"response_lost")
            _wait_list_controls(page)
            deadline=__import__("time").monotonic()+min(_READ_SETTLE_MS,settings.navigation_timeout_ms)/1000
            while True:
                confirmed=_links(page)==before-{plan.target_url}
                if confirmed or __import__("time").monotonic()>=deadline:
                    break
                page.wait_for_timeout(100)
            return result(EffectState.CONFIRMED if confirmed else EffectState.UNKNOWN,
                          None if confirmed else "response_lost")
        stage = "target_link"
        if plan.operation is Purpose.CREATE:
            link=_one(page,ADD_LINK)
            if link.evaluate("a=>a.href")!=add_url:return result(EffectState.NOT_REACHED,"structure_changed")
        else:
            if plan.target_url not in before:return result(EffectState.NOT_REACHED,"structure_changed")
            ident=ID_RE.fullmatch(plan.target_url).group(1)
            link=_one(page,f'#serviceLessonDetail div[id="lesson{ident}"] a.modify-btn')
            if link.evaluate("a=>a.href")!=plan.target_url:return result(EffectState.NOT_REACHED,"structure_changed")
        link.click();page.wait_for_url(add_url if plan.operation is Purpose.CREATE else plan.target_url,timeout=settings.navigation_timeout_ms)
        stage = "form_ready"
        title_selector=next((after for url,before,after in command.locator_bindings if url==ADD),"#id_title") if plan.operation is Purpose.CREATE else "#id_title"
        _wait_form_controls(page, require_checked=plan.operation is Purpose.UPDATE, title_selector=title_selector)
        pairs=tuple((spec,scope,first,second,add) for spec,scope,first,second,add in (
               (plan.price_rows,".price-element",DURATION,PRICE_INPUT,"a.add-price"),
               (plan.stages,".step-element",STAGE_TITLE,STAGE_TEXT,"a.add-step")) if spec is not None)
        if plan.operation is Purpose.UPDATE:
            for field,selector,_ in plan.rows:
                stage = "previous_field:" + field
                if _read_value(page,selector)!=plan.previous[field]:
                    return result(EffectState.NOT_REACHED,"structure_changed")
            for spec,scope,first,second,_ in pairs:
                left,right,_,left_array,right_array=spec
                stage = "previous_rows:" + (left or right)
                raw=[]
                for idx in range(page.locator(scope).count()):
                    row=page.locator(scope).nth(idx);a=_one(row,first);b=_one(row,second)
                    x=a.evaluate("n=>n.selectedOptions[0]?.textContent?.trim()") if first==DURATION else a.input_value()
                    raw.append((x,canonical_price_input(b.input_value()) if second==PRICE_INPUT else b.input_value()))
                old_left=plan.previous.get(left) if left else None
                old_right=plan.previous.get(right) if right else None
                expected_left=(old_left if left_array else [old_left]) if left else None
                expected_right=(old_right if right_array else [old_right]) if right else None
                if ((left and any(a[0]!=b for a,b in zip(raw,expected_left,strict=True)))
                        or (right and any(a[1]!=b for a,b in zip(raw,expected_right,strict=True)))):
                    return result(EffectState.NOT_REACHED,"structure_changed")

        stage = "row_count"
        for spec,scope,first,second,add in pairs:
            desired=spec[2]; count=page.locator(scope).count()
            if plan.operation is Purpose.UPDATE and count!=len(desired):
                return result(EffectState.NOT_REACHED,"structure_changed")
            if count>len(desired) or count<1:return result(EffectState.NOT_REACHED,"structure_changed")
            while count<len(desired):
                _one(page,add).click()
                if page.locator(scope).count()!=count+1:return result(EffectState.NOT_REACHED,"structure_changed")
                count+=1
        for field,selector,value in plan.rows:
            stage = "set_field:" + field
            if selector=="radio:type":_one(page,f'input[name="type"][value="{value}"]').check()
            elif isinstance(value,bool):
                if value:_one(page,selector).check()
            else:_one(page,selector).fill(value)
        stage = "set_rows"
        for spec,scope,first,second,_ in pairs:
            for index,(x,y) in enumerate(spec[2]):
                row=page.locator(scope).nth(index);a=_one(row,first);b=_one(row,second)
                if x is not None:
                    if first==DURATION:a.select_option(label=x)
                    else:a.fill(x)
                if y is not None:b.fill(y)
        def readback(saved=False):
            evidence=[]
            for field,selector,value in plan.rows:
                if saved and plan.operation is Purpose.CREATE and selector==title_selector:
                    selector="#id_title"  # resulting edit form has its own unchanged role
                if _read_value(page,selector)!=value:return None
                evidence.append((field,value))
            for spec,scope,first,second,_ in pairs:
                left,right,expected,left_array,right_array=spec
                if page.locator(scope).count()!=len(expected):return None
                actual=[]
                for index in range(len(expected)):
                    row=page.locator(scope).nth(index);a=_one(row,first);b=_one(row,second)
                    x=a.evaluate("n=>n.selectedOptions[0]?.textContent?.trim()") if first==DURATION else a.input_value()
                    actual.append((x,canonical_price_input(b.input_value()) if second==PRICE_INPUT else b.input_value()))
                if (left and any(got[0]!=want[0] for got,want in zip(actual,expected,strict=True))) or (
                        right and any(got[1]!=want[1] for got,want in zip(actual,expected,strict=True))):return None
                if left:evidence.append((left,[x for x,_ in actual] if left_array else actual[0][0]))
                if right:evidence.append((right,[y for _,y in actual] if right_array else actual[0][1]))
            return evidence
        stage = "input_readback"
        if readback() is None:return result(EffectState.NOT_REACHED,"structure_changed")
        stage = "save_control"
        save=resolve_save(page,"css=#save-lesson") if resolve_save is not None else _one(page,"#save-lesson")
        if not save.is_enabled():return result(EffectState.NOT_REACHED,"structure_changed")
        if permit is not None:
            # The live native form POSTs to its own exact scoped page. No other
            # non-read request may pass the gate, including during field input.
            expected = add_url if plan.operation is Purpose.CREATE else plan.target_url
            stage = "native_form_contract"
            facts = save.evaluate("n=>({action:n.form?.action,method:n.form?.method,type:n.type})")
            if facts != {"action":expected,"method":"post","type":"submit"}:
                return result(EffectState.NOT_REACHED,"structure_changed")
            permit["url"] = expected
            permit["method"] = "POST"
        stage = "submit"
        touched=True
        if permit is not None:
            stage = "submit_response"
            try:
                with page.expect_response(lambda r: r.request.method=="POST" and r.url==expected,
                                          timeout=settings.navigation_timeout_ms) as saved:
                    save.click()
                response_status=saved.value.status
            except PlaywrightError:
                # The separate claim-bound response listener may have observed the
                # exact POST even if click/navigation raised. Never click again.
                response_status=permit.get("status")
            _READ_LOG.info("prompie write receipt operation=%s status=%s used=%s",
                           plan.operation.value, response_status, permit["used"])
            if not permit["used"] or response_status not in (200,302,303):
                return result(EffectState.UNKNOWN if permit["used"] else EffectState.NOT_REACHED,
                              "response_lost" if permit["used"] else "structure_changed")
            # Receipt + unique fresh owner-list identity + complete form readback.
            # The GET is safe and does not reissue the write. Wait for list hydration.
            stage = "post_save_list"
            response=page.goto(list_url,wait_until="domcontentloaded")
            if response is None or response.status!=200 or page.url!=list_url:
                return result(EffectState.UNKNOWN,"response_lost")
        else:
            save.click()
            page.wait_for_url(list_url,timeout=settings.navigation_timeout_ms)
        _wait_list_controls(page)
        stage = "post_save_list_identity"
        # The add link can arrive before the list rows. Only the exact observed
        # set change may confirm the new identity, and only within this attempt.
        import time
        limit=time.monotonic()+min(_READ_SETTLE_MS,settings.navigation_timeout_ms)/1000
        while True:
            after=_links(page)
            if ((plan.operation is Purpose.CREATE and len(after-before)==1 and not before-after)
                    or (plan.operation is Purpose.UPDATE and plan.target_url in after)):
                break
            if time.monotonic()>=limit:
                return result(EffectState.UNKNOWN,"response_lost")
            page.wait_for_timeout(100)

        if plan.operation is Purpose.CREATE:
            new=after-before
            if len(new)!=1 or before-after:return result(EffectState.UNKNOWN,"response_lost")
            result_url=new.pop()
        elif plan.target_url not in after:return result(EffectState.UNKNOWN,"response_lost")
        stage = "saved_form_readback"
        page.goto(result_url,wait_until="domcontentloaded")
        _wait_form_controls(page, require_checked=True)
        # CREATE's single radio value remains readable in the resulting editor.
        observed=readback(saved=True)
        if observed is None:return result(EffectState.UNKNOWN,"response_lost")
        fields=[ObservedField(k,FieldState.PRESENT,v,f"browser:{command.target.platform_id}:{command.claim_record_id}:prompie-readback:{k}") for k,v in observed]
        return result(EffectState.CONFIRMED,fields=fields)
    except (PlaywrightError,ValueError,TypeError,WritePlanRejected):
        possible = permit["used"] if permit is not None else touched
        return result(EffectState.UNKNOWN if possible else EffectState.NOT_REACHED,"response_lost" if possible else "structure_changed")


SERVICE_INTRO = ORIGIN + "/partners/profile/me/service-intro/"
SERVICE_CODE = "li[data-code]"
LIST_SCOPE = "#serviceLessonDetail"
ROW = '#serviceLessonDetail div[id^="lesson"]'
ROW_TITLE = "h6.sub-title"
_READ_SETTLE_MS = 8_000
_READ_LOG = logging.getLogger("uvicorn.error")


def _list_url_ready(url):
    u = urlsplit(url)
    q = parse_qs(u.query)
    return (u.scheme == "https" and u.netloc == "prompie.com"
            and u.path == urlsplit(SERVICE_INTRO).path and set(q) == {"service_code"}
            and len(q["service_code"]) == 1 and bool(q["service_code"][0]))


def _wait_list_controls(page):
    # DOMContentLoaded does not guarantee the service-specific list is hydrated.
    # Wait for the same pinned route and exact add link, never select a service
    # implicitly or accept a different origin.
    page.wait_for_function(
        """() => {
            const code = new URL(location.href).searchParams.get('service_code');
            const codes = [...document.querySelectorAll('li[data-code]')];
            const list = document.querySelector('#serviceLessonDetail');
            const add = list?.querySelectorAll('a[href$="/lesson/add/"]');
            return !!code && codes.some(n => n.getAttribute('data-code') === code)
                && add?.length === 1
                && new URL(add[0].href).pathname ===
                    '/partners/profile/me/service-intro/' + encodeURIComponent(code) + '/lesson/add/';
        }""", timeout=_READ_SETTLE_MS,
    )


def _wait_form_controls(page, *, require_checked, title_selector="#id_title"):
    page.wait_for_function(
        """({checked,title}) => !!document.querySelector(title)
            && (!checked || !!document.querySelector('input[name=type]:checked'))
            && !!document.querySelector('.price-element select.price-time-input')
            && !!document.querySelector('.step-element input.step-title-input')""",
        arg={"checked":require_checked,"title":title_selector.removeprefix("css=")}, timeout=_READ_SETTLE_MS,
    )


def _read_fail(stage):
    _READ_LOG.info("prompie observation unavailable stage=%s", stage)



def read_prompie_own(page, reference, *, service_by_url=None, service_groups=None):
    """Enumerate owned curriculum records, without changing the shared profile."""
    from datetime import datetime, timezone
    from app.ports.external import ObservationStatus
    required = {"css=" + SERVICE_CODE, "css=" + LIST_SCOPE, "css=" + ROW_LINK,
                "css=" + ROW + " " + ROW_TITLE, "css=" + ADD_LINK}
    pinned = {i.get("locator", {}).get("fixed") for pg in reference.get("pages", [])
              if pg.get("page_url") == LIST for i in pg.get("items", [])}
    if type(reference.get("version")) is not int or reference["version"] < 3 or not required <= pinned:
        _read_fail("list_reference")
        return ObservationStatus.UNKNOWN, []
    response = page.goto(SERVICE_INTRO, wait_until="domcontentloaded")
    if response is None or response.status != 200:
        _read_fail("list_navigation")
        return ObservationStatus.UNKNOWN, []
    if page.locator("#id_login").is_visible():
        return ObservationStatus.AUTH_REQUIRED, []
    try:
        page.wait_for_url(_list_url_ready, timeout=_READ_SETTLE_MS, wait_until="domcontentloaded")
        _wait_list_controls(page)
    except PlaywrightError:
        _read_fail("list_route_or_controls_not_ready")
        return (ObservationStatus.AUTH_REQUIRED if page.locator("#id_login").is_visible()
                else ObservationStatus.UNKNOWN), []
    u = urlsplit(page.url)
    q = parse_qs(u.query)
    if u.scheme != "https" or u.netloc != "prompie.com" or u.path != urlsplit(SERVICE_INTRO).path or set(q) != {"service_code"}:
        _read_fail("list_route_mismatch")
        return ObservationStatus.UNKNOWN, []
    codes = page.locator(SERVICE_CODE).evaluate_all("nodes=>nodes.map(n=>n.getAttribute('data-code'))")
    if (not 1 <= len(codes) <= 20 or len(codes) != len(set(codes))
            or any(not isinstance(c, str) or not re.fullmatch(r"[A-Za-z0-9\uac00-\ud7a3_-]{1,80}", c) for c in codes)
            or len(q["service_code"]) != 1 or q["service_code"][0] not in codes):
        _read_fail("list_service_codes")
        return ObservationStatus.UNKNOWN, []
    labels = {}
    if service_groups is not None:
        menu = page.locator(SERVICE_CODE).evaluate_all(
            "nodes=>nodes.map(n=>({code:n.getAttribute('data-code'),label:n.innerText.trim()}))")
        if (len(menu) != len(codes) or any(not row.get("label") or len(row["label"]) > 120
                for row in menu) or len({row["label"] for row in menu}) != len(codes)
                or {row.get("code") for row in menu} != set(codes)):
            return ObservationStatus.UNKNOWN, []
        labels = {row["code"]: row["label"] for row in menu}
    items = []
    seen = set()
    verified_groups = []
    for code in codes:
        url = LIST.format(service_code=quote(code, safe=""))
        if page.url != url:
            response = page.goto(url, wait_until="domcontentloaded")
            if response is None or response.status != 200 or page.url != url:
                _read_fail("list_category_navigation")
                return ObservationStatus.PARTIAL if items else ObservationStatus.UNKNOWN, items
        try:
            _wait_list_controls(page)
            _one(page, LIST_SCOPE)
            add = _one(page, ADD_LINK)
            if add.evaluate("a=>a.href") != ADD.format(service_code=quote(code, safe="")):
                raise WritePlanRejected("reference_page_url_parameter_unresolved")
            current_codes = page.locator(SERVICE_CODE).evaluate_all("nodes=>nodes.map(n=>n.getAttribute('data-code'))")
            if set(current_codes) != set(codes) or len(current_codes) != len(codes):
                raise WritePlanRejected("reference_locator_unresolved")
            links = _links(page)
            if service_groups is not None:
                current_menu = page.locator(SERVICE_CODE).evaluate_all(
                    "nodes=>nodes.map(n=>({code:n.getAttribute('data-code'),label:n.innerText.trim()}))")
                if {row["code"]:row["label"] for row in current_menu} != labels or len(current_menu) != len(labels):
                    raise WritePlanRejected("reference_locator_unresolved")
                group={"code":code,"label":labels[code],"url":url,"curriculum_urls":sorted(links)}
                if reference["version"]>=4 and "css=#id_text" in pinned:
                    intro=page.locator("textarea#id_text")
                    if intro.count()==1 and intro.is_visible():
                        value=intro.input_value()
                        if len(value)<=10000:group["description"]=value
                verified_groups.append(group)
            rows = page.locator(ROW).all()
            if len(rows) != len(links):
                raise WritePlanRejected("reference_result_readback_missing")
            for row in rows:
                link = _one(row, "a.modify-btn").evaluate("a=>a.href")
                title = _one(row, ROW_TITLE).inner_text().strip()
                if link not in links or link in seen or not title:
                    raise WritePlanRejected("reference_result_readback_missing")
                seen.add(link)
                if service_by_url is not None:
                    service_by_url[link] = code
                at = datetime.now(timezone.utc).isoformat()
                items.append({"url": link, "title": title, "observation": {
                    "registration_status": {"state": "present", "value": "\ub4f1\ub85d\ub428", "observed_at": at},
                    **{key: {"state": "unsupported", "observed_at": at} for key in ("exposure_status", "review", "student_requests")}}})
        except (WritePlanRejected, PlaywrightError):
            _read_fail("list_category_structure")
            return ObservationStatus.PARTIAL if items else ObservationStatus.UNKNOWN, items
    if service_groups is not None:
        service_groups.extend(verified_groups)
    return ObservationStatus.CONFIRMED, items


PROMPIE_IDS = {"title":"F01", "purpose":"F02", "level":"F03", "location":"F04",
               "period":"F05", "type":"F06", "duration":"F07", "price":"F08",
               "description":"F10", "stage_title":"F11", "stage_text":"F12"}
PROMPIE_PREFIX = "PROMPIE-P18-"


def read_prompie_form(page, reference, url, *, service_info=None):
    from app.ports.external import ObservationStatus
    if not ID_RE.fullmatch(url):
        return ObservationStatus.UNKNOWN, None
    groups = [] if service_info is not None else None
    status, items = read_prompie_own(page, reference, service_groups=groups)
    if status is not ObservationStatus.CONFIRMED:
        return status, None
    if not any(item["url"] == url for item in items):
        return ObservationStatus.NOT_FOUND, None
    if service_info is not None:
        own = [g for g in groups if url in g["curriculum_urls"]]
        if len(own) != 1:
            return ObservationStatus.UNKNOWN, None
        service_info.update({k:own[0][k] for k in ("code","label")})
    response = page.goto(url, wait_until="domcontentloaded")
    if response is None or response.status != 200 or page.url != url:
        _read_fail("detail_navigation")
        return ObservationStatus.UNKNOWN, None
    try:
        _wait_form_controls(page, require_checked=True)
        values = {}
        for name in SCALARS:
            selector = f"#id_{name}"
            if not _has(reference, EDIT, "css=" + selector, "INPUT"):
                raise WritePlanRejected("reference_locator_unresolved")
            values[name] = _read_value(page, selector)
        if not all(_has(reference, EDIT, f"css=#id_type_{i}", "INPUT") for i in range(3)):
            raise WritePlanRejected("reference_locator_unresolved")
        values["type"] = _read_value(page, "radio:type")
        for scope, left, right, name_a, name_b in ((".price-element", DURATION, PRICE_INPUT, "duration", "price"),
                                                     (".step-element", STAGE_TITLE, STAGE_TEXT, "stage_title", "stage_text")):
            if not all(_has(reference, EDIT, "css=" + s, "INPUT") for s in (left, right)):
                raise WritePlanRejected("reference_locator_unresolved")
            rows = page.locator(scope).all()
            if not 1 <= len(rows) <= 10:
                raise WritePlanRejected("reference_locator_unresolved")
            a, b = [], []
            for row in rows:
                control = _one(row, left)
                a.append(control.evaluate("n=>n.selectedOptions[0]?.textContent?.trim()") if left == DURATION else control.input_value())
                raw = _one(row, right).input_value()
                b.append(canonical_price_input(raw) if right == PRICE_INPUT else raw)
            values[name_a], values[name_b] = ((a[0], b[0]) if left == DURATION and len(a)==1 else (a,b))
        return ObservationStatus.CONFIRMED, {PROMPIE_PREFIX + PROMPIE_IDS[k]: v for k,v in values.items()}
    except (WritePlanRejected, PlaywrightError):
        _read_fail("detail_form_structure")
        return ObservationStatus.UNKNOWN, None


def resolve_single_service(page, reference):
    """No default selection across multiple service categories."""
    from app.ports.external import ObservationStatus
    status, _ = read_prompie_own(page, reference)
    codes = page.locator(SERVICE_CODE).evaluate_all("nodes=>nodes.map(n=>n.getAttribute('data-code'))") if status is ObservationStatus.CONFIRMED else []
    if len(codes) != 1:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return codes[0]


def resolve_approved_service(page, reference, identity):
    """Re-resolve the exact approved native service immediately before a write."""
    from app.ports.external import ObservationStatus
    from app.adapters.browser.prompie_service_catalog import validated_service_identity
    try:
        identity = validated_service_identity(identity)
    except ValueError:
        raise WritePlanRejected("reference_page_url_parameter_unresolved") from None
    groups = []
    status, _ = read_prompie_own(page, reference, service_groups=groups)
    if status is not ObservationStatus.CONFIRMED or sum(
        g["code"] == identity["code"] and g["label"] == identity["label"] for g in groups
    ) != 1:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return identity["code"]


def resolve_curriculum_service(page, reference, target_url):
    """Resolve exact owned curriculum across every offered service.

    A partial list is never proof of ownership or unique scope.
    """
    from app.ports.external import ObservationStatus
    if not isinstance(target_url, str) or not ID_RE.fullmatch(target_url):
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    owned = {}
    status, _ = read_prompie_own(page, reference, service_by_url=owned)
    if status is not ObservationStatus.CONFIRMED or target_url not in owned:
        raise WritePlanRejected("reference_page_url_parameter_unresolved")
    return owned[target_url]
