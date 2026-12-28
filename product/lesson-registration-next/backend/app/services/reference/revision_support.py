"""Independently verified compatible Reference revisions may retain prior purpose support.

A changed generation is not support evidence by itself. This increment admits only
unconditional tightening of string-length limits on reviewed fields and explicitly
verified pure input relocations in supported native roles. Other action, option, effect,
identity and semantic changes remain held until independently verified and implemented.
"""

from copy import deepcopy

from app.ports.types import OperationType
from app.services.operations.digest import canonical_digest
from app.services.reference.rebinding import read_rebindings, validate_rebindings
from app.services.reference.service import SupportFacts, SupportPolicy
from app.services.transaction import run_read


def compatible_revision(before, after, homepage_url):
    from app.services.preparation.platform_rules import candidate_rule_sets

    if (
        not isinstance(before, dict)
        or not isinstance(after, dict)
        or type(before.get("version")) is not int
        or type(after.get("version")) is not int
        or after["version"] != before["version"] + 1
    ):
        return False
    rules = next((r for r in candidate_rule_sets() if r.platform_key == homepage_url), None)
    if rules is None:
        return False
    # Only fields actually converted from an exact Reference action can receive
    # a changed bound; no guessing roles from page position or a matching label.
    verified_fields = {
        "KMONG-P07-F01",
        "KMONG-EDIT-TITLE",
        "HIPHOPPLAYA-P05-F02",
        "HIPHOPLE-P05-F01",
        "SOOMGO-P06.1-F01",
        "SOOMGO-P06.2-F01",
        "PROMPIE-P18-F01",
    }
    locations = {
        (r.binding.get("page_url"), r.binding.get("locator_kind"), r.binding.get("locator"))
        for r in rules.rules
        if r.field_id in verified_fields
        and isinstance(r.binding, dict)
        and r.value_type == "string"
        and r.binding.get("review_status") == "candidate_requires_reference_validation"
    }
    from app.adapters.browser.board import ROUTES

    route = ROUTES.get(homepage_url)
    if route is not None:
        # Board UPDATE intentionally reuses the CREATE semantic rules at its
        # separately proven editor URL, using the exact same control bindings.
        locations |= {
            (route.edit, kind, locator) for page, kind, locator in locations if page == route.create
        }
    if homepage_url == "https://prompie.com":
        from app.adapters.browser.prompie_lesson import EDIT

        locations.add((EDIT, "fixed", "css=#id_title"))
    old, new = deepcopy(before), deepcopy(after)
    old["version"] = new["version"]
    changed = False
    try:
        for op, np in zip(old["pages"], new["pages"], strict=True):
            if op["page_url"] != np["page_url"]:
                return False
            for oi, ni in zip(op["items"], np["items"], strict=True):
                if oi == ni:
                    continue
                locator = oi["locator"]
                if locator != ni["locator"] or len(locator) != 1:
                    return False
                kind, value = next(iter(locator.items()))
                if (op["page_url"], kind, value) not in locations:
                    return False
                for oa, na in zip(oi.get("actions", []), ni.get("actions", []), strict=True):
                    if oa == na:
                        continue
                    if (
                        oa.get("type") != "INPUT"
                        or na.get("type") != "INPUT"
                        or oa.get("value_type") != "string"
                    ):
                        return False
                    oc, nc = oa.get("constraints") or [], na.get("constraints") or []

                    def lengths(cs):
                        return [c for c in cs if c.get("kind") == "string_length"]

                    ol, nl = lengths(oc), lengths(nc)
                    if len(ol) > 1 or len(nl) != 1 or any(c.get("when") for c in (*ol, *nl)):
                        return False
                    ob, nb = ol[0]["value"] if ol else {}, nl[0]["value"]
                    if set(ob) - {"min", "max"} or set(nb) - {"min", "max"} or not nb:
                        return False
                    if any(type(v) is not int or v < 0 for v in (*ob.values(), *nb.values())):
                        return False
                    if (
                        nb.get("min", 0) < ob.get("min", 0)
                        or nb.get("max", float("inf")) > ob.get("max", float("inf"))
                        or nb.get("min", 0) > nb.get("max", float("inf"))
                        or ob == nb
                    ):
                        return False
                    if [c for c in oc if c not in ol] != [c for c in nc if c not in nl]:
                        return False
                    oa["constraints"] = deepcopy(na["constraints"])
                    if oa != na:
                        return False
                    changed = True
    except (KeyError, ValueError, TypeError, AttributeError):
        return False
    return changed and old == new


def _locator_roles(homepage_url):
    from app.adapters.browser.board import ROUTES
    from app.services.preparation.platform_rules import candidate_rule_sets

    route = ROUTES.get(homepage_url)
    if route is not None:
        return {route.create: route.title, route.edit: route.title}
    field = {
        "https://kmong.com": "KMONG-P07-F01",
        "https://prompie.com": "PROMPIE-P18-F01",
        "https://soomgo.com": "SOOMGO-QNA-1",
    }.get(homepage_url)
    if field is None:
        return {}
    binding = next(
        (
            r.binding
            for rules in candidate_rule_sets()
            if rules.platform_key == homepage_url
            for r in rules.rules
            if r.field_id == field
        ),
        None,
    )
    return {binding["page_url"]: binding["locator"]} if binding else {}


def compatible_locator_revision(before, after, homepage_url, pairs):
    """Pure input relocation candidate; lineage anchors its known semantic role."""
    roles = _locator_roles(homepage_url)
    requires_css = homepage_url in {
        "https://hiphople.com",
        "https://hiphopplaya.com",
        "https://prompie.com",
    }
    return (
        bool(roles)
        and type(before.get("version")) is int
        and after.get("version") == before["version"] + 1
        and bool(pairs)
        and all(
            p.page_url in roles and (not requires_css or p.after.startswith("css=")) for p in pairs
        )
        and validate_rebindings(before, after, pairs)
    )


def _compose_role_bindings(homepage_url, transitions):
    """Compose oldest→newest, anchored to one reviewed semantic role per page."""
    roles = _locator_roles(homepage_url)
    current = {}
    for transition in reversed(transitions):
        for pair in transition:
            if pair.page_url not in roles:
                return None
            expected = current.get(pair.page_url, roles[pair.page_url])
            if pair.before != expected:
                return None
            current[pair.page_url] = pair.after
    return tuple(
        (page, roles[page], locator)
        for page, locator in sorted(current.items())
        if locator != roles[page]
    )


class VerifiedRevisionSupport(SupportPolicy):
    def __init__(self, ordinary, factory):
        self._ordinary, self._factory = ordinary, factory

    def qa_candidate(self, row):
        check = getattr(self._ordinary, "qa_candidate", None)
        return bool(callable(check) and check(row))

    @staticmethod
    def _lineage(uow, anchor, row):
        rows = {r.id: r for r in uow.platforms.list_group(row.homepage_url)}
        if rows.get(row.id) != row:
            return ()
        links = {}
        for req in uow.operations.find_requests(None, "S01", {}):
            runs = uow.operations.find_by_first_ref(req.id, OperationType.TASK, "REFERENCE_RUN")
            if len(runs) != 1:
                continue
            ends = uow.operations.find_by_first_ref(runs[0].id, OperationType.END)
            if len(ends) != 1:
                continue
            scope_refs = ends[0].data.get("result", {}).get("scope_end_refs", [])
            for task in uow.operations.find_by_first_ref(
                runs[0].id, OperationType.TASK, "OBSERVE_REFERENCE"
            ):
                scope = task.data.get("scope", {})
                if scope.get("platform_id") != anchor or scope not in req.data.get(
                    "scope_inventory", []
                ):
                    continue
                records = uow.operations.find_by_first_ref(task.id, OperationType.END)
                if len(records) != 1 or records[0].id not in scope_refs:
                    continue
                end = records[0].data
                result = end.get("result", {})
                if (
                    end.get("outcome") != "SUCCESS"
                    or result.get("result_code") != "CHANGED"
                    or result.get("coverage") != "complete"
                    or not result.get("evidence_refs")
                ):
                    continue
                predecessor, successor = (
                    rows.get(scope.get("base_row_id")),
                    rows.get(result.get("new_row_id")),
                )
                if (
                    predecessor is None
                    or successor is None
                    or predecessor.is_supported != successor.is_supported
                    or not isinstance(predecessor.reference, dict)
                    or not isinstance(successor.reference, dict)
                    or predecessor.reference.get("version") != scope.get("base_version")
                    or successor.reference.get("version") != result.get("new_version")
                    or canonical_digest(predecessor.reference) != scope.get("base_digest")
                    or canonical_digest(successor.reference) != result.get("new_digest")
                ):
                    continue
                pairs = read_rebindings(result.get("rebindings", []))
                if pairs:
                    if not all(
                        set(p.evidence_refs) <= set(result["evidence_refs"]) for p in pairs
                    ) or not compatible_locator_revision(
                        predecessor.reference, successor.reference, row.homepage_url, pairs
                    ):
                        continue
                elif result.get("rebindings") or not compatible_revision(
                    predecessor.reference, successor.reference, row.homepage_url
                ):
                    continue
                links.setdefault(successor.id, set()).add((predecessor.id, pairs))
        current, seen, history = row, set(), []
        while current.id not in seen:
            seen.add(current.id)
            candidates = links.get(current.id, set())
            if len(candidates) != 1:
                break
            previous_id, pairs = next(iter(candidates))
            current = rows[previous_id]
            history.append((current, pairs))
        return tuple(history)

    def facts(self, anchor, row, purpose, target=None):
        direct = self._ordinary.facts(anchor, row, purpose, target)
        if direct.availability != "unverified" or not isinstance(row.reference, dict):
            return direct
        transitions = []
        for previous, changes in run_read(
            self._factory, lambda uow: self._lineage(uow, anchor, row)
        ):
            transitions.append(changes)
            facts = self._ordinary.facts(anchor, previous, purpose, target)
            if facts.availability == "supported":
                if _compose_role_bindings(row.homepage_url, transitions) is None:
                    return direct
                return SupportFacts(
                    "supported", facts.reason_code or "verified_compatible_revision"
                )
            if facts.availability == "unsupported":
                return facts
        return direct

    def bindings_for(self, anchor, row):
        """Return exact baseline→current locator pairs, only from a reviewed chain."""
        from app.ports.types import Purpose

        if any(self._ordinary.facts(anchor, row, p).availability == "supported" for p in Purpose):
            return ()
        transitions = []
        for previous, changes in run_read(
            self._factory, lambda uow: self._lineage(uow, anchor, row)
        ):
            transitions.append(changes)
            if any(
                self._ordinary.facts(anchor, previous, p).availability == "supported"
                for p in Purpose
            ):
                return _compose_role_bindings(row.homepage_url, transitions) or ()
        return ()
