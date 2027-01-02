"""Confirmed service-list scope, deliberately separate from individual lesson CRUD.

Soomgo's service settings select the kinds of incoming requests to receive. They
have a shared URL and no verified per-service URL. Do not project category names
as lesson titles, request preferences as package facts, or invent target URLs.
"""
from dataclasses import dataclass
from playwright.sync_api import Error as PlaywrightError

URL="https://soomgo.com/profile/services"
ROWS='main ul > li:has(button + button)'


@dataclass(frozen=True)
class ServiceObservation:
    category: str
    detail_configured: bool | None
    receiving_requests: bool | None


def read_services(page):
    if page.url!=URL:
        raise ValueError("wrong service-management page")
    results=[]
    for row in page.locator(ROWS).all():
        labels=row.locator("p,span")
        if labels.count()==0 or row.locator("button").count()!=2:
            raise ValueError("unverified service row")
        name=labels.first.inner_text().strip()
        text=row.inner_text()
        if not name or name in {r.category for r in results}:
            raise ValueError("ambiguous service identity")
        # '설정됨' is not a substring match for '미설정'.
        configured=(True if "세부 항목 설정됨" in text else False if "세부 항목 미설정" in text else None)
        receiving=(True if "요청 받는 중" in text else None)
        results.append(ServiceObservation(name,configured,receiving))
    return tuple(results)


def exact_row(page, category):
    matches=[]
    for row in page.locator(ROWS).all():
        names=row.locator("p,span")
        if names.count()>0 and names.first.inner_text().strip()==category:
            matches.append(row)
    if len(matches)!=1 or matches[0].locator("button").count()!=2:
        raise ValueError("ambiguous or missing service identity")
    return matches[0]


def read_request_preferences(dialog):
    """Exact visible question/answer facts; these are NOT lesson properties."""
    if "우선 받고 싶은 요청을 선택해 주세요" not in dialog.inner_text():
        raise ValueError("unexpected detail form")
    result={}
    for checkbox in dialog.locator('input[type="checkbox"]').all():
        label=checkbox.evaluate("node => Array.from(node.labels || []).map(x=>x.innerText.trim()).join(' ')")
        if not label or label in result:
            raise ValueError("request preference ambiguous")
        result[label]=checkbox.is_checked()
    if not result:raise ValueError("request preferences unavailable")
    return result


def service_delta(before,after,category,operation):
    names=lambda rows:{r.category for r in rows}
    b,a=names(before),names(after)
    if operation=="CREATE":return category not in b and a-b=={category} and not b-a
    if operation=="DELETE":return category in b and b-a=={category} and not a-b
    if operation=="UPDATE":return category in b and a==b
    raise ValueError("unsupported operation")


def lesson_crud_scope_supported():
    """No distinct stable lesson target has been observed on this page."""
    return False

PUBLIC_PROFILE_PATTERN = r"https://soomgo\.com/profile/users/[1-9][0-9]*(?:\?from=my_info_preview)?"
PUBLIC_PROFILE_REFERENCE = "https://soomgo.com/profile/users/{id}?from=my_info_preview"


def read_soomgo_public_form(page, reference, target_url):
    """Read only visible profile facts. This is not proof of account ownership."""
    import re
    from app.services.lesson.soomgo_fields import FAQ_QUESTIONS

    if not re.fullmatch(PUBLIC_PROFILE_PATTERN, target_url) or page.url != target_url:
        return None
    if not isinstance(reference, dict) or type(reference.get("version")) is not int or reference["version"] < 3:
        return None
    locators = {
        item.get("locator", {}).get("fixed")
        for p in reference.get("pages", []) if p.get("page_url") == PUBLIC_PROFILE_REFERENCE
        for item in p.get("items", [])
        if any(a.get("type")=="READ" and a.get("property")=="text" for a in item.get("actions", []))
    }
    fields = {
        "SOOMGO-P06.1-F01":"h1.profile-name",
        "SOOMGO-P06.1-F02":".profile-info > p",
        "SOOMGO-P06.2-F01":"#about .profile-service-desc .description",
        "SOOMGO-EDUCATION-SCHOOL":"#about .profile-education .contents h3",
        "SOOMGO-EDUCATION-MAJOR":"#about .profile-education .contents .description",
    }
    needed = {"css="+v for v in fields.values()} | {"css=#FAQ li .question","css=#FAQ li .answer","css=#about .profile-service-list button"}
    if not needed <= locators:
        return None
    try:
        page.locator(fields["SOOMGO-P06.1-F01"]).wait_for(state="visible",timeout=15000)
        form = {}
        for field, selector in fields.items():
            found = page.locator(selector)
            count=found.count()
            if count==1 and found.is_visible():
                # A visible plain-text name/intro can contain consecutive spaces.
                # innerText collapses them under normal CSS, causing false UNKNOWN
                # after an otherwise exact private snapshot and editor readback.
                # Read literal DOM text only for an already visible leaf; never
                # include hidden descendants or normalize the approved delta.
                if field in ("SOOMGO-P06.1-F01", "SOOMGO-P06.1-F02"):
                    if found.locator("*").count() != 0:
                        # An indirect/rendered intro is not an exact baseline.
                        return None
                    value=(found.text_content() or "").strip()
                else:
                    value=found.inner_text().strip()
                if value:
                    form[field]=value
            elif field=="SOOMGO-P06.1-F01":
                return None
        if "SOOMGO-EDUCATION-SCHOOL" not in form:
            form.pop("SOOMGO-EDUCATION-MAJOR",None)
        categories = [n.inner_text().strip() for n in page.locator("#about .profile-service-list button").all() if n.is_visible()]
        if categories:
            if len(categories)!=len(set(categories)) or any(not c for c in categories):
                return None
            form["SOOMGO-OFFERED-SERVICES"]=categories
        for row in page.locator("#FAQ li").all():
            q,a=row.locator(".question"),row.locator(".answer")
            if q.count()!=1 or a.count()!=1 or not q.is_visible() or not a.is_visible():
                continue
            question=q.inner_text().strip()
            question=question.removeprefix("Q. ").strip()
            if question not in FAQ_QUESTIONS:
                continue
            field=f"SOOMGO-QNA-{FAQ_QUESTIONS.index(question)+1}"
            if field in form:
                return None
            answer=a.inner_text().strip()
            if answer:
                form[field]=answer
        return form if "SOOMGO-P06.1-F01" in form else None
    except PlaywrightError:
        return None

def open_own_soomgo_profile(page, reference):
    """Resolve the single real public profile URL through the login-only preview link."""
    import re
    if not isinstance(reference, dict) or type(reference.get("version")) is not int or reference["version"] < 3:
        return None
    if not any(p.get("page_url")=="https://soomgo.com/profile" and
               any(i.get("locator",{}).get("fixed")=='role=link[name="미리보기"]' and
                   any(a.get("type")=="CLICK" for a in i.get("actions",[])) for i in p.get("items",[]))
               for p in reference.get("pages",[])):
        return None
    try:
        page.goto("https://soomgo.com/profile",wait_until="domcontentloaded",timeout=30000)
        link=page.get_by_role("link",name="미리보기",exact=True)
        link.wait_for(state="visible",timeout=15000)
        if link.count()!=1 or page.url!="https://soomgo.com/profile":
            return None
        link.click()
        page.wait_for_url(re.compile(PUBLIC_PROFILE_PATTERN),timeout=15000)
        return page.url
    except PlaywrightError:
        return None


def read_own_soomgo_profile_form(page, reference, target_url):
    """The claimed target must be the exact own profile; no public-profile substitution."""
    import re
    from urllib.parse import urlsplit
    if not re.fullmatch(PUBLIC_PROFILE_PATTERN,target_url):
        return None
    own_url=open_own_soomgo_profile(page,reference)
    if own_url is None or urlsplit(own_url).path!=urlsplit(target_url).path:
        return None
    form = read_soomgo_public_form(page, reference, own_url)
    if form is None:
        return None
    if reference.get("version") == 7:
        from app.adapters.browser.soomgo_education_read_candidate import (
            education_read_reference, public_education_projection, read_own_education_projection,
            EDUCATION_RECORDS_FIELD,
        )
        if education_read_reference(reference):
            try:
                public = public_education_projection(page)
            except (PlaywrightError, ValueError):
                return None
            records = read_own_education_projection(page, reference, own_url, public_projection=public)
            if records is None:
                return None
            form.pop("SOOMGO-EDUCATION-SCHOOL", None)
            form.pop("SOOMGO-EDUCATION-MAJOR", None)
            form[EDUCATION_RECORDS_FIELD] = records
    return form

def plan_soomgo_profile_update(before, desired, *, offered_categories=None, selectable_categories=None):
    """Build explicit changed-field groups for one profile. No external writes.

    Unknown fields cannot be treated as empty, and keyword text cannot silently
    remove a service. Offering changes require a separately confirmed exact set.
    """
    from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
    from app.services.operations.safety import assert_safe_payload
    if not isinstance(before,dict) or not isinstance(desired,dict):
        raise ValueError("unverified profile values")
    scopes={
        "SOOMGO-P06.1-F01":"intro",
        "SOOMGO-P06.1-F02":"intro",
        **{f"SOOMGO-P06.1-F{i:02d}":"intro" for i in range(6,12)},
        "SOOMGO-P06.2-F01":"description",
        **{f"SOOMGO-QNA-{i}":"faq" for i in range(1,len(FAQ_QUESTIONS)+1)},
    }
    groups={}
    for key,value in desired.items():
        if key not in scopes:
            raise ValueError("unverified update field")
        if key not in before or not isinstance(before[key],str) or not isinstance(value,str) or not value.strip():
            raise ValueError("missing observed prior or desired value")
        if value!=before[key]:
            groups.setdefault(scopes[key],[]).append({"field":key,"before":before[key],"after":value})
    if offered_categories is not None:
        old=before.get("SOOMGO-OFFERED-SERVICES")
        if not isinstance(old,list) or not isinstance(offered_categories,list) or selectable_categories is None:
            raise ValueError("offered categories require exact observed set")
        if any(not isinstance(c,str) or not c.strip() for c in (*old,*offered_categories)):
            raise ValueError("invalid category")
        if not 1<=len(offered_categories)<=20 or len(set(old))!=len(old) or len(set(offered_categories))!=len(offered_categories):
            raise ValueError("ambiguous or empty offered category set")
        if set(offered_categories)-set(old)-set(selectable_categories):
            raise ValueError("unobserved selectable category")
        if set(offered_categories)!=set(old):
            groups["services"]=[{"field":"SOOMGO-OFFERED-SERVICES","before":list(old),"after":list(offered_categories)}]
    assert_safe_payload(groups)
    return groups


# Only fields both mapped and independently observable are eligible for a write.
PROFILE_EDIT = "https://soomgo.com/profile"
FAQ_EDIT = "https://soomgo.com/profile/qna"
UPDATE_FIELDS = {
    "SOOMGO-P06.1-F01": ("intro", PROFILE_EDIT, 'css=input[name="nickName"]', 1, 30),
    "SOOMGO-P06.1-F02": ("intro", PROFILE_EDIT, 'css=textarea[name="introduce"]', 1, 80),
    "SOOMGO-P06.2-F01": ("description", PROFILE_EDIT, "placeholder=최소 30자 이상 입력해 주세요", 30, None),
    **{f"SOOMGO-QNA-{i}": ("faq", FAQ_EDIT, f'css=textarea[name="qna_{i}"]', 1, 500) for i in range(1, 6)},
}
GROUP_OPEN = {"intro": 'text=내 소개 편집', "description": 'text=서비스 상세 설명', "faq": None}
GROUP_SAVE = {"intro": 'css=[role="dialog"]:has(input[name="nickName"]) button:text-is("저장")',
              "description": 'role=button[name="저장하기"]', "faq": 'role=button[name="등록하기"]'}
# Actual native intro PUT observed in blocked-save probe on 2026-12-27;
# current client bundle confirms description and FAQ use the same API with
# serviceDescription or qna only. No direct API calls: the approved native UI
# issues the request, and a strict guard checks its target and complete body.
PROFILE_PUT_URL = "https://api.soomgo.com/v2/user/{user_id}/profile?role=provider"


def _json_exact_equal(left, right):
    """Compare native JSON without Python's bool/int or int/float coercion.

    Unchanged nested business fields must keep both values and JSON types.
    Object key order is immaterial; arrays retain the exact order and length.
    """
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return (all(type(key) is str for key in left) and all(type(key) is str for key in right)
                and left.keys() == right.keys()
                and all(_json_exact_equal(left[key], right[key]) for key in left))
    if type(left) is list:
        return len(left) == len(right) and all(_json_exact_equal(a, b) for a, b in zip(left, right))
    if type(left) is float:
        from math import isfinite
        return isfinite(left) and isfinite(right) and left == right
    return type(left) in (str, int, bool, type(None)) and left == right


def _description_payload(payload, expected, baseline=None, original=None):
    return _json_exact_equal(payload, {"serviceDescription": expected["SOOMGO-P06.2-F01"]})


def _faq_payload(payload, expected, baseline, original=None):
    # The native client preserves existing question objects and only changes
    # their answers. Compare the COMPLETE request against the actual own GET.
    if not isinstance(baseline,dict) or not isinstance(baseline.get("qna"),list):
        return False
    qna = baseline["qna"]
    if len(qna)!=5 or not all(isinstance(row,dict) and type(row.get("id")) in (str,int) and isinstance(row.get("answer"),str) for row in qna):
        return False
    if {str(row["id"]) for row in qna} != set("12345"):
        return False
    if original is not None and any(row["answer"] != original.get(f"SOOMGO-QNA-{row['id']}") for row in qna):
        return False
    target = [{**row,"answer":expected[f"SOOMGO-QNA-{row['id']}"]} for row in qna]
    return _json_exact_equal(payload, {"qna":target})


def _intro_native_projection(baseline):
    """Observed native intro DTO, not a general partial-profile adapter.

    Static native source client-bundle.DU2wLQgO.js line 9 sends only
    basic.callStartTm/callEndTm and additional.staffs, plus URL-bearing
    links. client-bundle.kD2F0ZBy.js line 31 initializes form from own
    profile. Do not synthesize missing/untyped values or interpret unknown
    fields as safe. Keep the full GET groups separately for postread.
    """
    if not isinstance(baseline, dict):
        return None
    basic, additional, links = (baseline.get(k) for k in ("basic", "additional", "links"))
    if not isinstance(basic, dict) or not isinstance(additional, dict) or not isinstance(links, list):
        return None
    times = ("callStartTm", "callEndTm")
    if any(type(basic.get(k)) is not int for k in times):
        return None
    # Source initializes absent/null staffs to -1; absent/null is not proof
    # that the persisted value may be changed. Only a typed observed value.
    if type(additional.get("staffs")) is not int:
        return None
    selected = []
    for link in links:
        if (not isinstance(link, dict) or set(link) != {"type","url"}
                or type(link.get("type")) is not str or not link["type"].strip()
                or type(link.get("url")) is not str):
            return None
        if link["url"]:
            if not link["url"].strip():
                return None
            selected.append(link)
    return {"basic": {k: basic[k] for k in times},
            "additional": {"staffs": additional["staffs"]}, "links": selected}


def _intro_payload(payload, expected, baseline, original=None):
    if not isinstance(baseline,dict) or not isinstance(payload,dict):
        return False
    keys = {"nickName","intro","basic","additional","links"}
    if set(payload) != keys or not keys <= baseline.keys():
        return False
    if (not isinstance(baseline.get("nickName"),str) or not isinstance(baseline.get("intro"),str)
            or original is not None and (baseline["nickName"] != original.get("SOOMGO-P06.1-F01")
                                         or baseline["intro"] != original.get("SOOMGO-P06.1-F02"))):
        return False
    projected = _intro_native_projection(baseline)
    if projected is None:
        return False
    return _json_exact_equal(payload, {**projected,
                       "nickName":expected["SOOMGO-P06.1-F01"],"intro":expected["SOOMGO-P06.1-F02"]})


_INTRO_SNAPSHOT_KEYS = (
    "nickName","intro","basic","additional","links","career","education","licenses",
    "mainService","mediaUrls","profileImgUrl","qna","serviceDescription","services",
    "providerId","role",
)


def _readback_relation(expected, actual, known_keys):
    """Static allowlisted names, presence/type/equality only; never values."""
    left=expected if isinstance(expected,dict) else {}
    right=actual if isinstance(actual,dict) else {}
    known=frozenset(known_keys)
    def kind(value):
        return {dict:"object",list:"array",str:"string",int:"integer",float:"number",
                bool:"boolean",type(None):"null"}.get(type(value),"other")
    return {
        "fields":{k:{"expected":kind(left[k]) if k in left else "missing",
                     "actual":kind(right[k]) if k in right else "missing",
                     "equal":k in left and k in right and _json_exact_equal(left[k],right[k])}
                  for k in sorted(known) if k in left or k in right},
        "expected_unknown_key_count":len(left.keys()-known),
        "actual_unknown_key_count":len(right.keys()-known),
    }


def _same_profile_image_reference(before, after):
    """The user-visible image is the exact URL, not a profile DTO record ID.

    The observed native GET exposes precisely {id: str, url: https URL}.
    Only a nonempty typed ID difference on the SAME literal unsigned URL is
    admissible. Any actual URL change (including different query/fragment),
    extra metadata or missing field is a hold, not image equivalence.
    """
    from urllib.parse import urlsplit
    if _json_exact_equal(before, after):
        return True
    if any(not isinstance(x,dict) or set(x)!={"id","url"}
           or type(x["id"]) is not str or not x["id"].strip()
           or type(x["url"]) is not str for x in (before,after)):
        return False
    if before["url"] != after["url"]:
        return False
    try:
        u=urlsplit(before["url"])
    except ValueError:
        return False
    return (u.scheme=="https" and bool(u.hostname) and bool(u.path)
            and u.username is None and u.password is None and not u.query and not u.fragment)


def _intro_readback_relation(before, after, expected):
    old_native,new_native=_intro_native_projection(before),_intro_native_projection(after)
    if old_native is None or new_native is None:
        return {"before_projection_valid":old_native is not None,"after_projection_valid":new_native is not None}
    target={**before,"nickName":expected["SOOMGO-P06.1-F01"],
            "intro":expected["SOOMGO-P06.1-F02"],"links":old_native["links"]}
    current={**after,"links":new_native["links"]}
    result=_readback_relation(target,current,_INTRO_SNAPSHOT_KEYS)
    result["native_group_shape"]=_intro_group_shape_delta(target,current)
    old_image,new_image=before.get("profileImgUrl"),after.get("profileImgUrl")
    result["profile_image"]={"same_reference":_same_profile_image_reference(old_image,new_image),
        "id_equal":isinstance(old_image,dict) and isinstance(new_image,dict) and old_image.get("id")==new_image.get("id"),
        "url_equal":isinstance(old_image,dict) and isinstance(new_image,dict) and old_image.get("url")==new_image.get("url")}
    result["projected_basic"]=_readback_relation(old_native["basic"],new_native["basic"],
                                                ("callStartTm","callEndTm"))
    result["projected_additional"]=_readback_relation(old_native["additional"],new_native["additional"],("staffs",))
    return result


def _intro_readback_preserved(before, after, expected):
    """Exact fresh full native groups, not just the projected PUT fields."""
    old_native, new_native = _intro_native_projection(before), _intro_native_projection(after)
    if old_native is None or new_native is None:
        return False
    # Empty URL placeholders are not registered links. Source filters them
    # out; compare the exact typed nonempty list in native order. Every full
    # basic/additional key and other captured business field must still match.
    target = {**before, "nickName":expected["SOOMGO-P06.1-F01"],
              "intro":expected["SOOMGO-P06.1-F02"], "links":old_native["links"]}
    current = {**after, "links":new_native["links"]}
    if "profileImgUrl" in target and "profileImgUrl" in current and _same_profile_image_reference(target["profileImgUrl"],current["profileImgUrl"]):
        current["profileImgUrl"]=target["profileImgUrl"]
    return _json_exact_equal(target, current)


def _intro_group_shape_delta(baseline, payload):
    """Bounded diagnostic metadata only, never values, nested keys or hashes.

    The wire guard still compares complete raw native groups. The counters
    identify candidate shape differences for a later observed native DTO;
    they cannot establish equivalence and never authorize a request.
    """
    from collections import Counter

    def kind(value):
        return {dict: "object", list: "array", str: "string", int: "integer",
                float: "number", bool: "boolean", type(None): "null"}.get(type(value), "other")

    def compare(left, right):
        stats = Counter()
        budget = 128
        def walk(a, b, depth=0):
            nonlocal budget
            if budget <= 0 or depth > 6:
                stats["truncated"] += 1
                return
            budget -= 1
            if type(a) is not type(b):
                stats["type_mismatch"] += 1
                return
            if _json_exact_equal(a, b):
                stats["equal"] += 1
                return
            if isinstance(a, dict):
                missing, added = a.keys() - b.keys(), b.keys() - a.keys()
                stats["object_missing_keys"] += len(missing)
                stats["object_added_keys"] += len(added)
                stats["object_missing_null"] += sum(a[k] is None for k in missing)
                stats["object_added_null"] += sum(b[k] is None for k in added)
                for k in a.keys() & b.keys():
                    if budget <= 0:
                        stats["truncated"] += 1
                        break
                    walk(a[k], b[k], depth + 1)
            elif isinstance(a, list):
                stats["array_removed_items"] += max(0, len(a) - len(b))
                stats["array_added_items"] += max(0, len(b) - len(a))
                if len(a) == len(b) <= 32:
                    unmatched = list(b)
                    for element in a:
                        pos = next((i for i, candidate in enumerate(unmatched)
                                    if _json_exact_equal(element, candidate)), None)
                        if pos is None:
                            break
                        unmatched.pop(pos)
                    if not unmatched:
                        stats["array_reordered"] += 1
                        return
                for x, y in zip(a, b):
                    if budget <= 0:
                        stats["truncated"] += 1
                        break
                    walk(x, y, depth + 1)
            else:
                stats["scalar_mismatch"] += 1
        walk(left, right)
        return {"baseline_type": kind(left), "payload_type": kind(right),
                **{k: v for k, v in sorted(stats.items()) if v}}

    left = baseline if isinstance(baseline, dict) else {}
    right = payload if isinstance(payload, dict) else {}
    return {group: (compare(left[group], right[group])
                    if group in left and group in right
                    else {"baseline_present": group in left, "payload_present": group in right})
            for group in ("basic", "additional", "links")}


SOOMGO_WRITE_ROUTES = {group:("PUT",PROFILE_PUT_URL,validator) for group,validator in
    (("intro",_intro_payload),("description",_description_payload),("faq",_faq_payload))}


def _has_update_action(reference, page_url, selector, action_type, *, effect=False):
    return any(
        p.get("page_url") == page_url and any(
            i.get("locator", {}).get("fixed") == selector and any(
                a.get("type") == action_type and (not effect or a.get("effect", {}).get("operation") == "UPDATE")
                for a in i.get("actions", [])) for i in p.get("items", []))
        for p in reference.get("pages", []))



def _update_locator_bindings(command, reference):
    from app.adapters.browser.write_plan import WritePlanRejected
    from app.services.reference.rebinding import _supported_selector
    if not command.locator_bindings:
        return {}
    if len(command.locator_bindings)!=1:
        raise WritePlanRejected("approved_input_reference_mismatch")
    page_url,before,after=command.locator_bindings[0]
    if (page_url!=FAQ_EDIT or before!=UPDATE_FIELDS["SOOMGO-QNA-1"][2] or not _supported_selector(after)
            or _has_update_action(reference,page_url,before,"INPUT") or not _has_update_action(reference,page_url,after,"INPUT")):
        raise WritePlanRejected("approved_input_reference_mismatch")
    return {"SOOMGO-QNA-1":after}

def compile_soomgo_update(command, reference):
    """Compile only scoped UPDATE changes against the exact pinned Reference."""
    import re
    from app.ports.types import LinkedDetail, Purpose
    from app.adapters.browser.write_plan import WritePlanRejected
    reject = lambda: WritePlanRejected("approved_input_reference_mismatch")
    if (command.purpose is not Purpose.UPDATE or not isinstance(command.target, LinkedDetail)
            or not re.fullmatch(PUBLIC_PROFILE_PATTERN, command.target.url)
            or type(reference.get("version")) is not int or reference["version"] < 4
            or command.reference_version != reference["version"]
            or tuple(command.expected_effects) != ("EXTERNAL_UPDATE",) or command.materials or not command.inputs):
        raise reject()
    resolved=_update_locator_bindings(command,reference)
    before, desired = {}, {}
    for item in command.inputs:
        field = item.get("field_id")
        if field not in UPDATE_FIELDS or field in desired:
            raise reject()
        group, page_url, locator, low, high = UPDATE_FIELDS[field]
        locator=resolved.get(field,locator)
        old, new = item.get("expected_previous"), item.get("value")
        binding = item.get("binding") or {}
        if (binding.get("page_url") != page_url or binding.get("locator") != locator
                or binding.get("locator_kind") != "fixed" or item.get("value_type") != "string"
                or item.get("status") not in ("READY", "NEEDS_CONFIRM") or item.get("when_runtime_checks")
                or not isinstance(old, str) or not old.strip() or not isinstance(new, str)
                or not new.strip() or old == new or len(new) < low or (high and len(new) > high)
                or not _has_update_action(reference, page_url, locator, "INPUT")
                or not _has_update_action(reference, page_url, GROUP_SAVE[group], "CLICK", effect=True)
                or (GROUP_OPEN[group] and not _has_update_action(reference, page_url, GROUP_OPEN[group], "CLICK"))):
            raise reject()
        from app.adapters.browser.write_plan import validate_text_length
        validate_text_length(new, [a for pg in reference.get("pages", []) if pg.get("page_url") == page_url
                                   for i in pg.get("items", []) if i.get("locator", {}).get("fixed") == locator
                                   for a in i.get("actions", [])])
        before[field], desired[field] = old, new
    return plan_soomgo_profile_update(before, desired)


def _one_visible(page, selector):
    from app.adapters.browser.write_plan import execution_selector, WritePlanRejected
    node = page.locator(execution_selector(selector))
    node.wait_for(state="visible", timeout=15000)
    if node.count() != 1:
        raise WritePlanRejected("reference_locator_unresolved")
    return node


def _open_update_group(page, group, resolved=None):
    from app.adapters.browser.write_plan import WritePlanRejected
    url = FAQ_EDIT if group == "faq" else PROFILE_EDIT
    response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
    from app.adapters.browser.navigation import page_access_failure
    reason = page_access_failure(response.status if response is not None else None, exact_page=page.url == url)
    if reason is not None:
        raise WritePlanRejected(reason)
    if GROUP_OPEN[group]:
        _one_visible(page, GROUP_OPEN[group]).click()
    # Read ALL inputs in the native save group, not just the approved changed ones.
    # The intro editor submits other fields and FAQ submits every answer.
    selectors = {k: (resolved or {}).get(k,v[2]) for k, v in UPDATE_FIELDS.items() if v[0] == group}
    if group == "intro":
        selectors.update({f"unmodified_link_{i}": "placeholder=" + host for i, host in enumerate(
            ("mywebsite.com", "facebook.com", "x.com", "instagram.com", "blog.naver.com", "story.kakao.com"))})
    return {k: _one_visible(page, selector) for k, selector in selectors.items()}


def _open_intro_with_snapshot(page, endpoint, resolved):
    """Bind private profile GET to the freshly committed native editor document."""
    navigation_started = False
    committed = False
    fresh_requests = set()
    responses = []

    def request_started(request):
        nonlocal navigation_started, committed
        try:
            if request.frame != page.main_frame:
                return
            if request.is_navigation_request():
                navigation_started = request.url == PROFILE_EDIT
                committed = False
                fresh_requests.clear()
            elif committed and request.method == "GET" and request.url == endpoint:
                fresh_requests.add(request)
        except PlaywrightError:
            return

    def frame_committed(frame):
        nonlocal committed
        if frame == page.main_frame and navigation_started and frame.url == PROFILE_EDIT:
            committed = True

    def matches(response):
        return (response.url == endpoint and response.request.method == "GET"
                and response.request in fresh_requests)

    def capture(response):
        if matches(response):
            responses.append(response)

    page.on("request",request_started)
    page.on("framenavigated",frame_committed)
    page.on("response",capture)
    try:
        with page.expect_response(matches, timeout=15000) as observed:
            nodes = _open_update_group(page, "intro", resolved)
        first = observed.value
        if first not in responses:
            responses.append(first)
        snapshots = []
        for response in responses:
            if response.status != 200:
                raise ValueError("native intro baseline unavailable")
            body = response.json()
            candidate = body.get("response") if isinstance(body,dict) else None
            if (not isinstance(candidate,dict)
                    or "code" in body and (type(body["code"]) is not int or body["code"] != 0)
                    or _intro_native_projection(candidate) is None
                    or type(candidate.get("providerId")) is not int
                    or type(candidate.get("role")) is not str or not candidate["role"].strip()):
                raise ValueError("native intro baseline shape unavailable")
            # Transient full native business groups. The profile GET can
            # contain other unrelated runtime/user metadata; do not collect
            # it. Public form readback independently checks its visible facts.
            snapshots.append({k:candidate[k] for k in
                _INTRO_SNAPSHOT_KEYS if k in candidate})
        if not snapshots or any(not _json_exact_equal(s,snapshots[0]) for s in snapshots):
            raise ValueError("native intro baseline ambiguous")
        return nodes, snapshots[0]
    finally:
        page.remove_listener("request",request_started)
        page.remove_listener("framenavigated",frame_committed)
        page.remove_listener("response",capture)


def execute_soomgo_update(page, command, reference, *, routes=None, probe=False, resolve_save=None):
    """Native UI only. Block every mutation except one pinned request per group.

    Probe mode records only sanitized method/host/path and field names, aborting
    every mutation. A failed/missing confirmation after sending is UNKNOWN.
    """
    import logging
    import re
    from urllib.parse import urlsplit
    from app.ports.external import AttemptEvidence, EffectState, ObservedField, FieldState, WriteFailureStage
    from app.adapters.browser.write_plan import WritePlanRejected
    routes = SOOMGO_WRITE_ROUTES if routes is None else routes
    groups = compile_soomgo_update(command, reference)
    resolved=_update_locator_bindings(command,reference)
    url = command.target.url
    sent = 0
    armed = None
    response_status = None
    blocked = False
    seen = []
    baseline = None
    intro_active = False
    stage = WriteFailureStage.PAGE_ACCESS
    postread_phase = None
    allowed = {"soomgo.com", "www.soomgo.com", "api.soomgo.com", "assets.soomgo.com", "img.soomgo.com"}
    user_id = re.search(r"/users/([0-9]+)", url).group(1)
    def guard(route):
        nonlocal sent, blocked
        req = route.request
        parts = urlsplit(req.url)
        if req.method in ("GET", "HEAD", "OPTIONS"):
            route.fallback(); return
        if armed is None:
            try:
                if req.frame.page == page and not probe and parts.hostname in ("soomgo.com","api.soomgo.com") and "/profile" in parts.path:
                    blocked = True
            except PlaywrightError:
                pass
            route.abort(); return
        group, expected = armed
        if probe:
            # Never record payload values or query parameters (may carry auth data).
            try:
                body = req.post_data_json
                keys = {k: type(v).__name__ for k,v in body.items() if isinstance(k, str) and re.fullmatch(r"[A-Za-z0-9_]{1,50}", k)} if isinstance(body, dict) else {}
                # Match only known approved business field names; never record values.
                matches = {k: [field for field,value in expected_values.items() if isinstance(v,str) and v == value]
                           for k,v in body.items() if k in keys and isinstance(v,str)} if isinstance(body,dict) else {}
            except Exception:
                keys, matches = {}, {}
            if parts.hostname in allowed and re.fullmatch(r"/[A-Za-z0-9_/-]{1,200}", parts.path):
                seen.append((group, req.method, parts.hostname, parts.path, keys, matches))
            route.abort(); return
        spec = routes.get(group)
        if (not spec or req.method != spec[0] or req.url != spec[1].format(user_id=user_id)
                or parts.hostname not in allowed or sent != expected or req.frame.page != page):
            if parts.hostname in ("soomgo.com", "api.soomgo.com") and "/profile" in parts.path:
                blocked = True
                if group == "intro":
                    logging.getLogger("uvicorn.error").info(
                        "Soomgo intro route guard rejected method_match=%s url_match=%s count_match=%s",
                        bool(spec and req.method == spec[0]),
                        bool(spec and req.url == spec[1].format(user_id=user_id)),
                        sent == expected,
                    )
            route.abort(); return
        payload = None
        try:
            payload = req.post_data_json
            valid = spec[2](payload, expected_values, baseline, original)
        except Exception:
            valid = False
        if not valid:
            # Sanitized diagnostics: don't log payload values, headers or URLs.
            if group == "intro":
                keys = {"nickName", "intro", "basic", "additional", "links"}
                base = baseline if isinstance(baseline, dict) else {}
                body = payload if isinstance(payload, dict) else {}
                logging.getLogger("uvicorn.error").info("Soomgo intro group shape delta=%s", _intro_group_shape_delta(base, body))
                logging.getLogger("uvicorn.error").info(
                    "Soomgo intro guard rejected baseline_present=%s baseline_keys=%s "
                    "body_keys_match=%s unchanged_equal=%s approved_text_equal=%s "
                    "baseline_text_equal=%s",
                    isinstance(baseline, dict), sorted(keys & base.keys()),
                    set(body) == keys,
                    {k: k in base and k in body and _json_exact_equal(base[k], body[k])
                     for k in ("basic", "additional", "links")},
                    {"nickName": body.get("nickName") == expected_values.get("SOOMGO-P06.1-F01"),
                     "intro": body.get("intro") == expected_values.get("SOOMGO-P06.1-F02")},
                    {"nickName": base.get("nickName") == original.get("SOOMGO-P06.1-F01"),
                     "intro": base.get("intro") == original.get("SOOMGO-P06.1-F02")},
                )
            blocked = True; route.abort(); return
        sent += 1
        route.fallback()
    def response(res):
        nonlocal response_status, baseline
        # Capture the real same-target read solely in transient memory. Do not
        # serialize raw response data, headers, or auth information.
        if (not intro_active and res.request.method == "GET" and res.url == PROFILE_PUT_URL.format(user_id=user_id)
                and res.status == 200):
            try:
                body=res.json()
                candidate=body.get("response") if isinstance(body,dict) else None
                if isinstance(candidate,dict):
                    baseline={k:candidate[k] for k in ("nickName","intro","basic","additional","links","qna") if k in candidate}
            except Exception:
                pass
        if armed and not probe and armed[0] in routes:
            spec = routes[armed[0]]
            if res.request.method == spec[0] and res.url == spec[1].format(user_id=user_id):
                response_status = res.status
    def failure(reason):
        return AttemptEvidence(EffectState.UNKNOWN if sent else EffectState.NOT_REACHED,
                               command.claim_record_id, reason_code=reason,
                               failure_stage=WriteFailureStage.SAVE if sent else stage)
    if not probe and any(group not in routes for group in groups):
        return failure("reference_plan_rejected")
    page.context.route("**/*", guard)
    page.on("response", response)
    try:
        previous = read_own_soomgo_profile_form(page, reference, url)
        if previous is None:
            return failure("access_unknown")
        desired = dict(previous)
        for changes in groups.values():
            for change in changes:
                if previous.get(change["field"]) != change["before"]:
                    return failure("precondition_failed")
                desired[change["field"]] = change["after"]
        stage = WriteFailureStage.INPUT
        for group, changes in groups.items():
            postread_phase = None
            baseline = None
            intro_active = group == "intro"
            if intro_active:
                nodes, baseline = _open_intro_with_snapshot(page, PROFILE_PUT_URL.format(user_id=user_id), resolved)
                intro_before = baseline
            else:
                nodes = _open_update_group(page, group, resolved)
            original = {k: n.input_value() for k, n in nodes.items()}
            expected_values = dict(original)
            for change in changes:
                k = change["field"]
                raw_before = original[k]
                desired_value = change["after"]
                if raw_before != change["before"]:
                    # Public description uses stripped rendered text, while the
                    # native editor retains leading/trailing whitespace. Only
                    # accept exact equality after that observed normalization;
                    # preserve the raw boundary whitespace when writing.
                    if (k != "SOOMGO-P06.2-F01" or
                            raw_before.strip() != change["before"] or
                            desired_value.strip() != desired_value):
                        return failure("structure_changed")
                    start = len(raw_before) - len(raw_before.lstrip())
                    end = len(raw_before.rstrip())
                    desired_value = raw_before[:start] + desired_value + raw_before[end:]
                expected_values[k] = desired_value
                nodes[k].fill(desired_value)
            if {k: n.input_value() for k,n in nodes.items()} != expected_values:
                return failure("structure_changed")
            if blocked:
                return failure("structure_changed")
            stage = WriteFailureStage.SAVE
            before_sent = sent
            response_status = None
            armed = (group, before_sent)
            if probe:
                with page.expect_request(lambda r: r.method not in ("GET", "HEAD", "OPTIONS"), timeout=15000):
                    (resolve_save(page,GROUP_SAVE[group]) if resolve_save is not None else _one_visible(page, GROUP_SAVE[group])).click()
            else:
                spec = routes[group]
                with page.expect_response(lambda r: r.request.method == spec[0] and r.url == spec[1].format(user_id=user_id), timeout=30000):
                    (resolve_save(page,GROUP_SAVE[group]) if resolve_save is not None else _one_visible(page, GROUP_SAVE[group])).click()
            armed = None
            if probe:
                # A blocked save is not an external effect. Discard the local form.
                page.goto(PROFILE_EDIT, wait_until="domcontentloaded", timeout=30000)
                continue
            if sent != before_sent + 1 or blocked or response_status is None or not 200 <= response_status < 300:
                return failure("response_lost" if sent else "structure_changed")
            if intro_active:
                postread_phase = "postread_private"
                after, fresh_after = _open_intro_with_snapshot(page, PROFILE_PUT_URL.format(user_id=user_id), resolved)
                if not _intro_readback_preserved(intro_before, fresh_after, expected_values):
                    logging.getLogger("uvicorn.error").info(
                        "soomgo_profile_write phase=postread_private result=held relation=%s",
                        _intro_readback_relation(intro_before,fresh_after,expected_values))
                    return failure("save_unconfirmed")
                logging.getLogger("uvicorn.error").info(
                    "soomgo_profile_write phase=postread_private result=confirmed image_record_metadata_changed=%s",
                    not _json_exact_equal(intro_before.get("profileImgUrl"),fresh_after.get("profileImgUrl")))
            else:
                postread_phase = "postread_editor"
                after = _open_update_group(page, group, resolved)
            postread_phase = "postread_editor"
            actual_values={k:n.input_value() for k,n in after.items()}
            if actual_values != expected_values:
                logging.getLogger("uvicorn.error").info(
                    "soomgo_profile_write phase=postread_editor result=held relation=%s",
                    _readback_relation(expected_values,actual_values,
                                       set(UPDATE_FIELDS)|{f"unmodified_link_{i}" for i in range(6)}))
                return failure("save_unconfirmed")
            logging.getLogger("uvicorn.error").info("soomgo_profile_write phase=postread_editor result=confirmed")
        if probe:
            return failure("reference_plan_rejected")
        postread_phase = "postread_public"
        verified = read_own_soomgo_profile_form(page, reference, url)
        if verified != desired:
            logging.getLogger("uvicorn.error").info(
                "soomgo_profile_write phase=postread_public result=held relation=%s",
                _readback_relation(desired,verified,
                    set(UPDATE_FIELDS)|{"SOOMGO-EDUCATION-SCHOOL","SOOMGO-EDUCATION-MAJOR","SOOMGO-OFFERED-SERVICES"}))
            return failure("save_unconfirmed")
        logging.getLogger("uvicorn.error").info("soomgo_profile_write phase=postread_public result=confirmed")
        fields = tuple(ObservedField(c["field"], FieldState.PRESENT, verified[c["field"]], "soomgo:own-public-profile")
                       for changes in groups.values() for c in changes)
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, url, ("EXTERNAL_UPDATE",), fields)
    except (PlaywrightError, ValueError, RuntimeError, OSError) as exc:
        if postread_phase is not None and sent:
            # The save response was already validated. A failed independent
            # observation is not a lost response and must never imply retry.
            logging.getLogger("uvicorn.error").info(
                "soomgo_profile_write phase=%s result=held error_type=%s",
                postread_phase, type(exc).__name__)
            return failure("save_unconfirmed")
        logging.getLogger("uvicorn.error").info(
            "Soomgo update stopped stage=%s error_type=%s write_sent=%s",
            stage.value, type(exc).__name__, bool(sent),
        )
        from app.ports.external import SAFE_WRITE_FAILURE_CODES
        reason = exc.reason if isinstance(exc, WritePlanRejected) and exc.reason in SAFE_WRITE_FAILURE_CODES else "worker_failure"
        return failure("response_lost" if sent else reason)
    finally:
        from contextlib import suppress
        if probe:
            logging.getLogger(__name__).info("Soomgo blocked-save probe routes=%s", seen)
        with suppress(PlaywrightError):
            page.remove_listener("response", response)
        with suppress(PlaywrightError):
            page.context.unroute("**/*", guard)
