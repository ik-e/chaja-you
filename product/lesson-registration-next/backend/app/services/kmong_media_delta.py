"""Bounded one-to-one replacement on a pinned native media control."""
from copy import deepcopy
import re

from app.services.kmong_delta import CATEGORIES, TITLE_LIST, MEDIA, unchanged_media

FIELD = "KMONG-P08.2-F03"
ROLE = "cover_image"
DETAIL_FIELD = "KMONG-P08.2-F04"
VIDEO_FIELD = "KMONG-P08.2-F05"
from app.adapters.browser.kmong_curriculum_image import FIELD as CURRICULUM_FIELD, DELETE as CURRICULUM_DELETE
ROLES = {FIELD: ROLE, DETAIL_FIELD: "detail_image", VIDEO_FIELD:"intro_video", CURRICULUM_FIELD:"curriculum_image"}
MODULES = {FIELD:"MAIN_GALLERY", DETAIL_FIELD:"IMAGE_GALLERY", VIDEO_FIELD:"VIDEO_GALLERY"}


def supports_gallery_replacement(reference, field):
    """A known native button alone is not an approved reference action."""
    module=MODULES.get(field)
    if not isinstance(reference,dict) or (module is None and field!=CURRICULUM_FIELD):
        return False
    kind,selector=("pattern",CURRICULUM_DELETE) if field==CURRICULUM_FIELD else ("fixed",f'css=#{module} button:has-text("삭제")')
    pins=[i for p in reference.get("pages",[]) if p.get("page_url","").startswith("https://kmong.com/my-gigs/edit/") for i in p.get("items",[])
          if i.get("locator",{}).get(kind)==selector]
    return len(pins)==1 and sum(a.get("type")=="CLICK" and not a.get("effect") for a in pins[0].get("actions",[]))==1


def _material_pair(materials, position, role=ROLE, source_target="/latest/lesson", row_index=None):
    if type(position) is not int or position < 0:
        return None
    if role=="curriculum_image":
        if not isinstance(source_target,str) or not re.fullmatch(r"/latest/lesson/packages/[0-9]+/curriculum/(?:items/[0-9]+|classes/[0-9]+/stages/[0-9]+)",source_target):
            return None
    elif source_target!="/latest/lesson":
        return None
    old_path=f"/applied/{position}/content"+source_target[len("/latest"):]
    if role=="curriculum_image" and "/curriculum/classes/" in source_target and type(row_index) is int and row_index>=0:
        flat=f"/applied/{position}/content/lesson/packages/0/curriculum/items/{row_index}"
        candidates={path for m in materials if m.get("purpose")==role for path in m.get("targets",[]) if path in (old_path,flat)}
        if len(candidates)!=1:return None
        old_path=next(iter(candidates))
    new=[m for m in materials if m.get("purpose")==role and source_target in m.get("targets",[])]
    old=[m for m in materials if m.get("purpose")==role and old_path in m.get("targets",[])]
    if len(old)!=1 or len(new)!=1 or old[0]["url"]==new[0]["url"]:
        return None
    if not unchanged_media([m for m in materials if m is not old[0] and m is not new[0]],position):
        return None
    if (any(t.startswith("/latest/") for t in old[0]["targets"])
            or any(t.startswith("/latest/") and t!=source_target for t in new[0]["targets"])
            or any(t.startswith(f"/applied/{position}/") and t!=old_path for t in old[0]["targets"])
            or any(t.startswith(f"/applied/{position}/") for t in new[0]["targets"])):
        return None
    if role=="intro_video":
        from uuid import UUID
        try:
            a,b=old[0]["url"],new[0]["url"]
            if a.rsplit("/",1)[0]!=b.rsplit("/",1)[0] or not a.rsplit("/",1)[0].endswith("/materials"):
                return None
            if any(str(UUID(v.rsplit("/",1)[1]))!=v.rsplit("/",1)[1] for v in (a,b)):
                return None
        except (TypeError,ValueError,AttributeError):
            return None
    return old[0]["url"],new[0]["url"]


def valid_media_guard(guard):
    if not isinstance(guard,dict):
        return False
    expected={"version","field","title","categories","before","after","old_local_url","position","context"}
    if guard.get("field")==CURRICULUM_FIELD:
        expected.add("row_binding")
    if (set(guard)!=expected
            or guard["version"]!=3 or not isinstance(guard["field"],str) or guard["field"] not in ROLES or type(guard["position"]) is not int or guard["position"]<0):
        return False
    before,after,context=guard["before"],guard["after"],guard["context"]
    if (not isinstance(guard["title"],str) or not guard["title"].strip()
            or not isinstance(guard["categories"],list) or len(guard["categories"])!=3
            or not all(isinstance(v,str) and v.strip() for v in guard["categories"])
            or not isinstance(before,list) or len(before)!=1 or not isinstance(before[0],dict)
            or not isinstance(after,list) or len(after)!=1
            or not isinstance(after[0],str) or not isinstance(guard["old_local_url"],str)
            or after[0]==guard["old_local_url"] or not isinstance(context,dict) or guard["field"] in context):
        return False
    old=before[0]
    if context.get(TITLE_LIST)!=guard["title"] or [context.get(k) for k in CATEGORIES]!=guard["categories"]:
        return False
    if guard["field"]==CURRICULUM_FIELD:
        row=guard["row_binding"]
        descriptions=context.get("KMONG-P08.5-F04")
        return (isinstance(row,dict) and set(row)=={"row_index","source_target","url"}
                and type(row["row_index"]) is int and isinstance(descriptions,list)
                and 0<=row["row_index"]<len(descriptions) and isinstance(descriptions[row["row_index"]],str)
                and isinstance(row["source_target"],str) and re.fullmatch(r"/latest/lesson/packages/[0-9]+/curriculum/(?:items/[0-9]+|classes/[0-9]+/stages/[0-9]+)",row["source_target"]) is not None
                and row["url"]==after[0] and set(old)=={"row_index","file_name"} and old["row_index"]==row["row_index"]
                and isinstance(old["file_name"],str) and re.fullmatch(r"[A-Za-z0-9_-]+[.](?:png|jpe?g)",old["file_name"],re.I) is not None)
    if guard["field"]==VIDEO_FIELD:
        return (set(old)=={"file_name"} and isinstance(old["file_name"],str)
                and re.fullmatch(r"[A-Za-z0-9_-]+[.]mp4",old["file_name"],re.I) is not None)
    if set(old)!={"file_name","url"}:
        return False
    name=old["file_name"]; url=old["url"]
    if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_-]+\.(?:png|jpe?g)",name,re.I) or not isinstance(url,str):
        return False
    return url=="https://static.cdn.kmong.com/gigs/"+name


def media_routes_match(materials,basis):
    guard=basis["pins"]["kmong_delta_guard"]
    if not valid_media_guard(guard):
        return False
    items=basis.get("plan_items",[]);files=basis.get("material_files",[])
    if guard["field"]==CURRICULUM_FIELD and (len(items)!=1 or items[0].get("row_bindings")!=[guard["row_binding"]]):
        return False
    return (_material_pair(materials,guard["position"],ROLES[guard["field"]],guard.get("row_binding",{}).get("source_target","/latest/lesson"),guard.get("row_binding",{}).get("row_index"))==(guard["old_local_url"],guard["after"][0])
            and len(items)==len(files)==1 and items[0].get("field_id")==guard["field"]
            and items[0].get("value")==guard["after"]
            and items[0].get("kmong_delta_guard")==guard
            and files[0].get("url")==guard["after"][0])


def derive_media_edit(lesson,applied,result,observed,material_files,reference=None):
    if result.error or observed.get("KMONG-OWNER-REGISTRATION-STATUS")!="승인 전":
        return None
    position=next((i for i,v in enumerate(lesson.applied or []) if v==applied),None)
    pairs=[]
    for field,role in ROLES.items():
        if field!=FIELD and not supports_gallery_replacement(reference,field):
            continue
        row_binding=None
        if field==CURRICULUM_FIELD:
            rows=[r for r in result.items if r.get("field_id")==field]
            if len(rows)!=1 or not isinstance(rows[0].get("row_bindings"),list) or len(rows[0]["row_bindings"])!=1:
                continue
            row_binding=rows[0]["row_bindings"][0]
            if not isinstance(row_binding,dict) or set(row_binding)!={"row_index","source_target","url"}:
                continue
        pair=_material_pair(lesson.materials or [],position,role,row_binding["source_target"] if row_binding else "/latest/lesson",row_binding["row_index"] if row_binding else None)
        if pair is not None:
            pairs.append((field,pair,row_binding))
    if len(pairs)!=1:
        return None
    field,(old,new),row_binding=pairs[0]
    # No unapproved text or structural update bundled with a cover replacement.
    if any(u.get("target") not in MEDIA for u in result.unresolved):
        return None
    if any(r.get("field_id") not in MEDIA and r.get("status") in {"READY","NEEDS_CONFIRM"}
           and r.get("applied_diff")!="SAME" for r in result.items):
        return None
    rows=[r for r in result.items if r.get("field_id")==field]
    files=[f for f in material_files if f.get("url")==new]
    if len(rows)!=1 or len(files)!=1 or rows[0].get("value")!=[new] or rows[0].get("status") not in {"READY","NEEDS_CONFIRM"}:
        return None
    title=observed.get(TITLE_LIST);categories=[observed.get(k) for k in CATEGORIES]
    context={k:deepcopy(v) for k,v in observed.items() if k not in {field,"KMONG-OWNER-REGISTRATION-STATUS"}}
    guard={"version":3,"field":field,"title":title,"categories":categories,"before":observed.get(field),
           "after":[new],"old_local_url":old,"position":position,"context":context}
    if row_binding is not None:
        guard["row_binding"]=deepcopy(row_binding)
    if not valid_media_guard(guard):
        return None
    row={**rows[0],"applied_value":[old],"applied_diff":"CHANGED"}
    return row,guard,files


def confirmed_media_replacement(materials,basis,position):
    guard=basis["pins"]["kmong_delta_guard"]
    if guard["position"]!=position or not media_routes_match(materials,basis):
        raise ValueError("approved media route changed")
    target=f"/applied/{position}/content"+guard.get("row_binding",{}).get("source_target","/latest/lesson")[len("/latest"):]
    if guard["field"]==CURRICULUM_FIELD and "/curriculum/classes/" in target:
        flat=f"/applied/{position}/content/lesson/packages/0/curriculum/items/{guard['row_binding']['row_index']}"
        candidates={path for m in materials if m.get("purpose")=="curriculum_image" and m["url"]==guard["old_local_url"] for path in m.get("targets",[]) if path in (target,flat)}
        if len(candidates)!=1:raise ValueError("ambiguous applied stage")
        target=next(iter(candidates))

    out=[]
    for material in materials:
        paths=list(material["targets"])
        if material["url"]==guard["old_local_url"] and material.get("purpose")==ROLES[guard["field"]]:
            paths=[path for path in paths if path!=target]
        if material["url"]==guard["after"][0] and material.get("purpose")==ROLES[guard["field"]]:
            paths=list(dict.fromkeys([*paths,target]))
        if paths:
            out.append({**material,"targets":paths})
    return out
