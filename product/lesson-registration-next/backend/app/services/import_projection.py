"""R03 deterministic mapping boundary. Production has no adopted I01 mapping yet."""
from dataclasses import dataclass
import json
from typing import TYPE_CHECKING, Protocol

from app.ports.external import FieldState, ObservedField
from app.ports.types import ExternalDetail, JsonObject
from app.schemas.contract import CONTRACT, ContractViolation
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import UnsafePayload, assert_safe_payload, is_safe_business_url

if TYPE_CHECKING:
    from app.services.reference.service import ReferenceSnapshot


@dataclass(frozen=True)
class ImportProjection:
    content: JsonObject
    limitations: tuple[str, ...] = ()
    media_urls: tuple[str, ...] = ()
    media_purposes: tuple[tuple[str, str], ...] = ()


def project_kmong_form(form: JsonObject) -> ImportProjection | None:
    """Deterministic inverse of the observable Kmong form; never invent lost associations."""
    if not isinstance(form, dict):return None
    def get(key):
        entry=form.get(key)
        return entry.get("value") if isinstance(entry,dict) and entry.get("state")=="present" else None
    def texts(key):
        value=get(key)
        return value if isinstance(value,list) and all(isinstance(v,str) and v.strip() for v in value) else None
    title=get("KMONG-P07-F01");description=get("KMONG-P08.2-F01")
    if not isinstance(title,str) or not title.strip():return None
    categories=[get(f"KMONG-P07-F0{i}") for i in range(2,5)]
    description_fact=form.get("KMONG-P08.2-F01")
    blank_owner_draft=(get("KMONG-OWNER-REGISTRATION-STATUS")=="승인 전"
                       and isinstance(description_fact,dict) and description_fact.get("state")=="absent"
                       and all(isinstance(v,str) and v.strip() for v in categories))
    if isinstance(description,str) and description.strip():
        lesson={"title":title,"description":description};limitations=[]
    elif blank_owner_draft:
        # A positively observed empty editor is not an unknown read. Preserve
        # only what exists; never invent a description or claim full registration.
        lesson={"title":title};limitations=["UNPUBLISHED_DRAFT_DESCRIPTION_ABSENT"]
    else:
        return None
    tags=texts("KMONG-P08.4-F01")
    if all(isinstance(v,str) and v for v in categories):
        from app.services.preparation.engine import _kmong_category_level, UnresolvedMapping
        ordinary = list(dict.fromkeys(tags or [categories[-1]]))
        try:
            inferred = [_kmong_category_level(i)([ordinary]) for i in range(3)]
        except UnresolvedMapping:
            inferred = None
        known = {("취미 레슨","보컬·랩 레슨","랩 레슨"):"랩",
                 ("취미 레슨","보컬·랩 레슨","보컬 레슨"):"보컬"}
        subject=known.get(tuple(categories))
        if subject:
            lesson["subject"]=subject
        # Kmong category remains keyword-derived. Preserve the exact observed
        # hierarchy when search tags alone could not reproduce it.
        if inferred == categories:
            lesson["keywords"] = ordinary
        else:
            lesson["keywords"] = list(dict.fromkeys(categories + (tags or [])))
            limitations.append("CATEGORY_HIERARCHY_LEGACY_KEYWORDS")
    elif tags:
        lesson["keywords"] = list(dict.fromkeys(tags))
    service_process=get("KMONG-P08.2-F06")
    # A platform-wide delivery process is neither notice nor package curriculum.
    # Keep the exact editable common fact independently of those fields.
    source={}
    if isinstance(service_process,str) and service_process.strip():
        source["service_process"]=service_process
    questions=texts("KMONG-P08.4-F02");answers=texts("KMONG-P08.4-F03")
    if questions and answers and len(questions)==len(answers):lesson["faq"]=[{"question":q,"answer":a} for q,a in zip(questions,answers,strict=True)]
    elif questions or answers:limitations.append("FAQ_PAIR_UNCONFIRMED")
    lines=[];kind=get("KMONG-P08.2-F02")
    if isinstance(kind,str) and kind:lines.append("제공 방식: "+kind)
    for key,label in [("KMONG-P08.5-F01","대상자"),("KMONG-P08.5-F02","서비스 내용"),("KMONG-P08.5-F03","준비물"),("KMONG-P08.4-F04","작업 전 질문")]:
        values=texts(key)
        if values:lines.append(label+": "+" | ".join(values))
    types=texts("KMONG-P08.4-F06")
    if types and len(set(types))==1:lines.append("작업 전 질문 답변 유형: "+types[0])
    elif types:limitations.append("MIXED_QUESTION_TYPES")
    public_location=texts("PUBLIC_LOCATION")
    if public_location:source["public_location"]=public_location
    common_location={name:get(key) for name,key in {"offline":"KMONG-P08.2.1-F01","online":"KMONG-P08.2.1-F01-ONLINE","negotiable":"KMONG-P08.2.1-F02","region":"KMONG-P08.2.1-F03","detail":"KMONG-P08.2.1-F04","address":"KMONG-P08.2.1-F05","online_meeting_place":"KMONG-P08.2.1-ONLINE-PLACE"}.items() if type(get(key)) is bool or (isinstance(get(key),str) and get(key).strip())}
    if common_location:
        source["common_location"]=common_location
    if lines:lesson["summary"]="\n".join(lines)
    ids={"title":"F02","description":"F03","amount":"F04","work_days":"F05","revisions":"F06","duration":"F07","count":"F08","classroom":"F10"}
    arrays={k:get("KMONG-P08.3.1-"+v) for k,v in ids.items()}
    if all(isinstance(v,list) and v for v in arrays.values()) and len({len(v) for v in arrays.values()})==1:
        packages=[];count=len(arrays["title"])
        for i in range(count):
            a={k:v[i] for k,v in arrays.items()}
            if not all(isinstance(a[k],str) and a[k].strip() for k in ("title","description")) or not all(type(a[k]) is int for k in ("amount","work_days","revisions","duration","count")) or type(a["classroom"]) is not bool:return None
            if not 1<=a["work_days"]<=90 or not 0<=a["revisions"]<=15: return None
            packages.append({"title":a['title'],"description":a['description'],
                             "pricing":{"amount":a['amount'],"price_time_unit":"TOTAL","tax_included":True,
                                        "minutes_per_class":a['duration'],"class_count":a['count'],"classroom_included":a['classroom']},
                             "platform_options":{"kmong":{"work_days":a["work_days"],"revision_count":a["revisions"]}}})
        flags=get("KMONG-P08.3.1-F09")
        if isinstance(flags,list) and len(flags)==count and all(type(v) is bool for v in flags):
            for package, flag in zip(packages, flags, strict=True):
                package["pricing"]["materials_included"]=flag
        curriculum=texts("KMONG-P08.5-F04");preparation=get("KMONG-P08.2-F07")
        days, starts, ends = (texts("KMONG-P08.5-F05"), texts("KMONG-P08.5-F06"), texts("KMONG-P08.5-F07"))
        slots = []
        if days or starts or ends:
            weekdays = dict(zip("월화수목금토일", ("MON","TUE","WED","THU","FRI","SAT","SUN"), strict=True))
            if days and starts and ends and len(days)==len(starts)==len(ends):
                import re
                for day,start,end in zip(days,starts,ends,strict=True):
                    if day not in weekdays or not all(re.fullmatch(r"(?:[01][0-9]|2[0-3]):(?:00|30)", t) for t in (start,end)) or start>=end:
                        slots=[];break
                    slot={"day":weekdays[day],"start":start,"end":end}
                    if slot not in slots:slots.append(slot)
            if not slots:
                limitations.append("TIMETABLE_ROWS_UNCONFIRMED")
        if count==1:
            schedule = {"available_times": slots} if slots else {}
            # A single package has an unambiguous native common-place association.
            # Explicit region + detail + negotiation facts are needed to import offline.
            places = []
            offline = common_location.get("offline")
            online = common_location.get("online")
            if offline is True and isinstance(common_location.get("region"), str) and isinstance(common_location.get("detail"), str) and type(common_location.get("negotiable")) is bool:
                negotiated = common_location["negotiable"]
                if negotiated or common_location.get("address"):
                    places.append({"mode": "IN_PERSON", "region": common_location["region"]+" "+common_location["detail"],
                                   "negotiable": negotiated, "address_visibility": "REGION_ONLY" if negotiated else "FULL_ADDRESS",
                                   **({"address": common_location["address"]} if not negotiated else {})})
            if online is True and type(offline) is bool:
                places.append({"mode": "ONLINE", **({"online_meeting_place": common_location["online_meeting_place"]}
                                                      if common_location.get("online_meeting_place") else {})})
            schedules=[]
            if places:
                schedules=[{"location": place} for place in places]
                schedules[0].update(schedule)
            elif schedule:
                schedules=[schedule]
            if schedules:
                packages[0]["schedule"]=schedules
            if kind=="개인레슨":
                packages[0]["participants"]={"min":1,"max":1}
            elif kind=="그룹교육":
                limitations.append("GROUP_SIZE_UNVERIFIED")
            if curriculum:packages[0]["curriculum"]={"items":[{"title":v} for v in curriculum]}
            if isinstance(preparation,str) and preparation.strip():
                source["common_preparation"]=preparation
            ready_items=texts("KMONG-P08.5-F03")
            if ready_items:
                packages[0]["preparations"]=ready_items
        else:
            supplements=[]
            if slots:
                limitations.append("TIMETABLE_PACKAGE_ASSOCIATION_LOST")
                supplements.append("플랫폼 공통 가능 시간: "+", ".join(f"{slot['day']} {slot['start']}–{slot['end']}" for slot in slots))
            if curriculum:
                limitations.append("CURRICULUM_PACKAGE_ASSOCIATION_LOST")
                source["common_curriculum"]=curriculum
            if isinstance(preparation,str) and preparation.strip():
                limitations.append("PREPARATION_PACKAGE_ASSOCIATION_LOST")
                source["common_preparation"]=preparation
            if supplements:lesson["summary"]="\n".join(filter(None,[lesson.get("summary"),*supplements]))
        if get("KMONG-P08.2.1-F01") is True or get("KMONG-P08.2.1-F01-ONLINE") is True:
            if count != 1:
                limitations.append("LOCATION_PACKAGE_ASSOCIATION_LOST")
            elif ((common_location.get("offline") is True and not any(r.get("location", {}).get("mode") == "IN_PERSON" for r in packages[0].get("schedule", [])))
                  or (common_location.get("online") is True and not any(r.get("location", {}).get("mode") == "ONLINE" for r in packages[0].get("schedule", [])))):
                limitations.append("LOCATION_MAPPING_UNCONFIRMED")
        lesson["packages"]=packages
    else:
        if any(v is not None for v in arrays.values()):limitations.append("PACKAGE_ROWS_UNCONFIRMED")
        if curriculum:=texts("KMONG-P08.5-F04"):
            source["common_curriculum"]=curriculum
            limitations.append("CURRICULUM_PACKAGE_ASSOCIATION_LOST")
        preparation=get("KMONG-P08.2-F07")
        if isinstance(preparation,str) and preparation.strip():
            source["common_preparation"]=preparation
            limitations.append("PREPARATION_PACKAGE_ASSOCIATION_LOST")
    if source:
        lesson["platform_source"]={"kmong":source}
    from app.adapters.browser.kmong_curriculum_image import FIELD as CURRICULUM_IMAGE
    if get(CURRICULUM_IMAGE):
        # Persisted filename/row identity is observed; the displayed generic icon
        # is not an asset URL. Do not attach it or invent a package association.
        limitations.append("CURRICULUM_IMAGE_SOURCE_NOT_IMPORTABLE")
    from app.services.lesson.materials import media_reference
    media_urls=[];media_roles={}
    for key,kind in (("KMONG-P08.2-F03","image"),("KMONG-P08.2-F04","image"),("KMONG-P08.2-F05","video")):
        entries=get(key)
        if not isinstance(entries,list) or not entries:continue
        for entry in entries:
            url=entry.get("url") if isinstance(entry,dict) else None
            ref=media_reference(url,kind) if isinstance(url,str) else None
            if ref and is_safe_business_url(ref):
                if ref not in media_urls:media_urls.append(ref)
                media_roles.setdefault(key,[])
                if ref not in media_roles[key]:media_roles[key].append(ref)
            else:
                limitations.append("UNVERIFIED_EXTERNAL_MEDIA_REFERENCE")
        limitations.append("EXTERNAL_VIDEO_LINK_NOT_MP4_FILE" if kind=="video" else "EXTERNAL_IMAGES_NOT_IMPORTED_TO_PRIVATE_STORAGE")
    # Store explicit role facts with the existing lesson summary; materials
    # remain the URL/target source of truth. No fictitious package association.
    labels={"KMONG-P08.2-F03":"크몽 대표 이미지 참조","KMONG-P08.2-F04":"크몽 상세 이미지 참조","KMONG-P08.2-F05":"크몽 동영상 참조"}
    if media_roles:
        role_lines=[labels[k]+": "+json.dumps(v,ensure_ascii=False,separators=(",",":")) for k,v in media_roles.items()]
        lesson["summary"]="\n".join(filter(None,[lesson.get("summary"),*role_lines]))
    if any(isinstance(v,dict) and v.get("state")=="unknown" for v in form.values()):limitations.append("UNCONFIRMED_FORM_FIELDS")
    content={"lesson":lesson}
    try:CONTRACT.validate_component("Content",content);assert_safe_payload(content)
    except (ContractViolation,UnsafePayload):return None
    purposes = {"KMONG-P08.2-F03":"cover_image", "KMONG-P08.2-F04":"detail_image", "KMONG-P08.2-F05":"intro_video"}
    by_url = {url: {purposes[key] for key, urls in media_roles.items() if url in urls} for url in media_urls}
    # One immutable purpose per URL; do not invent a role for a cross-gallery conflict.
    bindings = tuple((url, next(iter(roles))) for url, roles in by_url.items() if len(roles) == 1)
    if any(len(roles) > 1 for roles in by_url.values()):limitations.append("AMBIGUOUS_MEDIA_PURPOSE")
    return ImportProjection(content,tuple(dict.fromkeys(limitations)),tuple(media_urls),bindings)



def project_playa_form(form: JsonObject) -> ImportProjection | None:
    """Map only observed board fields; freeform price prose is not structured pricing."""
    from app.adapters.browser.board import _safe_playa_html
    from urllib.parse import urlsplit
    import re
    required={"title","description","category","body_html","image_urls","link_urls"}
    if not isinstance(form,dict) or not required <= set(form) <= required | {"format_partial"}:
        return None
    if "format_partial" in form and type(form["format_partial"]) is not bool:
        return None
    title, description, category=(form[k] for k in ("title","description","category"))
    if not all(isinstance(v,str) and v.strip() for v in (title,description,category)) or category not in {"음악홍보","구인","홍보"}:
        return None
    exact={"HIPHOPPLAYA-P05-F01":category}
    limits=["FREEFORM_PRICE_AND_PACKAGE_RELATION_UNVERIFIED"]
    rich=form["body_html"]
    if rich is not None:
        if not isinstance(rich,str) or not _safe_playa_html(rich):return None
        exact["HIPHOPPLAYA-P05-F03"]=rich
        import hashlib
        exact["description_sha256"]=hashlib.sha256(description.encode("utf-8")).hexdigest()
    if rich is None or form.get("format_partial"):
        limits.append("RICH_FORMAT_NOT_FULLY_RESTORABLE")
        exact["format_partial"]=True
    images=[]
    for url in form["image_urls"] if isinstance(form["image_urls"],list) else ():
        from app.services.lesson.playa_html import playa_image_reference
        if playa_image_reference(url) and url not in images:images.append(url)
    if images:
        exact["image_urls"]=images
        limits.append("EXTERNAL_IMAGE_REFERENCE_ONLY")
    if not isinstance(form["image_urls"],list) or not isinstance(form["link_urls"],list):return None
    links=list(dict.fromkeys(u for u in form["link_urls"] if isinstance(u,str) and is_safe_business_url(u)))
    if links:exact["link_urls"]=links
    content={"lesson":{"title":title,"description":description,"keywords":[category],
                       "summary":"Board fields: "+json.dumps(exact,ensure_ascii=False,separators=(",",":"),sort_keys=True)}}
    try:CONTRACT.validate_component("Content",content);assert_safe_payload(content)
    except (ContractViolation,UnsafePayload):return None
    return ImportProjection(content,tuple(limits),tuple(images))

def materialize_playa_images(candidate: ImportProjection, account_id: int, importer, *, within_deadline=lambda: True) -> ImportProjection:
    """Store only observed HipHopplaya image renditions. Keep source references separately."""
    from copy import deepcopy
    from app.services.lesson.playa_html import playa_image_reference
    if not candidate.media_urls:
        return candidate
    replacements={}
    for url in candidate.media_urls:
        if playa_image_reference(url)!=url or not within_deadline():
            raise ValueError("image evidence unavailable")
        replacements[url]=importer(account_id,url)
    content=deepcopy(candidate.content)
    lesson=content["lesson"]
    prefix="Board fields: "
    if not lesson.get("summary","").startswith(prefix):
        raise ValueError("image source correspondence unavailable")
    info=json.loads(lesson["summary"][len(prefix):])
    if info.get("image_urls")!=list(candidate.media_urls):
        raise ValueError("image source correspondence unavailable")
    info["image_material_urls"]=[replacements[u] for u in candidate.media_urls]
    lesson["summary"]=prefix+json.dumps(info,ensure_ascii=False,separators=(",",":"),sort_keys=True)
    CONTRACT.validate_component("Content",content)
    assert_safe_payload(content)
    return ImportProjection(content,tuple(v for v in candidate.limitations if v!="EXTERNAL_IMAGE_REFERENCE_ONLY"),
                            tuple(replacements[u] for u in candidate.media_urls))


def materialize_kmong_images(candidate: ImportProjection, account_id: int, importer, *, within_deadline=lambda: True) -> ImportProjection:
    """Replace only verified image references with immutable, account-owned files.

    Keep video links informational; never fetch a player or video file. This runs
    outside the DB transaction; orphaned final objects follow existing S03 cleanup.
    """
    from app.services.lesson.materials import media_reference
    from copy import deepcopy
    replacements = {}
    for url in candidate.media_urls:
        if media_reference(url, "image") == url:
            if not within_deadline():
                raise ValueError("import deadline exceeded")
            replacements[url] = importer(account_id, url)
    if not replacements:
        return candidate
    content = deepcopy(candidate.content)
    lesson = content["lesson"]
    summary = lesson.get("summary", "")
    lines = []
    for line in summary.splitlines():
        label, sep, value = line.partition(": ")
        if sep and label in {"크몽 대표 이미지 참조", "크몽 상세 이미지 참조"}:
            urls = json.loads(value)
            if not isinstance(urls, list) or any(url not in replacements for url in urls):
                raise ValueError("image role not verified")
            line = label + sep + json.dumps([replacements[url] for url in urls], ensure_ascii=False, separators=(",", ":"))
        lines.append(line)
    lesson["summary"] = "\n".join(lines)
    CONTRACT.validate_component("Content", content)
    assert_safe_payload(content)
    return ImportProjection(content, tuple(v for v in candidate.limitations if v != "EXTERNAL_IMAGES_NOT_IMPORTED_TO_PRIVATE_STORAGE"),
                            tuple(replacements.get(url, url) for url in candidate.media_urls),
                            tuple((replacements.get(url,url),purpose) for url,purpose in candidate.media_purposes))


def project_le_form(form: JsonObject) -> ImportProjection | None:
    """Keep visible board values; a bare price cannot establish billing scope."""
    import re
    if (not isinstance(form, dict) or not {"title", "description", "category", "price", "image_count"} <= set(form) <= {"title", "description", "category", "price", "image_count", "image_urls", "video_urls"}
            or form["category"] != "27718911" or type(form["image_count"]) is not int or form["image_count"] < 0
            or not all(isinstance(form[k], str) and form[k].strip() for k in ("title", "description"))
            or (form["price"] is not None and not isinstance(form["price"], str))):
        return None
    import hashlib
    exact = {"HIPHOPLE-P05.2-F01": form["category"],
             "description_sha256": hashlib.sha256(form["description"].encode("utf-8")).hexdigest()}
    limits = ["BOARD_RICH_FORMAT_AND_TAGS_NOT_IMPORTED"]
    from app.adapters.browser.board_read import le_attachment_reference
    from app.services.lesson.materials import youtube_reference
    images=form.get("image_urls",[])
    videos=form.get("video_urls",[])
    if not isinstance(images,list) or not isinstance(videos,list):
        return None
    if any(le_attachment_reference(u)!=u for u in images) or any(youtube_reference(u)!=u for u in videos):
        return None
    media=list(dict.fromkeys(images+videos))
    if images:
        exact["image_urls"]=images
        limits.append("EXTERNAL_IMAGE_REFERENCE_ONLY")
    elif form["image_count"]:
        limits.append("BOARD_IMAGES_NOT_IMPORTED")
    if videos:
        exact["video_urls"]=videos
        limits.append("EXTERNAL_VIDEO_LINK_NOT_ORIGINAL_FILE")
    lesson = {"title": form["title"], "description": form["description"]}
    if form["price"]:
        price = form["price"].strip()
        exact["HIPHOPLE-P05.2-F02"] = price
        # Reverse only the exact format emitted by the deterministic forward transform.
        match = re.fullmatch(r"(\ucd1d\uc561|\ud68c\ub2f9|\uc2dc\uac04\ub2f9) ([0-9]{1,3}(?:,[0-9]{3})*)\uc6d0(?: \u00b7 \ud68c\ub2f9 ([1-9][0-9]*)\ubd84)?(?: \u00b7 \ucd1d ([1-9][0-9]*)\ud68c)?(?: \u00b7 \ubd80\uac00\uc138 (\ud3ec\ud568|\ubcc4\ub3c4))?", price)
        if match:
            pricing = {"amount": int(match[2].replace(",", "")), "price_time_unit": {"\ucd1d\uc561": "TOTAL", "\ud68c\ub2f9": "PER_CLASS", "\uc2dc\uac04\ub2f9": "PER_HOUR"}[match[1]]}
            if match[3]: pricing["minutes_per_class"] = int(match[3])
            if match[4]: pricing["class_count"] = int(match[4])
            if match[5]: pricing["tax_included"] = match[5] == "\ud3ec\ud568"
            from app.services.preparation.engine import _hiphople_price
            if _hiphople_price([[{"pricing": pricing}]]) == price:
                lesson["packages"] = [{"pricing": pricing}]
        if "packages" not in lesson:
            limits.append("FREEFORM_PRICE_AND_PACKAGE_RELATION_UNVERIFIED")
    else:
        limits.append("PRICE_NOT_OBSERVED")
    lesson["summary"] = "Board fields: " + json.dumps(exact, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    content = {"lesson": lesson}
    try:
        CONTRACT.validate_component("Content", content)
        assert_safe_payload(content)
    except (ContractViolation, UnsafePayload):
        return None
    return ImportProjection(content, tuple(limits), tuple(media))


def project_prompie_form(form: JsonObject, *, service_identity=None) -> ImportProjection | None:
    """Map observed curriculum, not the shared service profile or payment account."""
    import re
    from app.adapters.browser.prompie_lesson import PROMPIE_IDS, PROMPIE_PREFIX
    keys = {PROMPIE_PREFIX + f for f in PROMPIE_IDS.values()}
    if not isinstance(form, dict) or set(form) != keys:
        return None
    facts = {name:form[PROMPIE_PREFIX + suffix] for name,suffix in PROMPIE_IDS.items()}
    if not all(isinstance(facts[k],str) and facts[k].strip() for k in ("title","purpose","level","location","period","description")):
        return None
    if facts["type"] not in ("private","small_group","big_group"):
        return None
    durations = facts["duration"] if isinstance(facts["duration"],list) else [facts["duration"]]
    prices = facts["price"] if isinstance(facts["price"],list) else [facts["price"]]
    from app.adapters.browser.prompie_lesson import canonical_price_input, WritePlanRejected
    try:
        prices = [canonical_price_input(v) for v in prices]
    except WritePlanRejected:
        return None
    # Preserve canonical approved price values for future comparison, including
    # the exact array versus single-field shape of the observed form.
    form = {**form, PROMPIE_PREFIX + "F08": prices if isinstance(facts["price"],list) else prices[0]}
    titles, texts = facts["stage_title"], facts["stage_text"]
    if (not 1 <= len(durations) == len(prices) <= 10 or not all(isinstance(d,str) and re.fullmatch(r"[1-9][0-9]*\ubd84",d) for d in durations)
            or not all(isinstance(v,str) and re.fullmatch(r"[0-9]{1,10}",v) for v in prices)
            or not isinstance(titles,list) or not isinstance(texts,list) or not 1 <= len(titles)==len(texts)<=10
            or not all(isinstance(t,str) and t.strip() for t in titles) or not all(isinstance(t,str) for t in texts)):
        return None
    package = {"title":facts["title"], "description":facts["description"],
               "curriculum":{"items":[{"title":title,**({"description":text} if text.strip() else {})} for title,text in zip(titles,texts,strict=True)],
                             "stages":[{"title":title,"item_indices":[i]} for i,title in enumerate(titles)]}}
    package["participants"]={"purposes":[facts["purpose"]],"levels":[facts["level"]]}
    if facts["type"] == "private":
        package["participants"].update(min=1,max=1)
    if len(prices)==1:
        package["pricing"]={"amount":int(prices[0]),"price_time_unit":"PER_CLASS","minutes_per_class":int(durations[0][:-1])}
        match=re.fullmatch(r"\ucd1d ([1-9][0-9]*)\ud68c",facts["period"])
        if match: package["pricing"]["class_count"]=int(match[1])
    # Only reverse a known exact, publicly shareable online venue format.
    # General location prose is retained in the original form, never guessed.
    match = re.fullmatch(r"온라인 · ([^\r\n]+)", facts["location"])
    if match and match[1].strip() == match[1] and "http" not in match[1].lower():
        from app.services.preparation.engine import _public_location_text
        candidate_location = {"mode":"ONLINE","online_meeting_place":match[1]}
        candidate_schedule = [{"location":candidate_location}]
        if _public_location_text([[{"schedule":candidate_schedule}]]) == facts["location"]:
            package["schedule"] = candidate_schedule
    limits=["PRICE_TAX_AND_GROUP_SCOPE_UNVERIFIED", "LOCATION_PRESERVED_AS_TYPED_SOURCE_WHEN_UNRESOLVED"]
    if len(prices)>1: limits.append("MULTIPLE_PRICE_OPTIONS_PRESERVED_WITHOUT_PACKAGE_INFERENCE")
    if facts["type"]!="private": limits.append("GROUP_SIZE_UNVERIFIED")
    content={"lesson":{"title":facts["title"],"description":facts["description"],"packages":[package],
                        "platform_source":{"prompie":form}}}
    if service_identity is not None:
        from app.adapters.browser.prompie_service_catalog import validated_service_identity, reverse_service_subject
        try:
            identity=validated_service_identity(service_identity)
        except ValueError:
            return None
        content["lesson"]["platform_source"]["prompie_service"]=identity
        subject=reverse_service_subject(identity["label"])
        if subject:
            content["lesson"]["subject"]=subject
    try:
        CONTRACT.validate_component("Content",content)
        assert_safe_payload(content)
    except (ContractViolation,UnsafePayload):
        return None
    return ImportProjection(content,tuple(limits))


def project_soomgo_form(form: JsonObject) -> ImportProjection | None:
    """Inverse of the verified shared profile fields, not a listing CRUD claim.

    Missing values are omitted, request priorities are not lesson constraints,
    and external social links remain explicit public links in profile.description.
    """
    from app.services.preparation.engine import _extract_public_link, UnresolvedMapping
    from urllib.parse import urlsplit

    direct = {
        "SOOMGO-P06.1-F01": ("profile", "activity_name", 30),
        "SOOMGO-P06.1-F02": ("profile", "summary", 80),
        "SOOMGO-P06.2-F01": ("lesson", "description", None),
    }
    roles = dict(zip(
        (f"SOOMGO-P06.1-F{i:02d}" for i in range(6, 12)),
        ("homepage", "facebook", "x", "instagram", "blog", "kakaostory"),
        strict=True,
    ))
    from app.services.lesson.soomgo_education_candidate import (
        EDUCATION_RECORDS_FIELD, observed_education_records, education_to_credential,
    )
    education = {"SOOMGO-EDUCATION-SCHOOL", "SOOMGO-EDUCATION-MAJOR", EDUCATION_RECORDS_FIELD}
    preferences = {f"SOOMGO-PREF-{i:02d}" for i in range(1, 17)}
    from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
    faq_fields = {f"SOOMGO-QNA-{i}": q for i,q in enumerate(FAQ_QUESTIONS,1)}
    allowed = set(direct) | set(roles) | education | preferences | set(faq_fields) | {"SOOMGO-OFFERED-SERVICES"}
    if not isinstance(form, dict) or not set(form) <= allowed:
        return None
    content = {}
    for field, (section, key, maximum) in direct.items():
        value = form.get(field)
        if value is None or value == "":
            continue
        if not isinstance(value, str) or not value.strip() or (maximum and len(value) > maximum):
            return None
        content.setdefault(section, {})[key] = value
    links = []
    for field, role in roles.items():
        value = form.get(field)
        if value is None or value == "":
            continue
        if not isinstance(value, str) or not is_safe_business_url(value) or urlsplit(value).scheme != "https":
            return None
        label = "Website" if role == "homepage" else role
        line = f"{label}: {value}"
        try:
            if _extract_public_link(role)([line]) != value:
                return None
        except UnresolvedMapping:
            return None
        links.append({"kind":role.upper(),"url":value})
    if links:
        content.setdefault("profile", {})["public_links"] = links
    if EDUCATION_RECORDS_FIELD in form:
        # Full, date-preserving observation is mutually exclusive with legacy
        # scalars. No native identity or proof URL is retained in lesson data.
        if {"SOOMGO-EDUCATION-SCHOOL", "SOOMGO-EDUCATION-MAJOR"} & set(form):
            return None
        try:
            facts = observed_education_records(form[EDUCATION_RECORDS_FIELD])
        except ValueError:
            return None
        content.setdefault("profile", {})["credentials"] = [education_to_credential(f) for f in facts]
    school, major = (form.get("SOOMGO-EDUCATION-SCHOOL"), form.get("SOOMGO-EDUCATION-MAJOR"))
    for value, maximum in ((school, 50), (major, 20)):
        if value not in (None, "") and (not isinstance(value, str) or not value.strip() or len(value)>maximum or "\n" in value or "\r" in value):
            return None
    if major and not school:
        return None
    if school:
        description = "학교: " + school
        if major:
            description += "\n전공: " + major
        content.setdefault("profile", {})["credentials"] = [{"type": "학력", "description": description}]
    if any(type(form[field]) is not bool for field in preferences & set(form)):
        return None
    faq = []
    for field, question in faq_fields.items():
        value = form.get(field)
        if value is None or value == "":
            continue
        if not isinstance(value,str) or not value.strip() or len(value)>500:
            return None
        faq.append({"question":question,"answer":value})
    if faq:
        content.setdefault("lesson",{})["faq"] = faq
    categories=form.get("SOOMGO-OFFERED-SERVICES")
    if categories is not None:
        if not isinstance(categories,list) or not 1<=len(categories)<=20 or not all(isinstance(c,str) and c.strip() for c in categories) or len(set(categories))!=len(categories):
            return None
        content.setdefault("lesson",{})["keywords"]=categories
    if not content:
        return None
    limits = ["SHARED_PROFILE_NOT_INDEPENDENT_LISTING", "PRICING_AND_PACKAGE_DETAILS_NOT_OBSERVED",
              "MEDIA_UPLOAD_AND_ORIGINAL_NOT_OBSERVED"]
    if preferences & set(form):
        limits.append("REQUEST_PRIORITY_IS_NOT_LESSON_CONSTRAINT")
    try:
        CONTRACT.validate_component("Content", content)
        # "credentials" here is the validated academic-history field, not an
        # authentication credential. Keep the generic Operations guard intact.
        safe_content = {**content, "profile": dict(content.get("profile", {}))}
        academic = safe_content["profile"].pop("credentials", [])
        assert_safe_payload(safe_content)
        assert_safe_payload(academic)
    except (ContractViolation, UnsafePayload):
        return None
    return ImportProjection(content, tuple(limits))


class VerifiedDetailImportProjector:
    """Map verified title and description observations into the corresponding lesson fields."""

    def __call__(self, target: ExternalDetail, fields: tuple[ObservedField, ...],
                 snapshot: "ReferenceSnapshot") -> ImportProjection | None:
        reference = snapshot.reference
        if (snapshot.platform_id != target.platform_id or snapshot.version < 1
                or not isinstance(reference, dict) or reference.get("version") != snapshot.version
                or canonical_digest(reference) != snapshot.digest or not is_safe_business_url(target.url)):
            return None
        if snapshot.homepage_url == "https://soomgo.com":
            import re
            from app.adapters.browser.soomgo_services import PUBLIC_PROFILE_PATTERN, PUBLIC_PROFILE_REFERENCE
            from app.adapters.browser.soomgo_quote import quote_bookmark_id, quote_reference_supported, project_quote_form
            if quote_bookmark_id(target.url) is not None:
                forms=[f for f in fields if f.field_id=="soomgo_quote_form"]
                if (not quote_reference_supported(reference) or len(forms)!=1
                        or forms[0].state is not FieldState.PRESENT or not forms[0].evidence_ref):
                    return None
                return project_quote_form(forms[0].value)
            forms=[f for f in fields if f.field_id=="soomgo_form"]
            if (snapshot.version < 3 or not any(p.get("page_url") == PUBLIC_PROFILE_REFERENCE for p in reference.get("pages", []))
                    or len(forms)!=1 or not re.fullmatch(PUBLIC_PROFILE_PATTERN,target.url)
                    or forms[0].state is not FieldState.PRESENT or not forms[0].evidence_ref):
                return None
            return project_soomgo_form(forms[0].value)
        if snapshot.homepage_url == "https://prompie.com":
            from app.adapters.browser.prompie_lesson import ID_RE
            forms = [field for field in fields if field.field_id == "prompie_form"]
            if len(forms)!=1 or not ID_RE.fullmatch(target.url) or forms[0].state is not FieldState.PRESENT or not forms[0].evidence_ref:
                return None
            identities = [field for field in fields if field.field_id == "prompie_service_identity"]
            if identities and (len(identities)!=1 or identities[0].state is not FieldState.PRESENT or not identities[0].evidence_ref):
                return None
            return project_prompie_form(forms[0].value,service_identity=identities[0].value if identities else None)
        if snapshot.homepage_url == "https://hiphople.com":
            from app.adapters.browser.board import LE, _id
            le_forms = [field for field in fields if field.field_id == "le_form"]
            if (len(le_forms) != 1 or _id(LE.detail, target.url) is None
                    or le_forms[0].state is not FieldState.PRESENT or not le_forms[0].evidence_ref):
                return None
            return project_le_form(le_forms[0].value)
        board_forms=[field for field in fields if field.field_id=="playa_form"]
        if board_forms:
            from app.adapters.browser.board import PLAYA, _id
            if (len(board_forms)!=1 or snapshot.homepage_url!=PLAYA.origin or _id(PLAYA.detail,target.url) is None
                    or board_forms[0].state is not FieldState.PRESENT or not board_forms[0].evidence_ref):
                return None
            return project_playa_form(board_forms[0].value)
        forms=[field for field in fields if field.field_id=="kmong_form"]
        if forms:
            if len(forms)!=1 or forms[0].state is not FieldState.PRESENT or not forms[0].evidence_ref or snapshot.homepage_url!="https://kmong.com":return None
            return project_kmong_form(forms[0].value)
        titles = [field for field in fields if field.field_id == "title"]
        descriptions = [field for field in fields if field.field_id == "description"]
        if len(titles) != 1 or len(descriptions) > 1:
            return None
        lesson = {"title": titles[0].value}
        if descriptions:
            lesson["description"] = descriptions[0].value
        content = {"lesson": lesson}
        if any(field.state is not FieldState.PRESENT or not isinstance(field.value, str) or not field.value.strip()
               or not isinstance(field.evidence_ref, str) or not field.evidence_ref.strip()
               for field in (*titles, *descriptions)):
            return None
        try:
            CONTRACT.validate_component("Content", content)
            assert_safe_payload(content)
        except (ContractViolation, UnsafePayload):
            return None
        return ImportProjection(content)


class ImportProjector(Protocol):
    def __call__(self, target: ExternalDetail, fields: tuple[ObservedField, ...],
                 snapshot: "ReferenceSnapshot") -> ImportProjection | None:
        """Return validated candidate content, or None if mapping evidence is insufficient."""
        ...
