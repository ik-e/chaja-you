"""Typed frequent-quote conversion independent of Soomgo public profile."""
from app.adapters.browser.soomgo_quote import (QUOTE_FIELDS, QUOTE_ATTACH_COUNT, QUOTE_NATIVE_UNIT,
    QUOTE_UNIT_LABELS, LIST_PAGE, quote_reference_supported, quote_bookmark_id, quote_form_from_lesson,
    quote_form_draft, project_quote_form, quote_group_scope_equivalent)
from app.ports.types import Purpose
from app.services.operations.digest import canonical_digest
from app.services.preparation.conversion import ConversionResult

QUOTE_RULES_BLOB="sha256:"+canonical_digest({"format":"soomgo-quote/v2","fields":QUOTE_FIELDS,"units":QUOTE_UNIT_LABELS})


def quote_binding(field, value):
    if field not in QUOTE_FIELDS:return None
    selector=QUOTE_FIELDS[field][3]
    if field=="SOOMGO-QUOTE-UNIT":
        if not isinstance(value,str) or value not in QUOTE_UNIT_LABELS:return None
        selector=f'role=button[name="{QUOTE_UNIT_LABELS[value]}"]'
    return {"page_url":LIST_PAGE,"locator":selector,"locator_kind":"fixed"}


def quote_field_values(draft):
    return {key:getattr(draft,spec[1]) for key,spec in QUOTE_FIELDS.items()}


def prepare_quote_conversion(request):
    pins={"rules_blob":QUOTE_RULES_BLOB}
    errors=[]
    def block(field, code="HOLD_RULE", detail="", *, user=False, path=None):
        label=QUOTE_FIELDS.get(field,(field,))[0]
        row={"target":field,"field_name":label,"reason_code":code,"owner":"USER" if user else "R03","impact":"업무"}
        if detail:row["detail"]=detail
        if path:row["lesson_path"]="/latest"+path
        errors.append(row)
    def result(items):
        return ConversionResult("NEEDS_USER" if errors else "COMPLETED","NOT_READY" if errors else "READY_FOR_APPROVAL",items,errors,pins,resolved_target_url=request.target_url)
    if not quote_reference_supported(request.snapshot.reference):
        block("SOOMGO_QUOTE_REFERENCE");return result([])
    if request.supplement:
        block("SOOMGO_QUOTE_SUPPLEMENT_UNSUPPORTED");return result([])
    if request.materials:
        block("SOOMGO_QUOTE_MEDIA_NOT_VERIFIED",detail="견적 첨부 원본 전송은 검증되지 않았습니다.")
    lesson=(request.latest or {}).get("lesson",{})
    packages=lesson.get("packages",[])
    for key, field, maximum in (("title","SOOMGO-QUOTE-TITLE",20),("description","SOOMGO-QUOTE-DESCRIPTION",1000)):
        value=lesson.get(key)
        if not isinstance(value,str) or not value.strip():
            block(field,"MISSING_FACT",user=True,path=QUOTE_FIELDS[field][4])
        elif len(value)>maximum:
            block(field,"LENGTH_EXCEEDED",f"최대 {maximum}자",user=True,path=QUOTE_FIELDS[field][4])
    if len(packages)!=1:
        block("SOOMGO-QUOTE-AMOUNT","MISSING_FACT","견적서에는 가격 상품 1개가 필요합니다.",user=True,path="/lesson/packages")
    else:
        price=packages[0].get("pricing",{})
        if type(price.get("amount")) is not int:
            block("SOOMGO-QUOTE-AMOUNT","MISSING_FACT",user=True,path=QUOTE_FIELDS["SOOMGO-QUOTE-AMOUNT"][4])
        elif not 0<=price["amount"]<=9007199254740991:
            block("SOOMGO-QUOTE-AMOUNT","NUMBER_OUT_OF_RANGE",user=True,path=QUOTE_FIELDS["SOOMGO-QUOTE-AMOUNT"][4])
        if price.get("price_time_unit") not in ("TOTAL","PER_HOUR"):
            block("SOOMGO-QUOTE-UNIT","MAPPING_UNCONFIRMED","총 비용 또는 시간당 비용을 선택해 주세요.",user=True,path=QUOTE_FIELDS["SOOMGO-QUOTE-UNIT"][4])
        if not quote_group_scope_equivalent(packages[0]):
            block("SOOMGO-QUOTE-UNIT","MAPPING_UNCONFIRMED","견적의 인원별 단위는 확인되지 않았습니다.",user=True,path="/lesson/packages/0/pricing/price_group_scope")
    if errors:return result([])
    try: desired=quote_field_values(quote_form_from_lesson(request.latest))
    except ValueError:
        block("SOOMGO_QUOTE_FORM_INVALID");return result([])
    previous=None
    if request.purpose is Purpose.UPDATE:
        previous=request.observed_fields
        # Attachment modifications/preservation are not verified on write; do
        # not submit a quote with existing attachments until exact wire proof.
        if (quote_bookmark_id(request.target_url) is None or project_quote_form(previous) is None
                or previous.get(QUOTE_NATIVE_UNIT) not in ("F","H")):
            block("SOOMGO_QUOTE_CURRENT_FORM");return result([])
        if previous[QUOTE_ATTACH_COUNT]!=0:
            block("SOOMGO_QUOTE_MEDIA_NOT_VERIFIED",detail="기존 첨부파일의 정확한 보존 경로 검증이 필요합니다.");return result([])
    elif request.purpose is not Purpose.CREATE:
        block("SOOMGO_QUOTE_PURPOSE");return result([])
    rows=[]
    for key,value in desired.items():
        label,_,kind,_,path=QUOTE_FIELDS[key]
        row={"field_id":key,"field_name":label,"mode":"CODE","executor":"CODE","produced_by":"CODE",
             "status":"READY","value_type":kind,"value":value,"repeated":False,"binding":quote_binding(key,value),
             "sources":[{"pointer":"/latest"+path}],"constraint_results":[],"requires":[],"when_runtime_checks":[],
             "applied_diff":"NOT_APPLICABLE"}
        if previous is not None:
            row.update(applied_value=previous[key],applied_diff="SAME" if previous[key]==value else "CHANGED")
        rows.append(row)
    if previous is not None and all(r["applied_diff"]=="SAME" for r in rows):
        block("SOOMGO_QUOTE_NO_CHANGES",detail="견적의 외부 값과 동일합니다.")
    return result(rows)


def quote_plan_values(items, basis):
    """Rebuild exact requested values from independently pinned quote baseline."""
    pins=basis["pins"]; op=pins.get("operation"); target_url=pins.get("target_url")
    if op=="CREATE":
        if len(items)!=len(QUOTE_FIELDS):return None
        before=None; after={}
    elif op=="UPDATE":
        witness=pins.get("external_observation")
        previous=witness.get("fields") if isinstance(witness,dict) else None
        if (quote_bookmark_id(target_url) is None or project_quote_form(previous) is None
                or previous.get(QUOTE_ATTACH_COUNT)!=0 or previous.get(QUOTE_NATIVE_UNIT) not in ("F","H")):
            return None
        if witness.get("target_url")!=target_url or witness.get("fields_digest")!="sha256:"+canonical_digest(previous):return None
        before={k:previous[k] for k in QUOTE_FIELDS};after=dict(before)
    else:return None
    seen=set()
    for row in items:
        field=row.get("field_id"); value=row.get("value")
        if (field not in QUOTE_FIELDS or field in seen or row.get("status") not in ("READY","NEEDS_CONFIRM")
                or row.get("when_runtime_checks") or row.get("value_type")!=QUOTE_FIELDS[field][2]
                or row.get("binding")!=quote_binding(field,value)):
            return None
        if before is not None and (row.get("expected_previous")!=before[field] or type(row.get("expected_previous")) is not type(before[field]) or value==before[field]):return None
        seen.add(field);after[field]=value
    if not seen or set(after)!=set(QUOTE_FIELDS):return None
    try:
        proposed=quote_form_draft(**{spec[1]:after[key] for key,spec in QUOTE_FIELDS.items()})
    except ValueError:return None
    lesson={"title":proposed.title,"description":proposed.description,"packages":[{"pricing":{"amount":proposed.amount,"price_time_unit":proposed.price_time_unit}}]}
    return lesson,{"before":before,"after":after,"target_url":target_url,"attachment_count":0}
