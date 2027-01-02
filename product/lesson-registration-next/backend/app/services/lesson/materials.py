"""L7 scoped material merge (SERVICE-API-DETAILED L04/L05 자료 범위; DB V12 valid_material_targets).

- Saving snapshot S replaces only S pointers; other snapshots' pointers and unlinked materials are preserved.
- Requests may only carry pointers under /S/ (never another snapshot or /applied/...).
- New unlinked materials may be added; removing an independent unlinked material is out of current scope.
- Every pointer must resolve to an existing JSON object in the resulting row.
"""
import re
import json
from dataclasses import replace
from datetime import datetime
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from app.ports.types import LessonRow, OperationType

MATERIAL_PURPOSES = frozenset({"cover_image", "detail_image", "intro_video", "curriculum_image"})


def purpose_target_matches(purpose, target):
    if purpose not in MATERIAL_PURPOSES:
        return False
    if target.startswith("/applied/"):
        return True  # observational association; not a source assignment
    if purpose == "curriculum_image":
        return bool(re.fullmatch(r"/(?:draft|latest)/lesson/packages/(?:0|[1-9][0-9]*)/curriculum(?:/items/(?:0|[1-9][0-9]*)|/classes/(?:0|[1-9][0-9]*)/stages/(?:0|[1-9][0-9]*))?", target))
    return target in ("/draft/lesson", "/latest/lesson")


_INDEX = re.compile(r"^(0|[1-9][0-9]*)$")


def latest_materials(materials):
    """Only source references relevant to the approval, not earlier goals' applied pointers."""
    result = []
    for material in materials:
        targets = [t for t in material["targets"] if t == "/latest" or t.startswith("/latest/")]
        if targets:
            result.append({**material, "targets": targets})
    return result


def typed_material_route_matches(material, items, homepage):
    """Never treat merely pinned bytes as proof of a typed media destination."""
    role, url = material.get("purpose"), material["url"]
    if role is None:
        return True
    if homepage == "https://kmong.com":
        if role == "curriculum_image":
            from app.adapters.browser.kmong_curriculum_image import FIELD, INPUT
            return any(i.get("field_id")==FIELD and (i.get("binding") or {}).get("locator")==INPUT
                       and url in i.get("value", []) and any(r.get("url")==url and r.get("source_target") in material.get("targets", [])
                       for r in i.get("row_bindings", [])) for i in items)
        slots = {"cover_image": ("KMONG-P08.2-F03", "MAIN_GALLERY"),
                 "detail_image": ("KMONG-P08.2-F04", "IMAGE_GALLERY"),
                 "intro_video": ("KMONG-P08.2-F05", "VIDEO_GALLERY")}
        if role not in slots:
            return False
        field, gallery = slots[role]
        return any(i.get("field_id") == field
                   and (i.get("binding") or {}).get("locator") == f'css=#{gallery} input[type="file"]'
                   and isinstance(i.get("value"), list) and url in i["value"] for i in items)
    if homepage == "https://hiphople.com":
        if role == "intro_video":
            link = youtube_reference(url)
            return bool(link and any(i.get("field_id") == "HIPHOPLE-P05-F02"
                                     and link in str(i.get("value", ""))
                                     and any(src.get("quote") == url for src in i.get("sources", [])) for i in items))
        return any(i.get("field_id") == "HIPHOPLE-P05-F03"
                   and isinstance(i.get("value"), list) and url in i["value"] for i in items)
    # No new write route is asserted for other platforms.
    return False


def partition_optional_materials(materials, homepage):
    """Deterministic per-purpose omission, never delete the source.
    Unknown legacy roles and supported fields remain subject to strict preflight.
    Only the separately observed optional media paths may be withheld.
    """
    selected, omitted = [], []
    for material in materials:
        role, url = material.get("purpose"), material["url"]
        reason = None
        if role in MATERIAL_PURPOSES:
            if role == "intro_video" and public_video_reference(url) and not youtube_reference(url):
                reason = "OPTIONAL_ROUTE_UNVERIFIED"
            elif homepage == "https://prompie.com":
                reason = "NO_CURRICULUM_MEDIA_FIELD"
            elif homepage == "https://hiphopplaya.com":
                reason = "OPTIONAL_ROUTE_UNVERIFIED"
            elif homepage == "https://soomgo.com":
                reason = "OPTIONAL_ROUTE_UNVERIFIED"
            elif homepage == "https://hiphople.com" and role == "intro_video" and not youtube_reference(url):
                reason = "OPTIONAL_ROUTE_UNVERIFIED"
        if reason is None:
            selected.append(material)
        else:
            omitted.append({"url": url, "purpose": role, "reason": reason})
    return selected, omitted


def confirmed_kmong_create_materials(materials, basis, position, applied_content=None):
    """Associate only originally approved, transferred and confirmed image routes.

    Do not associate excluded, untyped, draft-only or unconfirmed media. The
    caller must have reached W03's confirmed-effect transaction.
    """
    transferred = {f.get("url") for f in basis.get("material_files", [])}
    plan = basis.get("plan_items", [])
    result = []
    for material in materials:
        target = f"/applied/{position}/content/lesson"
        if (material.get("purpose") in {"cover_image", "detail_image", "curriculum_image", "intro_video"}
                and any(t.startswith("/latest/lesson") for t in material.get("targets", []))
                and material.get("url") in transferred
                and typed_material_route_matches(material, plan, "https://kmong.com")):
            if material.get("purpose") == "curriculum_image" and isinstance(applied_content, dict):
                # One package + exact source item and approved native description
                # prove an applied row association without guessing package order.
                from app.adapters.browser.kmong_curriculum_image import FIELD
                packages = applied_content.get("lesson", {}).get("packages", [])
                bindings = [r for item in plan if item.get("field_id") == FIELD
                            for r in item.get("row_bindings", []) if r.get("url") == material["url"]]
                descriptions = next((i.get("value") for i in plan if i.get("field_id") == "KMONG-P08.5-F04"), [])
                if len(packages) == len(bindings) == 1:
                    row = bindings[0].get("row_index")
                    items = packages[0].get("curriculum", {}).get("items", [])
                    source = bindings[0].get("source_target")
                    if (type(row) is int and 0 <= row < len(items) and row < len(descriptions)
                            and (source == f"/latest/lesson/packages/0/curriculum/items/{row}" or (isinstance(source,str) and re.fullmatch(r"/latest/lesson/packages/0/curriculum/classes/[0-9]+/stages/[0-9]+",source)))
                            and items[row].get("title") == descriptions[row]):
                        target += f"/packages/0/curriculum/items/{row}"
            result.append({**material, "targets": list(dict.fromkeys([*material["targets"], target]))})
        else:
            result.append(material)
    return result


def approved_material_routes_match(materials, basis, purpose, homepage):
    pins = basis.get("pins", {})
    if pins.get("kmong_delta_guard") is not None:
        from app.services.kmong_delta import valid_guard, valid_observed_guard, unchanged_media
        guard = pins["kmong_delta_guard"]
        position = pins.get("kmong_preserved_media_index")
        if isinstance(guard,dict) and guard.get("version")==3:
            from app.services.kmong_media_delta import media_routes_match
            return purpose=="UPDATE" and homepage=="https://kmong.com" and media_routes_match(materials,basis)
        if isinstance(guard, dict) and guard.get("version") == 2:
            items = basis.get("plan_items", [])
            return (purpose == "UPDATE" and homepage == "https://kmong.com"
                    and valid_observed_guard(guard) and type(position) is int and position >= 0
                    and not basis.get("material_files") and len(items) == len(guard["after"])
                    and {i.get("field_id") for i in items} == set(guard["after"])
                    and all(i.get("kmong_delta_guard") == guard for i in items)
                    and unchanged_media(materials, position))
        return (purpose == "UPDATE" and homepage == "https://kmong.com"
                and valid_guard(guard) and type(position) is int and position >= 0
                and not basis.get("material_files") and len(basis.get("plan_items", [])) == 1
                and basis["plan_items"][0].get("kmong_delta_guard") == guard
                and unchanged_media(materials, position))
    source = latest_materials(materials)
    files = basis.get("material_files", [])
    planned_omissions = basis.get("omitted_materials")
    if planned_omissions is not None:
        selected, omitted = partition_optional_materials(source, homepage)
        if (purpose not in ("CREATE", "UPDATE") or planned_omissions != omitted
                or basis.get("omitted_material_count") != len(omitted)):
            return False
        # No omitted asset may be staged for external upload.
        if {m["url"] for m in omitted} & {f.get("url") for f in files}:
            return False
        source = selected
    elif basis.get("omitted_material_count") is not None:
        # Read old approved preparations without silently widening their authority.
        omitted = basis["omitted_material_count"]
        return (purpose == "CREATE" and homepage == "https://prompie.com"
                and type(omitted) is int and omitted > 0 and omitted == len(source)
                and not files)
    urls = {f.get("url") for f in files}
    return all((m["url"] in urls or (m.get("purpose") == "intro_video" and youtube_reference(m["url"])))
               and typed_material_route_matches(m, basis.get("plan_items", []), homepage)
               for m in source)



def restore_imported_material_purposes(row: LessonRow, get_operation) -> list[dict[str, Any]]:
    """Resolve roles for old I01 records only using confirmed applied evidence.

    A read does not mutate rows. A subsequent snapshot save uses the same
    restored roles in its merge transaction. Unknown/conflicting roles stay unknown.
    """
    labels={"크몽 대표 이미지 참조":"cover_image", "크몽 상세 이미지 참조":"detail_image", "크몽 동영상 참조":"intro_video"}
    by_target={}
    for index, applied in enumerate(row.applied or []):
        url=applied.get("url", "")
        if not re.fullmatch(r"https://kmong\.com/gig/[0-9]+",url): continue
        record=get_operation(applied.get("record_id")) if isinstance(applied.get("record_id"),int) else None
        if not record or record.type != OperationType.END or record.account_id != row.account_id: continue
        evidence=record.data.get("result",{}); result=evidence.get("result",{})
        if (record.data.get("outcome")!="SUCCESS" or result.get("result")!="confirmed" or result.get("lesson_id")!=str(row.id)
                or result.get("url")!=url or not isinstance(evidence.get("basis",{}).get("source_work_id"),int)): continue
        summary=applied.get("content",{}).get("lesson",{}).get("summary", "")
        if not isinstance(summary,str):continue
        by_url={}
        for label,purpose in labels.items():
            lines=[line[len(label)+2:] for line in summary.splitlines() if line.startswith(label+": ")]
            if len(lines)!=1:continue
            try:urls=json.loads(lines[0])
            except (ValueError,TypeError):continue
            if not isinstance(urls,list) or any(not isinstance(u,str) for u in urls):continue
            for u in urls:by_url.setdefault(u,set()).add(purpose)
        by_target[f"/applied/{index}/content/lesson"]=by_url
    restored=[]
    for material in row.materials:
        target_paths=material.get("targets",[])
        applied_paths=[t for t in target_paths if t.startswith("/applied/")]
        if (not material.get("purpose") and applied_paths and all(t in by_target for t in applied_paths)
                and all(t in applied_paths or t in ("/draft/lesson","/latest/lesson") for t in target_paths)):
            sets=[by_target[t].get(material["url"],set()) for t in applied_paths]
            if sets and all(roles==sets[0] for roles in sets) and len(sets[0])==1:
                restored.append({**material,"purpose":next(iter(sets[0]))});continue
        restored.append(material)
    return restored


class MaterialError(ValueError):
    """Material request violates scope or pointer rules (422)."""


def _decode(token: str) -> str:
    return token.replace("~1", "/").replace("~0", "~")


def pointer_resolves(row: dict[str, Any], pointer: str) -> bool:
    """row = {"draft": ..., "latest": ..., "applied": [...]}. True when the pointer names an existing object."""
    if not pointer.startswith("/"):
        return False
    node: Any = row
    for raw in pointer[1:].split("/"):
        token = _decode(raw)
        if isinstance(node, dict):
            if token not in node:
                return False
            node = node[token]
        elif isinstance(node, list):
            if not _INDEX.match(token) or int(token) >= len(node):
                return False
            node = node[int(token)]
        else:
            return False
    return isinstance(node, dict)


def _prefix(snapshot: str) -> str:
    return f"/{snapshot}/"


def remove_snapshot_pointers(materials: list[dict[str, Any]], snapshot: str) -> list[dict[str, Any]]:
    prefix = _prefix(snapshot)
    return [{**m, "targets": [t for t in m["targets"] if not t.startswith(prefix)]} for m in materials]


def _validate_original_filename(material: dict[str, Any]) -> None:
    if "original_filename" not in material:
        return
    name = material["original_filename"]
    if (not isinstance(name, str) or not 1 <= len(name) <= 255 or name in (".", "..")
            or "/" in name or chr(92) in name or any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in name)):
        raise MaterialError("invalid original filename")


def merge_snapshot_materials(existing: list[dict[str, Any]], requested: list[dict[str, Any]],
                             snapshot: str) -> list[dict[str, Any]]:
    prefix = _prefix(snapshot)
    seen: set[str] = set()
    for material in requested:
        _validate_original_filename(material)
        if material["url"] in seen:
            raise MaterialError("duplicate material url")
        seen.add(material["url"])
        if "purpose" in material and (material["purpose"] not in MATERIAL_PURPOSES or any(not purpose_target_matches(material["purpose"], t) for t in material["targets"])):
            raise MaterialError("material purpose or target mismatch")
        if any(not t.startswith(prefix) for t in material["targets"]):
            raise MaterialError("material pointer outside the saved snapshot")
    merged = remove_snapshot_pointers(existing, snapshot)
    by_url = {m["url"]: m for m in merged}
    for material in requested:
        entry = by_url.get(material["url"])
        if entry is None:
            entry = {**material, "targets": []}
            merged.append(entry)
            by_url[entry["url"]] = entry
        elif entry.get("purpose") != material.get("purpose"):
            raise MaterialError("material purpose is immutable; upload a new file")
        if "original_filename" in material:
            if entry.get("original_filename", material["original_filename"]) != material["original_filename"]:
                raise MaterialError("original filename is immutable")
            entry["original_filename"] = material["original_filename"]
        entry["targets"].extend(t for t in material["targets"] if t not in entry["targets"])
    return merged


def validate_material_targets(materials: list[dict[str, Any]], row: dict[str, Any]) -> None:
    for material in materials:
        _validate_original_filename(material)
        if "purpose" in material and (material["purpose"] not in MATERIAL_PURPOSES or any(not purpose_target_matches(material["purpose"], t) for t in material["targets"])):
            raise MaterialError("material purpose or target mismatch")
        for target in material["targets"]:
            if not pointer_resolves(row, target):
                raise MaterialError("material pointer does not resolve to an object")


def remove_applied_link(row: LessonRow, index: int, now: datetime) -> LessonRow:
    """Remove the verified applied index and shift pointers to later applied entries."""
    if row.applied is None or not 0 <= index < len(row.applied):
        raise MaterialError("applied index does not exist")
    remaining = row.applied[:index] + row.applied[index + 1:]
    materials = []
    for material in row.materials:
        targets = []
        for target in material["targets"]:
            match = re.match(r"^/applied/(0|[1-9][0-9]*)(/.*|$)", target)
            if not match:
                targets.append(target)
                continue
            position = int(match[1])
            if position != index:
                targets.append(f"/applied/{position - 1}{match[2]}" if position > index else target)
        materials.append({**material, "targets": targets})
    updated = replace(row, applied=remaining or None, materials=materials)
    if updated.draft is None and updated.latest is None and updated.applied is None:
        updated = replace(updated, retired_at=now)
    validate_material_targets(materials, {"applied": updated.applied, "latest": updated.latest, "draft": updated.draft})
    return updated


def media_reference(url: str, kind: str) -> str | None:
    """Only stable observed media identities; no player query credentials or media bytes."""
    try:
        u = urlsplit(url)
        if u.scheme != "https" or u.username or u.password or u.port not in (None,443):
            return None
        if kind == "video" and u.hostname == "player.vimeo.com" and re.fullmatch(r"/video/[0-9]+", u.path):
            return urlunsplit(("https", "player.vimeo.com", u.path, "", ""))
        if kind == "image" and u.hostname == "static.cdn.kmong.com" and re.fullmatch(r"/gigs/[^/]+\.(?:png|jpe?g|gif|webp)", u.path, re.I):
            # Preserve the observed origin path, not a resize/cache rendition query.
            return urlunsplit(("https", u.hostname, u.path, "", ""))
    except (ValueError, TypeError):
        pass
    return None

def youtube_reference(url):
    """Only stable public YouTube watch links, never Shorts or arbitrary URLs."""
    import re
    from urllib.parse import urlsplit,parse_qsl
    from app.services.operations.safety import is_safe_business_url
    if not isinstance(url,str) or not is_safe_business_url(url):
        return None
    p=urlsplit(url)
    if p.scheme!="https" or p.port not in (None,443):
        return None
    if p.hostname in ("youtube.com","www.youtube.com") and p.path=="/watch":
        params=parse_qsl(p.query,keep_blank_values=True)
        if len(params)!=1 or params[0][0]!="v":
            return None
        video=params[0][1]
    elif p.hostname=="youtu.be" and not p.query:
        video=p.path.removeprefix("/")
    else:
        return None
    if re.fullmatch(r"[A-Za-z0-9_-]{11}",video):
        return "https://www.youtube.com/watch?v="+video
    return None

def youtube_embed_reference(url):
    import re
    from urllib.parse import urlsplit
    if not isinstance(url,str):return None
    try:
        p=urlsplit(url)
        if p.scheme!="https" or p.hostname not in ("youtube.com","www.youtube.com","www.youtube-nocookie.com") or p.username or p.password:
            return None
        match=re.fullmatch(r"/embed/([A-Za-z0-9_-]{11})",p.path)
        return "https://www.youtube.com/watch?v="+match[1] if match else None
    except ValueError:
        return None


def public_video_reference(url: str) -> str | None:
    """A user-declared public HTTPS reference, never a download or an external write grant."""
    from app.services.operations.safety import is_safe_business_url
    if not isinstance(url,str) or not is_safe_business_url(url):
        return None
    try:
        p=urlsplit(url)
        host=(p.hostname or "").lower()
        if p.scheme!="https" or p.port not in (None,443) or not re.fullmatch(r"[a-z0-9.-]+",host) or "." not in host or not re.search(r"[a-z]",host.rsplit(".",1)[-1]):
            return None
        if host.rsplit(".",1)[-1] in {"localhost","local","internal","test","invalid"}:
            return None
        # Internal asset paths must follow the owned FileService route, never
        # become generic public links.
        if re.search(r"/materials/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$",p.path,re.I):
            return None
        return url
    except ValueError:
        return None
