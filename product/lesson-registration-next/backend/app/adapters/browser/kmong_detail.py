"""Read the existing Kmong editor controls without entering values or saving."""
import re
from types import SimpleNamespace
from urllib.parse import urlsplit
from playwright.sync_api import Error as PlaywrightError
from app.adapters.browser.write_plan import execution_selector
from app.services.preparation.engine import _reference_input_action
from app.services.preparation.platform_rules import candidate_rule_sets


def _control_value(locator, kind, field_id):
    from app.adapters.browser.writer import _selected_combobox, _value, _KMONG_NUMERIC_OPTION_UNITS
    if locator.count() != 1:
        return None
    if kind == "boolean":
        return locator.evaluate("""node => {if(node.matches('input[type=checkbox],input[type=radio]')) return node.checked; const c=node.getAttribute('aria-checked'); return c==='true'?true:c==='false'?false:null}""")
    combo=locator.get_attribute("role") == "combobox"
    value=_selected_combobox(locator) if combo else _value(locator)
    if kind == "integer" and value is not None:
        unit=_KMONG_NUMERIC_OPTION_UNITS.get(field_id, "") if combo else ""
        if unit and not value.endswith(unit): return None
        raw=value[:-len(unit)].strip() if unit else value
        if not re.fullmatch(r"[0-9]+(?:,[0-9]{3})*",raw): return None
        return int(raw.replace(",", ""))
    return value


def read_kmong_form(page, reference, title, categories, timeout_ms):
    from app.adapters.browser.writer import _open_kmong_edit_sections, _tag_values
    rules=next(s.rules for s in candidate_rule_sets() if s.platform_key=="https://kmong.com")
    plan=SimpleNamespace(inputs=[SimpleNamespace(field_id=rule.field_id) for rule in rules])
    if not _open_kmong_edit_sections(page,reference,plan,timeout_ms): return None
    values={}
    def present(key, value): values[key]={"state":"present","value":value}
    def absent(key, state="absent"): values[key]={"state":state}
    present("KMONG-P07-F01",title);present("KMONG-EDIT-TITLE",title)
    if len(categories)==3:
        for index, val in enumerate(categories,2):present(f"KMONG-P07-F0{index}",val)
    else:
        for index in range(2,5):absent(f"KMONG-P07-F0{index}","unknown")
    for rule in rules:
        key=rule.field_id
        if key in values:continue
        binding=rule.binding
        action=_reference_input_action(reference,binding,package_setting=rule.transform=="kmong_package_setting")
        if action is None:absent(key,"unknown");continue
        raw=binding["locator"];kind=action.get("value_type")
        try:
            if kind=="file[]":
                module={"KMONG-P08.2-F03":"MAIN_GALLERY","KMONG-P08.2-F04":"IMAGE_GALLERY"}.get(key)
                if module is None:absent(key,"unsupported");continue
                selector=f"css=#{module} button > img[alt][src]"
                pinned=any(i.get("locator",{}).get("fixed")==selector and any(a.get("type")=="READ" and a.get("attribute")=="alt" for a in i.get("actions",[])) for p in reference.get("pages",[]) if p.get("page_url")==binding["page_url"] for i in p.get("items",[]))
                if not pinned:absent(key,"unknown");continue
                gallery=page.locator(selector);files=[]
                for image in gallery.all():
                    source=image.get_attribute("src");name=image.get_attribute("alt")
                    if not source or not name or urlsplit(source).scheme!="https" or urlsplit(source).hostname!="static.cdn.kmong.com":raise ValueError("unverified gallery item")
                    files.append({"file_name":name,"url":source})
                if files:present(key,files)
                else:absent(key)
            elif rule.transform=="kmong_search_keywords":
                v=_tag_values(page.locator(execution_selector(raw))) if page.locator(execution_selector(raw)).count()==1 else None
                if v is None:
                    # At the five-keyword limit the input is hidden/removed, but
                    # the existing chips remain independently observable.
                    selector='css=#SEARCH_KEYWORD button[aria-label="태그 닫기"]'
                    pinned=any(i.get("locator",{}).get("fixed")==selector and any(a.get("type")=="READ" and a.get("attribute")=="aria-label" for a in i.get("actions",[])) for p in reference.get("pages",[]) if p.get("page_url")==binding["page_url"] for i in p.get("items",[]))
                    if pinned and page.locator(selector).count()>0:
                        v=page.locator(selector).evaluate_all("nodes => nodes.map(n => n.parentElement.innerText.trim())")
                        if not all(isinstance(x,str) and x and len(x)<=20 for x in v) or len(v)>5:v=None
                if v is None:absent(key,"unknown")
                elif v:present(key,v)
                else:absent(key)
            elif binding.get("locator_kind")=="pattern":
                slot="grade" if "{grade}" in raw else "index";first=1 if slot=="index" and raw.startswith("xpath=") else 0
                bound=3 if slot=="grade" else 50 if rule.repeated else 1
                observed=[]
                for index in range(first,first+bound):
                    selector=execution_selector(raw.replace("{"+slot+"}",str(index)));control=page.locator(selector)
                    if control.count()==0:break
                    val=_control_value(control,kind,key)
                    if val is None:raise ValueError("unconfirmed control")
                    if val=="":break
                    observed.append(val)
                if observed:present(key,observed if rule.repeated else observed[0])
                else:absent(key,"unknown" if rule.required else "not_applicable")
            elif kind=="string[]":
                controls=page.locator(execution_selector(raw));observed=[]
                for control in controls.all():
                    v=_control_value(control,"string",key)
                    if v is None:raise ValueError("unconfirmed collection")
                    if v.strip():observed.append(v)
                if observed:present(key,observed)
                else:absent(key)
            else:
                control=page.locator(execution_selector(raw));v=_control_value(control,kind,key)
                if v is None:absent(key,"unknown" if rule.required else "not_applicable")
                elif v=="":absent(key)
                else:present(key,v)
        except (PlaywrightError,ValueError,TypeError):absent(key,"unknown")
    return values
