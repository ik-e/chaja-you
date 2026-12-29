"""Select task-specific reading inputs without loading document bodies or activating work."""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "docs/design/lesson-registration/WORK-CONTEXT.json"
STATE = "docs/artifacts/state/current.json"
PLACEMENT = "docs/design/lesson-registration/WORKING-BASELINE-20261202.json"
ALLOWED_PLACEMENT = {"CURRENT_COMMON", "CURRENT_DETAIL", "CURRENT_REVIEW",
                     "CURRENT_EVAL", "CURRENT_DEV"}
ALLOWED_CATALOG = {"approved_scope", "approved_common_judgment", "binding_main_decision",
                   "interface_map_and_holds", "approved_common_error_judgment",
                   "evidence_not_activation", "platform_goal_evidence_reference",
                   "adopted_design_not_evaluated", "assignment_authority_not_ack"}
ALLOWED_STATE = {"planning", "detail_review"}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def safe_path(path):
    need(isinstance(path, str) and path and not path.startswith("/")
         and ".." not in path.split("/") and "\\" not in path, f"unsafe path: {path}")
    return ROOT / path


def load(path):
    return json.loads(safe_path(path).read_text(encoding="utf-8"))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True,
                                   stderr=subprocess.DEVNULL).strip()


def default_path(path):
    return (not re.search(r"/(?:archive|candidates)/", "/" + path)
            and "CURRENT-DESIGN" not in path
            and "CURRENT-BASELINE" not in path)


def unique_map(rows, key):
    result = {row[key]: row for row in rows}
    need(len(result) == len(rows), f"duplicate {key}")
    return result


def resolve_registry():
    cfg, state, placement = load(REGISTRY), load(STATE), load(PLACEMENT)
    need(cfg["schema_version"] == 1 and cfg["state_path"] == STATE
         and cfg["placement_path"] == PLACEMENT, "invalid context registry")
    need(cfg["phase_ref"] == state["active_phase_intent_ref"], "active phase drift")
    need(set(cfg["tasks"]) == set(state["active_task_ids"])
         and len(set(state["active_task_ids"])) == len(state["active_task_ids"]),
         "active task coverage drift")
    need(all(cfg["baseline"][k] == placement["sources"][k]
             for k in ("common", "detail", "review", "dev")), "placement baseline drift")
    # Archive manifest metadata is routing only; no archive document body is
    # opened during default task selection.
    archive = load(placement["archive_manifest"])
    cfg["_protected_history_paths"] = sorted({
        row["path"] for key in ("retained_prior_archive_candidates", "retained_group_history")
        for row in archive[key]
    })
    need(safe_path(cfg["application_authority_ref"]).is_file(),
         "missing application authority")
    maps = {"archive": unique_map(archive["archive"], "source_path"),
            "state": unique_map(state["reference_navigation"]["sources"], "role"),
            "placement": unique_map(placement["working"], "path"),
            "catalog": unique_map(placement["common_catalog"], "id"),
            "evidence": unique_map(state.get("external_evidence_refs", []), "id")}
    need(maps["state"]["common_design"]["commit"] == cfg["baseline"]["common"]
         and maps["state"]["detail_review"]["commit"] == cfg["baseline"]["review"]
         and maps["state"]["development"]["commit"] == cfg["baseline"]["dev"],
         "CURRENT/placement revision mismatch")
    current = state["common_design_baseline_ref"]
    nav_common = maps["state"]["common_design"]
    expected_url = f"https://github.com/ik-e/chaja-you/blob/{nav_common['commit']}/{nav_common['path']}"
    need(current["commit"] == cfg["baseline"]["common"] and current["url"] == expected_url,
         "CURRENT common baseline authority drift")
    impl_path = cfg.get("implementation_baseline_ref")
    if impl_path:
        pins = [r for r in maps["state"]["detail_review"].get("related", [])
                if r["path"] == impl_path]
        need(len(pins) == 1 and impl_path in cfg["live_common"],
             "implementation baseline missing from current pinned and live routes")
        pin = pins[0]
        need(safe_path(impl_path).is_file()
             and git("rev-parse", f"{pin['commit']}:{impl_path}") == pin["blob"]
             and git("hash-object", str(safe_path(impl_path))) == pin["blob"],
             "implementation baseline pin drift")
        cfg["_implementation_baseline_url"] = (
            f"https://github.com/ik-e/chaja-you/blob/{pin['commit']}/{impl_path}"
        )
    detail_pins = unique_map(placement["detail_pins"], "path")
    resolved = {}
    for source_id, spec in cfg["sources"].items():
        kind, key = spec["source"], spec["key"]
        need(kind in maps and key in maps[kind], f"unknown source: {source_id}")
        row = maps[kind][key]
        local_path = row["path"]
        path = row["source_path"] if kind == "archive" else local_path
        ref, blob = row.get("ref", row.get("commit")), row["blob"]
        safe_path(path)
        safe_path(local_path)
        if kind == "evidence":
            # Dated external observations are pinned optional context, never authority.
            need(row["role"] == "EXTERNAL_EVIDENCE"
                 and path.startswith("docs/artifacts/research/")
                 and path.endswith(".json") and bool(spec.get("sections")),
                 f"invalid external evidence source: {source_id}")
        if kind == "archive":
            need(row["role"] == "HISTORY" and local_path.startswith("docs/archive/"),
                 f"invalid archive source: {source_id}")
        need(re.fullmatch("[0-9a-f]{40}", ref or "") and re.fullmatch("[0-9a-f]{40}", blob),
             f"invalid pin: {source_id}")
        if kind == "placement" and row["role"] == "CURRENT_DETAIL":
            pin = detail_pins[path]
            need(ref == cfg["baseline"]["detail"] == pin["ref"] and blob == pin["blob"],
                 f"detail pin drift: {source_id}")
        resolved[source_id] = {"id": source_id, "path": path, "ref": ref, "blob": blob,
                               "role": row["role"], "purpose": spec["purpose"],
                               "source_kind": kind, "source_key": key,
                               "local_path": local_path}
        for k in ("sections", "row_filter", "reuse_authority"):
            if k in spec:
                resolved[source_id][k] = spec[k]
        if kind == "placement" and row["role"] == "REUSED_SOURCE" and "reuse_authority" in spec:
            need(bool(spec.get("sections")), f"reused slice not specified: {source_id}")
    return cfg, state, resolved


def verify_source(row, *, check_pin=False):
    path, ref, blob = row["path"], row["ref"], row["blob"]
    local_path = row.get("local_path", path)
    target = safe_path(local_path)
    local_match = target.is_file() and git("hash-object", str(target)) == blob
    if row["source_kind"] in {"placement", "archive"}:
        need(local_match, f"materialized source drift: {row['id']}")
    if check_pin or not local_match:
        need(git("rev-parse", f"{ref}:{path}") == blob, f"fixed blob drift: {row['id']}")
        need(git("cat-file", "-t", blob) == "blob", f"not a blob: {row['id']}")
    return {**row, "read": local_path if local_match else f"git show {ref}:{path}"}


def read_source_json(row):
    verified = verify_source(row)
    read = verified["read"]
    if read.startswith("git show "):
        return json.loads(git("show", f"{row['ref']}:{row['path']}"))
    return json.loads(safe_path(read).read_text(encoding="utf-8"))


def validate_reuse_authority(row, resolved):
    rule = row.get("reuse_authority")
    need(isinstance(rule, dict) and row.get("sections"), f"missing reuse authority: {row['id']}")
    authority = resolved[rule["source"]]
    need(authority["source_kind"] == "placement" and authority["role"] == "CURRENT_DETAIL",
         f"noncurrent reuse authority: {row['id']}")
    value = read_source_json(authority)
    for key in rule["pointer"]:
        value = value[key]
    mode = rule["match"]
    if mode == "url":
        matches = value == f"https://github.com/ik-e/chaja-you/blob/{row['ref']}/{row['path']}"
    elif mode == "pin":
        matches = isinstance(value, dict) and value.get("path") == row["path"] and value.get("ref") == row["ref"]
    elif mode == "basename":
        matches = value == Path(row["path"]).name
    else:
        matches = False
    need(matches, f"reuse authority mismatch: {row['id']}")


def extract_sections(row):
    """Return only declared keys; never fall back to an entire historical document."""
    sections = row.get("sections")
    need(isinstance(sections, list) and sections and all(isinstance(k, str) for k in sections)
         and len(set(sections)) == len(sections), f"no valid extraction sections: {row['id']}")
    data = read_source_json(row)
    need(isinstance(data, dict) and all(k in data for k in sections),
         f"extraction section missing: {row['id']}")
    selected = {k: data[k] for k in sections}
    rule = row.get("row_filter")
    if rule:
        key = rule["section"]
        need(key in selected and isinstance(selected[key], list)
             and isinstance(rule["values"], list) and bool(rule["values"]),
             f"invalid row filter: {row['id']}")
        need(all(isinstance(x, dict) and rule["field"] in x for x in selected[key]),
             f"missing row field: {row['id']}")
        selected[key] = [x for x in selected[key] if x[rule["field"]] in rule["values"]]
        need(bool(selected[key]), f"empty filtered section: {row['id']}")
    return selected


def validate_default(row, protected_paths=()):
    need(row["path"] not in protected_paths and row.get("local_path") not in protected_paths,
         f"in-place history is not a default input: {row['id']}")
    kind, role = row["source_kind"], row["role"]
    need(default_path(row["path"]), f"historical default: {row['id']}")
    allowed = ((kind == "placement" and role in ALLOWED_PLACEMENT)
               or (kind == "placement" and role == "REUSED_SOURCE"
                   and row.get("sections") and row.get("reuse_authority"))
               or (kind == "catalog" and role in ALLOWED_CATALOG)
               or (kind == "state" and row["source_key"] in ALLOWED_STATE))
    need(allowed, f"unapproved default role: {row['id']}")


def reading_route(task_id, row):
    verified = verify_source(row)
    if row.get("sections"):
        return {**verified, "read": f"python tools/work_context.py --task {task_id} --extract {row['id']}",
                "read_scope": "declared_sections"}
    return {**verified, "read_scope": "relevant_items_only"}


def task_context(task_id, cfg, state, resolved, *, select=(), include_optional=False,
                 check=False):
    need(task_id in cfg["tasks"] and task_id in state["active_task_ids"],
         f"unregistered or inactive task: {task_id}; confirm scope, do not read old defaults")
    item = cfg["tasks"][task_id]
    path = f"docs/artifacts/tasks/{task_id}.json"
    task = load(path)
    need(task["id"] == task_id and task["owner"] == item["owner"]
         and task["phase_intent_ref"] == cfg["phase_ref"], f"task identity drift: {task_id}")
    common, required = cfg["common_required"], item["required"]
    optional = [i for group in item["optional"] for i in group["ids"]]
    ids = common + required + optional
    need(len(set(ids)) == len(ids) and all(i in resolved for i in ids),
         f"duplicate/unknown reading source: {task_id}")
    need(set(select) <= set(optional), "selected source is not optional for this task")
    protected_paths = set(cfg["_protected_history_paths"])
    for source_id in common + required:
        validate_default(resolved[source_id], protected_paths)
    application = item["application"]
    need(all(isinstance(application[k], str) and application[k].strip()
             for k in ("historical", "effective", "preserve"))
         and bool(application["source_ids"])
         and set(application["source_ids"]) <= set(ids),
         f"missing/outside-task application evidence: {task_id}")
    old_baseline = (task.get("traceability") or {}).get("common_baseline_url")
    current_baseline = cfg.get("_implementation_baseline_url", state["common_design_baseline_ref"]["url"])
    if old_baseline is None:
        # New-phase tasks may not carry the legacy assignment pin. Their
        # selected baseline is the one explicitly recorded in CURRENT.
        baseline_role = "current"
    else:
        need(old_baseline in (current_baseline, cfg["assignment_baseline_ref"]),
             f"unknown task assignment baseline: {task_id}; confirm owner/R01")
        baseline_role = ("current" if old_baseline == current_baseline
                         else "historical_assignment")
    for group in item["optional"]:
        need(group["when"].strip(), f"optional source without trigger: {task_id}")
    # Route explicitly assigned instructor originals from the TASK itself.
    # Other historical/task inputs do not become default reads.
    instructor_guides = list(dict.fromkeys(
        p for p in task["inputs"]
        if p.startswith("docs/guidelines/instructor-snapshots/")
        and p.endswith(".html")
    ))
    live = list(dict.fromkeys(cfg["live_common"] + [cfg["phase_ref"], path]
                              + ([task["intent_ref"]] if task.get("intent_ref") else [])
                              + instructor_guides))
    for p in live:
        need(p not in protected_paths and default_path(p) and safe_path(p).is_file(), f"invalid live input: {p}")
    # No file body or optional source hash is read for normal default selection.
    mandatory = {i: resolved[i] if check else reading_route(task_id, resolved[i])
                 for i in common + required}
    return {"task": task_id, "owner": item["owner"], "purpose": item["purpose"],
            "authority": cfg["policy"]["execution_authority"],
            "precedence": cfg["policy"]["precedence"],
            "startup": cfg["policy"]["startup"],
            "live_required": live,
            "instructor_guides": instructor_guides,
            "common_required": [mandatory[i] for i in common],
            "task_required": [mandatory[i] for i in required],
            "optional_triggers": item["optional"],
            "selected_optional": [reading_route(task_id, resolved[i]) for i in optional
                                  if not check and (include_optional or i in select)],
            "application": {**application, "assignment_baseline_role": baseline_role,
                            "current_baseline": current_baseline},
            "superseded": item.get("superseded"),
            "legacy_inputs": {"path": path, "input_count": len(task["inputs"]),
                              "reference_count": len(task["references"]),
                              "policy": cfg["policy"]["legacy_inputs"]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--task")
    group.add_argument("--check", action="store_true")
    parser.add_argument("--source", action="append", default=[], help="select a named optional source")
    parser.add_argument("--include-optional", action="store_true", help="list all optional paths; not default reading")
    parser.add_argument("--extract", metavar="SOURCE", help="read only the declared JSON sections of one authorized source")
    args = parser.parse_args()
    if args.check and (args.source or args.include_optional or args.extract):
        parser.error("optional selection or extraction requires --task")
    if args.extract and (args.source or args.include_optional):
        parser.error("--extract selects one source; do not combine it with optional listing")
    try:
        cfg, state, resolved = resolve_registry()
        if args.check:
            results = [task_context(i, cfg, state, resolved, check=True) for i in state["active_task_ids"]]
            for row in resolved.values():
                verify_source(row, check_pin=True)
                if row.get("reuse_authority"):
                    validate_reuse_authority(row, resolved)
                if row.get("sections"):
                    extract_sections(row)
            print(json.dumps({"phase": cfg["phase_ref"], "task_count": len(results),
                              "source_count": len(resolved),
                              "per_task": [{"task": r["task"], "live": len(r["live_required"]),
                                            "common": len(r["common_required"]),
                                            "required": len(r["task_required"]),
                                            "on_demand": sum(len(g["ids"]) for g in r["optional_triggers"]),
                                            "preserved_inputs": r["legacy_inputs"]["input_count"]}
                                           for r in results]}, ensure_ascii=False, indent=2))
        elif args.extract:
            ctx = task_context(args.task, cfg, state, resolved, check=True)
            allowed = {r["id"] for r in ctx["common_required"] + ctx["task_required"]}
            allowed.update(i for g in ctx["optional_triggers"] for i in g["ids"])
            need(args.extract in allowed, f"source outside task context: {args.extract}")
            row = resolved[args.extract]
            if row.get("reuse_authority"):
                validate_reuse_authority(row, resolved)
            print(json.dumps({"task": args.task, "source": verify_source(row),
                              "selected": extract_sections(row)}, ensure_ascii=False, indent=2))
        else:
            print(json.dumps(task_context(args.task, cfg, state, resolved,
                                          select=args.source, include_optional=args.include_optional),
                             ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"work context: {error}\n")


if __name__ == "__main__":
    main()
