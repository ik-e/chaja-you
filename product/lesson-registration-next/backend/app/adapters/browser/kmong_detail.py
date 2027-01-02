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


def _package_mode(page, reference, binding):
    """Read the pinned native package switch, including the visually hidden input."""
    selector = binding["locator"]
    pinned = sum(
        a.get("type") == "READ" and a.get("property") == "checked"
        for spec in reference.get("pages", []) if spec.get("page_url") == binding["page_url"]
        for item in spec.get("items", []) if item.get("locator", {}).get("fixed") == selector
        for a in item.get("actions", [])
    ) == 1
    if not pinned:
        return None
    control = page.locator(execution_selector(selector))
    if control.count() != 1:
        return None
    mode = control.evaluate("node => node.matches('input[type=checkbox]') ? node.checked : null")
    return mode if type(mode) is bool else None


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
            if rule.transform == "kmong_package_setting":
                mode = _package_mode(page, reference, binding)
                if mode is None:
                    absent(key, "unknown")
                else:
                    present(key, mode)
            elif key in {"KMONG-P08.2.1-F01", "KMONG-P08.2.1-F01-ONLINE"} and reference.get("version", 0) >= 16:
                offs = page.locator('#GIG_PLACE input[type=radio][value="offline"]')
                ons = page.locator('#GIG_PLACE input[type=radio][value="online"]')
                if offs.count() != ons.count() or not 1 <= offs.count() <= 2:
                    raise ValueError("unconfirmed location rows")
                flags = [(offs.nth(i).is_checked(), ons.nth(i).is_checked()) for i in range(offs.count())]
                if any(a == b for a, b in flags) or len(set(flags)) != len(flags):
                    raise ValueError("unconfirmed location mode")
                present(key, any(row[0 if key.endswith("F01") else 1] for row in flags))
            elif kind=="file[]":
                if key == "KMONG-P08.2-F05":
                    # The pinned native gallery exposes saved MP4 names, not a
                    # downloadable source URL. Observe identities without inventing URLs.
                    from app.adapters.browser.write_plan import kmong_file_readback
                    from app.adapters.browser.writer import _video_gallery_names
                    selector = kmong_file_readback(reference, key)
                    names = _video_gallery_names(page, execution_selector(selector)) if selector else None
                    if names is None:
                        absent(key, "unknown")
                    elif names:
                        present(key, [{"file_name": name} for name in names])
                    else:
                        absent(key)
                    continue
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
                if slot == "grade":
                    mode = values.get("KMONG-P08.3.1-F01", {}).get("value")
                    if type(mode) is not bool:
                        raise ValueError("package mode not confirmed")
                    active = 3 if mode else 1
                    for index in range(3):
                        control = page.locator(execution_selector(raw.replace("{grade}", str(index))))
                        if index >= active:
                            # React leaves the remaining two grade slots in
                            # the DOM as disabled placeholders. Never reverse
                            # those defaults as real package values.
                            if control.count() == 0:
                                continue
                            if control.count() != 1 or control.is_enabled():
                                raise ValueError("unexpected active grade")
                            if key == "KMONG-P08.3.1-F04" and control.input_value() != "":
                                raise ValueError("inactive price populated")
                            continue
                        if control.count() != 1 or not control.is_enabled():
                            raise ValueError("active grade unavailable")
                        val = _control_value(control, kind, key)
                        if val is None or val == "":
                            raise ValueError("active grade unconfirmed")
                        observed.append(val)
                else:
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
                elif v=="" and key!="KMONG-P08.2.1-ONLINE-PLACE":absent(key)
                else:present(key,v)
        except (PlaywrightError,ValueError,TypeError):absent(key,"unknown")
    from app.adapters.browser.kmong_curriculum_image import FIELD, ROW, curriculum_reference
    if curriculum_reference(reference):
        try:
            entries=[]
            descriptions=values.get("KMONG-P08.5-F04",{}).get("value")
            if not isinstance(descriptions,list):
                absent(FIELD,"unknown")
            else:
                for index,description in enumerate(descriptions):
                    row=page.locator(ROW.replace("{index}",str(index)))
                    if row.count()!=1:
                        raise ValueError("curriculum row not unique")
                    img=row.locator('img[data-testid="thumbnail-img"]')
                    if img.count()==0:
                        continue
                    if img.count()!=1:
                        raise ValueError("curriculum image not unique")
                    name=img.get_attribute("title");source=img.get_attribute("src")
                    if (not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_-]+\.(?:png|jpe?g)",name,re.I)
                            or len(name)>255 or source!="https://static.cdn.kmong.com/assets/icon/file/etc@2x.png"):
                        raise ValueError("curriculum filename not confirmed")
                    entries.append({"row_index":index,"file_name":name})
                if entries:present(FIELD,entries)
                else:absent(FIELD)
        except (PlaywrightError,ValueError,TypeError):
            absent(FIELD,"unknown")
    return values


def read_kmong_price_form(page, reference, title, categories, timeout_ms, *, grade_count=1):
    """Read only unique owner-editor package name and numeric amount.

    Do not open unrelated sections or infer a missing value; the exact pinned
    grade controls must match the observed package mode and expected count.
    Disabled blank placeholders are not active grades. The independent
    recovery path continues to require exactly one active grade.
    Require a stable repeated observation to avoid early React hydration.
    """
    import time
    from app.services.kmong_reconcile import PRICE, package_witness
    rules={r.field_id:r for s in candidate_rule_sets() if s.platform_key=="https://kmong.com" for r in s.rules}
    name="KMONG-P08.3.1-F02"
    mode_binding = rules["KMONG-P08.3.1-F01"].binding
    if grade_count not in (1, 3):
        return {}

    def mode_matches():
        return _package_mode(page, reference, mode_binding) is (grade_count == 3)

    def inactive_placeholder(control):
        # One-product forms keep two disabled, blank numeric controls.
        # They are not additional products and must never be filled.
        return control.count() == 0 or (
            grade_count == 1 and control.count() == 1
            and not control.is_enabled() and control.input_value() == ""
        )

    def valid(form):
        if grade_count == 1:
            return package_witness(form) is not None
        from app.services.kmong_delta import valid_values
        amounts = form.get(PRICE, {}).get("value")
        names = form.get(name, {}).get("value")
        return (valid_values(amounts) and len(amounts) == grade_count
                and isinstance(names, list) and len(names) == grade_count
                and all(isinstance(n, str) and n.strip() for n in names)
                and len(set(names)) == grade_count)
    def read_once():
        form={"KMONG-P07-F01":{"state":"present","value":title}}
        for i in range(3):
            form[f"KMONG-P07-F0{i+2}"] = (
                {"state":"present","value":categories[i]} if len(categories)==3
                else {"state":"unknown"})
        try:
            if not mode_matches():
                return {**form, name: {"state": "unknown"}, PRICE: {"state": "unknown"}}
        except (PlaywrightError, ValueError, TypeError):
            return {**form, name: {"state": "unknown"}, PRICE: {"state": "unknown"}}
        for key,kind in ((name,"string"),(PRICE,"integer")):
            binding=rules[key].binding
            action=_reference_input_action(reference,binding)
            raw=binding.get("locator","")
            if (action is None or action.get("value_type")!=kind or "{grade}" not in raw):
                form[key]={"state":"unknown"}
                continue
            try:
                controls=[page.locator(execution_selector(raw.replace("{grade}",str(i)))) for i in range(3)]
                # Count only active grades when the exact package mode is
                # observed. Extra enabled, populated or ambiguous controls
                # contradict the switch and cannot be accepted.
                if (any(c.count()!=1 or not c.is_visible() or not c.is_enabled() for c in controls[:grade_count])
                        or any(not inactive_placeholder(c) for c in controls[grade_count:])):
                    form[key]={"state":"unknown"}
                    continue
                values=[_control_value(c,kind,key) for c in controls[:grade_count]]
                form[key]=({"state":"present","value":values} if all(v is not None for v in values) else {"state":"unknown"})
            except (PlaywrightError,ValueError,TypeError):
                form[key]={"state":"unknown"}
        return form
    deadline=time.monotonic()+timeout_ms/1000
    last=read_once()
    while time.monotonic()<deadline:
        if valid(last):
            page.wait_for_timeout(150)
            again=read_once()
            if again==last:
                return again
            last=again
        else:
            page.wait_for_timeout(100)
            last=read_once()
    # Do not attest a transient but otherwise syntactically complete value.
    if valid(last):
        last[PRICE]={"state":"unknown"}
    return last
