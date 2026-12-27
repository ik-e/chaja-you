"""Exact source curriculum item -> observed Kmong editor row, no guessed associations."""
from dataclasses import dataclass
import re

from app.services.preparation.engine import _package_curriculum, UnresolvedMapping

_TARGET = re.compile(r"^/latest/lesson/packages/(0|[1-9][0-9]*)/curriculum(?:/items/(0|[1-9][0-9]*))?$")


@dataclass(frozen=True)
class CurriculumImageBinding:
    row: int  # zero-based external row
    url: str
    source_target: str


def _item_text(package, index):
    curriculum = package.get("curriculum", {})
    item = curriculum.get("items", [])[index]
    groups = [*curriculum.get("stages", []), *curriculum.get("classes", [])]
    titles = [g["title"] for g in groups if index in g.get("item_indices", [])
              and isinstance(g.get("title"), str)]
    title = item.get("title")
    if isinstance(title, str) and re.fullmatch(r"\d+회차", title):
        title += " 수업 내용"
    return " · ".join(part.strip() for part in [*titles, title, item.get("description")]
                      if isinstance(part, str) and part.strip())


def bind_curriculum_images(latest, materials):
    """Resolve one PNG/JPEG per explicit item; old package pointer only if single item.

    The global Kmong curriculum currently deduplicates text rows. If two original
    items map to the same text, neither can silently acquire the other's image.
    """
    lesson = latest.get("lesson", {})
    packages = lesson.get("packages", [])
    rows = _package_curriculum([packages, lesson.get("summary")])
    by_text = {}
    for pi, package in enumerate(packages):
        for ii, _ in enumerate(package.get("curriculum", {}).get("items", [])):
            text = _item_text(package, ii)
            if text:
                by_text.setdefault(text, []).append((pi, ii))
    results = []
    used_rows = set()
    for material in materials:
        if material.get("purpose") != "curriculum_image":
            continue
        targets = [t for t in material.get("targets", []) if t.startswith("/latest/")]
        if len(targets) != 1:
            raise UnresolvedMapping("curriculum image must have exactly one latest target")
        m = _TARGET.fullmatch(targets[0])
        if m is None:
            raise UnresolvedMapping("curriculum image target is not an item")
        pi = int(m[1])
        if pi >= len(packages):
            raise UnresolvedMapping("curriculum package missing")
        items = packages[pi].get("curriculum", {}).get("items", [])
        if m[2] is None:
            if len(items) != 1:
                raise UnresolvedMapping("choose the specific curriculum item for the legacy image")
            ii = 0
        else:
            ii = int(m[2])
        if ii >= len(items):
            raise UnresolvedMapping("curriculum item missing")
        text = _item_text(packages[pi], ii)
        if not text or by_text.get(text) != [(pi, ii)] or text not in rows:
            raise UnresolvedMapping("curriculum row mapping is ambiguous")
        row = rows.index(text)
        if row in used_rows:
            raise UnresolvedMapping("Kmong permits a single image for each curriculum row")
        if material.get("integrity_valid") is False:
            raise UnresolvedMapping("curriculum image integrity invalid")
        if material.get("media_type") not in ("image/png", "image/jpeg"):
            raise UnresolvedMapping("verified curriculum image format is PNG/JPEG only")
        if not isinstance(material.get("url"), str) or not material["url"]:
            raise UnresolvedMapping("curriculum image is missing")
        used_rows.add(row)
        results.append(CurriculumImageBinding(row, material["url"], targets[0]))
    return sorted(results, key=lambda m: m.row)


def curriculum_image_preview(form, latest, materials, reference):
    """Convert the observed input independently; do not authorize unverified W03 writes."""
    from dataclasses import replace
    import hashlib
    from app.services.preparation.engine import ConversionEngine
    images = [m for m in materials if m.get("purpose") == "curriculum_image"]
    if not images or form.error:
        return form
    locator = 'css=#CURRICULUM input[type="file"]'
    matches = [(p["page_url"], a) for p in reference.get("pages", [])
               for item in p.get("items", []) if item.get("locator", {}).get("fixed") == locator
               for a in item.get("actions", []) if a.get("type") == "INPUT" and a.get("value_type") == "file[]"]
    if len(matches) != 1:
        return form
    page, action = matches[0]
    formats = [c["value"] for c in action.get("constraints", []) if c.get("kind") == "file_formats"]
    if len(formats) != 1:
        return form
    fid = "UNMAPPED_INPUT:" + hashlib.sha256(f"{page}\0fixed\0{locator}".encode()).hexdigest()[:12]
    if not any(r.get("field_id") == fid for r in form.items):
        return form
    items = [r for r in form.items if r.get("field_id") != fid]
    unresolved = [r for r in form.unresolved if r.get("target") != fid]
    try:
        rows = bind_curriculum_images(latest, images)
        if any(m.get("media_type") not in formats[0] for m in images):
            raise UnresolvedMapping("reference image format mismatch")
    except UnresolvedMapping:
        items.append({"field_id":fid,"field_name":"커리큘럼 이미지","form_page":page,
                      "value":None,"value_type":"file[]","status":"NEEDS_INPUT"})
        unresolved.append({"target":fid,"field_name":"커리큘럼 이미지",
                           "reason_code":"CURRICULUM_IMAGE_MAPPING_INVALID","owner":"USER","impact":"업무"})
    else:
        # Preview-only, pinned to the existing Reference input. No unverified W03 plan.
        items.append({"field_id":fid,"field_name":"커리큘럼 이미지 ("+", ".join(f"{r.row+1}번째 항목" for r in rows)+")",
                      "form_page":page,"value":[r.url for r in rows],"status":"READY",
                      "value_type":"file[]","row_bindings":[{"row_index":r.row,"url":r.url,"source_target":r.source_target} for r in rows],
                      "binding":{"page_url":page,"locator":locator},"constraint_results":[]})
        unresolved.append({"target":fid,"field_name":"커리큘럼 이미지",
                           "reason_code":"CURRICULUM_IMAGE_WRITE_UNVERIFIED","owner":"R03","impact":"업무"})
    run, readiness = ConversionEngine._form_readiness(unresolved)
    return replace(form, items=items, unresolved=unresolved, run_status=run, readiness=readiness)
