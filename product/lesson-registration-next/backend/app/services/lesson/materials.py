"""L7 scoped material merge (SERVICE-API-DETAILED L04/L05 자료 범위; DB V12 valid_material_targets).

- Saving snapshot S replaces only S pointers; other snapshots' pointers and unlinked materials are preserved.
- Requests may only carry pointers under /S/ (never another snapshot or /applied/...).
- New unlinked materials may be added; removing an independent unlinked material is out of current scope.
- Every pointer must resolve to an existing JSON object in the resulting row.
"""

import re
from dataclasses import replace
from datetime import datetime
from typing import Any

from app.ports.types import LessonRow

_INDEX = re.compile(r"^(0|[1-9][0-9]*)$")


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


def remove_snapshot_pointers(
    materials: list[dict[str, Any]], snapshot: str
) -> list[dict[str, Any]]:
    prefix = _prefix(snapshot)
    return [
        {"url": m["url"], "targets": [t for t in m["targets"] if not t.startswith(prefix)]}
        for m in materials
    ]


def merge_snapshot_materials(
    existing: list[dict[str, Any]], requested: list[dict[str, Any]], snapshot: str
) -> list[dict[str, Any]]:
    prefix = _prefix(snapshot)
    seen: set[str] = set()
    for material in requested:
        if material["url"] in seen:
            raise MaterialError("duplicate material url")
        seen.add(material["url"])
        if any(not t.startswith(prefix) for t in material["targets"]):
            raise MaterialError("material pointer outside the saved snapshot")
    merged = remove_snapshot_pointers(existing, snapshot)
    by_url = {m["url"]: m for m in merged}
    for material in requested:
        entry = by_url.get(material["url"])
        if entry is None:
            entry = {"url": material["url"], "targets": []}
            merged.append(entry)
            by_url[entry["url"]] = entry
        entry["targets"].extend(t for t in material["targets"] if t not in entry["targets"])
    return merged


def validate_material_targets(materials: list[dict[str, Any]], row: dict[str, Any]) -> None:
    for material in materials:
        for target in material["targets"]:
            if not pointer_resolves(row, target):
                raise MaterialError("material pointer does not resolve to an object")


def remove_applied_link(row: LessonRow, index: int, now: datetime) -> LessonRow:
    """Remove the verified applied index and shift pointers to later applied entries."""
    if row.applied is None or not 0 <= index < len(row.applied):
        raise MaterialError("applied index does not exist")
    remaining = row.applied[:index] + row.applied[index + 1 :]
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
        materials.append({"url": material["url"], "targets": targets})
    updated = replace(row, applied=remaining or None, materials=materials)
    if updated.draft is None and updated.latest is None and updated.applied is None:
        updated = replace(updated, retired_at=now)
    validate_material_targets(
        materials, {"applied": updated.applied, "latest": updated.latest, "draft": updated.draft}
    )
    return updated
