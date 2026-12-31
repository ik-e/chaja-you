"""One native Prompie membership write per approved service goal.

The service-set submit may create child curricula automatically. Report the
observed child IDs. A separate single-write cleanup claim can remove one
proven auto-clone; never combine a membership submit and a curriculum delete.
"""
import logging
from dataclasses import dataclass
from typing import Literal

from app.adapters.browser.prompie_lesson import read_prompie_own
from app.adapters.browser.prompie_service_catalog import membership_delta, verify_service_groups
from app.ports.external import ObservationStatus

SERVICES = "https://prompie.com/partners/profile/me/services/"
CATEGORY = "#category_2"
CURRENT = ".current-service .category"
OPTION = ".service-select label:has(input[type=checkbox])"
logger=logging.getLogger(__name__)
CATEGORY_LABEL = "음악"


@dataclass(frozen=True)
class ServiceMembershipPlan:
    label: str
    action: Literal["ADD", "REMOVE", "INTRO", "CLEANUP"]
    before: tuple[dict, ...]
    expected_affected_curricula: tuple[str, ...] = ()
    description: str | None = None
    source_work_id: int | None = None
    clone_url: str | None = None


@dataclass(frozen=True)
class MembershipResult:
    status: Literal["confirmed", "not_reached", "unknown"]
    groups: tuple[dict, ...] = ()
    created_children: tuple[str, ...] = ()
    removed_children: tuple[str, ...] = ()
    reason: str | None = None


def plan_from_wire(raw):
    if not isinstance(raw,dict) or set(raw)-{"description","source_work_id","clone_url"}!={"label","action","before","expected_affected_curricula"}:
        raise ValueError("invalid membership plan")
    before=raw["before"]
    if not isinstance(before,list) or not isinstance(raw["expected_affected_curricula"],list):
        raise ValueError("invalid membership plan")
    groups=verify_service_groups(before,_children(before))
    plan=ServiceMembershipPlan(raw["label"],raw["action"],groups,tuple(raw["expected_affected_curricula"]),raw.get("description"),raw.get("source_work_id"),raw.get("clone_url"))
    if plan.action not in ("ADD","REMOVE","INTRO","CLEANUP"):
        raise ValueError("invalid membership action")
    if plan.action=="CLEANUP":
        from app.adapters.browser.prompie_lesson import ID_RE
        group=next((g for g in groups if g["label"]==plan.label),None)
        if ("description" in raw or type(plan.source_work_id) is not int or plan.source_work_id<1
                or not isinstance(plan.clone_url,str) or not ID_RE.fullmatch(plan.clone_url)
                or group is None or plan.clone_url not in group["curriculum_urls"]
                or plan.expected_affected_curricula!=(plan.clone_url,)):
            raise ValueError("invalid clone cleanup scope")
        return plan
    if "source_work_id" in raw or "clone_url" in raw:
        raise ValueError("unexpected cleanup authority")
    if plan.action=="INTRO":
        previous=next((g for g in groups if g["label"]==plan.label),None)
        if (previous is None or "description" not in previous or not isinstance(plan.description,str)
                or not 50<=len(plan.description)<=10000 or plan.description==previous["description"]
                or plan.expected_affected_curricula):
            raise ValueError("invalid introduction change")
        return plan
    if "description" in raw:
        raise ValueError("unexpected introduction")
    membership_delta({g["label"] for g in groups},plan.label,add=plan.action=="ADD")
    if plan.action=="ADD" and plan.expected_affected_curricula:
        raise ValueError("add cannot remove curricula")
    if plan.action=="REMOVE" and set(plan.expected_affected_curricula)!=set(next(g["curriculum_urls"] for g in groups if g["label"]==plan.label)):
        raise ValueError("removal scope mismatch")
    return plan


def _children(groups):
    return {u for group in groups for u in group["curriculum_urls"]}


def _observe(page, reference):
    groups=[]
    status, items = read_prompie_own(page, reference, service_groups=groups)
    if status is not ObservationStatus.CONFIRMED:
        raise ValueError("service observation incomplete")
    return verify_service_groups(groups, {i["url"] for i in items})


def verify_membership_effect(plan, after):
    """Verify the approved set-difference and all unaffected child identities."""
    before = plan.before
    old_by_label={g["label"]:g for g in before}
    new_by_label={g["label"]:g for g in after}
    if plan.action=="INTRO":
        expected=tuple({**g,"description":plan.description} if g["label"]==plan.label else g for g in before)
        if {g["label"]:g for g in expected}!=new_by_label:
            raise ValueError("introduction update or unrelated service mismatch")
        return MembershipResult("confirmed",tuple(after))
    if plan.action=="CLEANUP":
        expected={g["label"]:({**g,"curriculum_urls":[u for u in g["curriculum_urls"] if u!=plan.clone_url]} if g["label"]==plan.label else g) for g in before}
        if set(expected)!=set(new_by_label) or any(
                {**g,"curriculum_urls":sorted(g["curriculum_urls"])}!={**new_by_label[label],"curriculum_urls":sorted(new_by_label[label]["curriculum_urls"])}
                for label,g in expected.items()):
            raise ValueError("cleanup changed unrelated service or curriculum")
        return MembershipResult("confirmed",tuple(after),(),(plan.clone_url,))
    expected=membership_delta(set(old_by_label),plan.label,add=plan.action=="ADD")
    if set(new_by_label)!=expected:
        raise ValueError("unexpected service membership change")
    for label in set(old_by_label)&set(new_by_label):
        b,a=old_by_label[label],new_by_label[label]
        if b["code"]!=a["code"] or b.get("description")!=a.get("description") or set(b["curriculum_urls"])!=set(a["curriculum_urls"]):
            raise ValueError("unrelated service identity or children changed")
    created=_children(after)-_children(before)
    removed=_children(before)-_children(after)
    if plan.action=="ADD":
        if removed or created!=set(new_by_label[plan.label]["curriculum_urls"]):
            raise ValueError("unexpected automatic curriculum effect")
    elif created or removed!=set(plan.expected_affected_curricula):
        raise ValueError("unexpected removed curriculum IDs")
    return MembershipResult("confirmed",tuple(after),tuple(sorted(created)),tuple(sorted(removed)))


def validate_membership_reference(reference, plan):
    """Membership is not part of the V3 curriculum contract."""
    from app.adapters.browser.prompie_service_catalog import _OBSERVED_LABELS
    if reference.get("version") != 4 or plan.label not in _OBSERVED_LABELS:
        raise ValueError("membership reference not approved")
    if plan.action=="CLEANUP":
        from app.adapters.browser.prompie_lesson import PRICE
        pattern='dialog=confirm:[{lessonTitle}] 레슨을 삭제 하시겠습니까?'
        if not any(pg.get("page_url")==PRICE and any(item.get("locator",{}).get("pattern")==pattern and any(a.get("type")=="CLICK" and a.get("effect",{}).get("operation")=="DELETE" for a in item.get("actions",[])) for item in pg.get("items",[])) for pg in reference.get("pages",[])):
            raise ValueError("cleanup delete reference missing")
        return
    if plan.action=="INTRO":
        from app.adapters.browser.prompie_lesson import LIST
        pages=[p for p in reference.get("pages",[]) if p.get("page_url")==LIST]
        if len(pages)!=1:
            raise ValueError("introduction reference missing")
        for selector,action in (("css=#id_text","INPUT"),("css=#serviceLessonDetail button.save-btn","CLICK")):
            items=[i for i in pages[0]["items"] if i.get("locator",{}).get("fixed")==selector]
            if len(items)!=1 or not any(a.get("type")==action for a in items[0]["actions"]):
                raise ValueError("introduction reference missing")
        return
    pages = [p for p in reference.get("pages", []) if p.get("page_url") == SERVICES]
    if len(pages) != 1:
        raise ValueError("membership reference missing")
    expected = {
        ("fixed", "css=select#category_2"): "INPUT",
        ("fixed", "css=.current-service .category"): "READ",
        ("pattern", 'role=checkbox[name="{service_label}"]'): "INPUT",
        ("fixed", 'role=button[name="저장하기"]'): "CLICK",
    }
    for (kind, selector), action in expected.items():
        fields = [i for i in pages[0]["items"] if i.get("locator",{}).get(kind)==selector]
        if len(fields)!=1 or not any(a.get("type")==action for a in fields[0].get("actions",[])):
            raise ValueError("membership reference binding missing")


def execute_membership(page, reference, plan, permit, *, command=None, settings=None):
    """No effect before exact approved baseline; no retries on unknown.

    'permit' is the existing claim-bound dedicated native-request guard, never
    bypassed. This function does not itself arm a second save.
    """
    armed=False
    stage="reference"
    try:
        if plan.action not in ("ADD","REMOVE","INTRO","CLEANUP") or permit is None or permit.get("used"):
            raise ValueError("invalid membership claim")
        validate_membership_reference(reference, plan)
        stage="baseline"
        before=_observe(page, reference)
        if {g["label"]:g for g in before}!={g["label"]:g for g in plan.before}:
            raise ValueError("stale membership plan")
        if plan.action=="CLEANUP":
            from app.adapters.browser.prompie_lesson import PrompiePlan, execute_prompie_page
            from app.ports.types import Purpose
            from app.ports.external import EffectState
            if command is None or settings is None:
                raise ValueError("cleanup context missing")
            stage="cleanup_native_delete"
            target=next(g for g in before if g["label"]==plan.label)
            armed=True
            effect=execute_prompie_page(page,PrompiePlan(Purpose.DELETE,target["code"],plan.clone_url,(),(),(),{}),command,reference,settings,permit=permit)
            if effect.effect is not EffectState.CONFIRMED:
                return MembershipResult("unknown" if permit.get("used") else "not_reached",reason="cleanup_delete_unconfirmed")
            return verify_membership_effect(plan,_observe(page,reference))
        if plan.action=="INTRO":
            stage="intro_form"
            target=next(g for g in before if g["label"]==plan.label)
            response=page.goto(target["url"],wait_until="domcontentloaded")
            if response is None or response.status!=200 or page.url!=target["url"]:
                raise ValueError("introduction page unavailable")
            field=page.locator("textarea#id_text")
            save=page.locator("#serviceLessonDetail button.save-btn")
            if (field.count()!=1 or save.count()!=1 or field.input_value()!=target["description"]
                    or not field.evaluate("e=>e.form&&e.form.method.toLowerCase()==='post'&&e.form.action===location.href")
                    or not save.evaluate("e=>e.form&&e.form===document.querySelector('#id_text').form&&e.type==='submit'")):
                raise ValueError("introduction form scope changed")
            field.fill(plan.description)
            if field.input_value()!=plan.description:
                raise ValueError("introduction input incomplete")
            permit["url"],permit["method"]=target["url"],"POST"
            armed=True
            with page.expect_response(lambda r:r.url==target["url"] and r.request.method=="POST"):
                save.click()
            if not permit.get("used") or permit.get("status") not in (200,302,303):
                return MembershipResult("unknown" if permit.get("used") else "not_reached",reason="receipt_unconfirmed")
            return verify_membership_effect(plan,_observe(page,reference))
        current={g["label"] for g in before}
        expected=membership_delta(current,plan.label,add=plan.action=="ADD")
        if plan.action=="REMOVE":
            target=next(g for g in before if g["label"]==plan.label)
            if set(target["curriculum_urls"])!=set(plan.expected_affected_curricula):
                raise ValueError("unapproved affected curricula")
            if not expected:
                raise ValueError("last service removal unverified")
        stage="membership_form"
        response=page.goto(SERVICES,wait_until="domcontentloaded")
        if response is None or response.status!=200 or page.url!=SERVICES:
            raise ValueError("service selection page unavailable")
        stage="current_labels"
        current_labels=page.locator(CURRENT).evaluate_all(r"nodes=>nodes.map(n=>n.innerText.trim().replace(/^#\s*/,''))")
        if set(current_labels)!=current or len(current_labels)!=len(current):
            raise ValueError("membership set changed")
        if page.locator(CATEGORY).count()!=1:
            raise ValueError("service category unresolved")
        stage="async_music_options"
        page.locator(CATEGORY).select_option(label=CATEGORY_LABEL)
        matches=page.get_by_role("checkbox",name=plan.label,exact=True)
        # Native category selection loads service choices asynchronously. Do not
        # use an instantaneous count() before the AJAX response has rendered.
        matches.wait_for(state="visible",timeout=10000)
        stage="complete_music_catalog"
        from app.adapters.browser.prompie_service_catalog import _OBSERVED_LABELS
        page.wait_for_function(
            "arg=>{const rows=[...document.querySelectorAll(arg.selector)];return rows.length===arg.labels.length&&rows.every(n=>arg.labels.includes(n.innerText.trim()))}",
            arg={"selector":OPTION,"labels":list(_OBSERVED_LABELS)},timeout=10000)
        stage="checkbox_scope"
        if matches.count()!=1 or matches.is_checked()!=(plan.action=="REMOVE"):
            raise ValueError("service target unresolved")
        # Verify that each visible checkbox agrees with the current set.
        facts=page.locator(OPTION).evaluate_all(
            "nodes=>nodes.map(n=>({label:n.innerText.trim(),checked:n.querySelector('input[type=checkbox]')?.checked}))")
        if (plan.label not in {r["label"] for r in facts} or len(facts)!=len({r["label"] for r in facts})
                or any(type(r.get("checked")) is not bool for r in facts)):
            raise ValueError("ambiguous service choices")
        if {r["label"] for r in facts if r["checked"]} != current.intersection(r["label"] for r in facts):
            raise ValueError("selected service set mismatch")
        stage="select_membership"
        matches.set_checked(plan.action=="ADD")
        changed=page.locator(OPTION).evaluate_all(
            "nodes=>nodes.map(n=>({label:n.innerText.trim(),checked:n.querySelector('input[type=checkbox]')?.checked}))")
        if {x["label"] for x in changed if x["checked"]} != expected.intersection(x["label"] for x in changed):
            raise ValueError("unexpected checkbox change")
        stage="save_control"
        save=page.get_by_role("button",name="저장하기",exact=True)
        if save.count()!=1:
            raise ValueError("service save unresolved")
        stage="native_save"
        permit["url"],permit["method"]=SERVICES,"POST"
        armed=True
        try:
            with page.expect_response(lambda r:r.url==SERVICES and r.request.method=="POST"):
                save.click()
        except Exception:
            if not permit.get("used"):
                return MembershipResult("not_reached",reason="save_not_reached")
            return MembershipResult("unknown",reason="save_receipt_unknown")
        if not permit.get("used") or permit.get("status") not in (200,302,303):
            return MembershipResult("unknown" if permit.get("used") else "not_reached",reason="receipt_unconfirmed")
        stage="readback"
        after=_observe(page,reference)
        return verify_membership_effect(plan,after)
    except Exception as exc:
        logger.warning("Prompie service change stopped stage=%s error_type=%s effect_reached=%s",stage,type(exc).__name__,bool(armed and permit.get("used")))
        return MembershipResult("unknown" if armed and permit.get("used") else "not_reached",reason="membership_verification_failed")
