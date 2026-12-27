"""Verified old/new locator correspondence; no new Reference ID or DB field.

The normalized observer supplies these pairs; the independent Reference verifier
must attest their semantic identity. Structural comparison is a second gate, not
semantic evidence. This increment accepts fixed CSS text-input relocation at a
single already known page, with no action/effect/dependency changes.
"""

import re
from copy import deepcopy
from dataclasses import dataclass


@dataclass(frozen=True)
class LocatorRebinding:
    page_url: str
    before: str
    after: str
    evidence_refs: tuple[str, ...]


def _item(reference, page_url, locator):
    pages = [p for p in reference.get("pages", []) if p.get("page_url") == page_url]
    if len(pages) != 1:
        return []
    return [i for i in pages[0].get("items", []) if i.get("locator") == {"fixed": locator}]


def _supported_selector(locator):
    # Restrict the first increment to exact DOM identity of ordinary inputs.
    return isinstance(locator, str) and (
        bool(
            re.fullmatch(
                r'css=(?:#[A-Za-z_][A-Za-z0-9_-]*|(?:input|textarea)?\[name="[A-Za-z_][A-Za-z0-9_-]*"\])',
                locator,
            )
        )
        or bool(re.fullmatch(r"placeholder=[^\r\n]{1,160}", locator))
    )


def validate_rebindings(before, after, rebindings, evidence=None):
    """Return true only for an explicit, complete, bijective pure relocation.

    Any unaccounted difference, alternate action, ambiguous target, stale selector,
    new route, or changed dependency is rejected. Evidence is scoped per page.
    """
    if not rebindings or len(rebindings) > 16:
        return False
    old, new = deepcopy(before), deepcopy(after)
    try:
        old["version"] = new["version"]
        old_seen, new_seen = set(), set()
        for pair in rebindings:
            if (
                not isinstance(pair, LocatorRebinding)
                or not isinstance(pair.page_url, str)
                or not _supported_selector(pair.before)
                or not _supported_selector(pair.after)
                or pair.before == pair.after
            ):
                return False
            refs = pair.evidence_refs
            if (
                not refs
                or len(set(refs)) != len(refs)
                or any(
                    not isinstance(r, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", r)
                    for r in refs
                )
                or (evidence is not None and not set(refs) <= set(evidence.get(pair.page_url, ())))
            ):
                return False
            source, destination = (pair.page_url, pair.before), (pair.page_url, pair.after)
            if source in old_seen or destination in new_seen:
                return False
            old_seen.add(source)
            new_seen.add(destination)
            old_items, new_items = _item(old, *source), _item(new, *destination)
            if (
                len(old_items) != 1
                or len(new_items) != 1
                or _item(before, *destination)
                or _item(after, *source)
            ):
                return False

            def mentions(value, before):
                if isinstance(value, dict):
                    return any(mentions(v, before) for v in value.values())
                if isinstance(value, list):
                    return any(mentions(v, before) for v in value)
                return isinstance(value, str) and (
                    value == before
                    or (
                        value.startswith(("css=", "xpath=", "placeholder="))
                        and before.split("=", 1)[1] in value
                    )
                )

            target_page = next(p for p in after["pages"] if p["page_url"] == pair.page_url)
            if any(
                mentions(i, pair.before)
                for i in target_page["items"]
                if i.get("locator") != {"fixed": pair.after}
            ):
                return False
            actions = old_items[0].get("actions", [])
            if (
                len(
                    [
                        a
                        for a in actions
                        if a.get("type") == "INPUT" and a.get("value_type") == "string"
                    ]
                )
                != 1
                or any(
                    a.get("effect") or a.get("to") or a.get("changes") or a.get("requires")
                    for a in actions
                )
                or old_items[0].get("requires")
            ):
                return False
            new_items[0]["locator"] = {"fixed": pair.before}
            if old_items[0] != new_items[0]:
                return False
        return old == new
    except (AttributeError, KeyError, TypeError, ValueError):
        return False


def read_rebindings(raw):
    if not isinstance(raw, list):
        return ()
    try:
        if any(
            not isinstance(r, dict)
            or set(r) != {"page_url", "before", "after", "evidence_refs"}
            or not isinstance(r["evidence_refs"], list)
            or not all(isinstance(r[k], str) for k in ("page_url", "before", "after"))
            or not all(isinstance(ref, str) for ref in r["evidence_refs"])
            for r in raw
        ):
            return ()
        return tuple(
            LocatorRebinding(r["page_url"], r["before"], r["after"], tuple(r["evidence_refs"]))
            for r in raw
        )
    except (TypeError, KeyError, AttributeError):
        return ()
