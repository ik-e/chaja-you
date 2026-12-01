"""Check R03 traceability IDs against pinned sources, both directions.

Run from the repository root: python docs/members/R03/workspace/test/r03_trace_check.py
Reads sources with `git show <ref>:<path>`; working-tree files are read directly.
"""

import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRACE = json.loads((HERE / "2026-11-30_R03_trace.json").read_text(encoding="utf-8"))


def source(name):
    s = TRACE["sources"][name]
    if s["ref"] == "working tree":
        return (Path(HERE.parents[4]) / s["path"]).read_text(encoding="utf-8")
    return subprocess.run(["git", "show", f"{s['ref']}:{s['path']}"], capture_output=True, check=True,
                          cwd=HERE).stdout.decode("utf-8")


r03 = json.loads(source("r03_stories"))
v31 = json.loads(source("v31_stories"))
work = json.loads(source("work"))
state = json.loads(source("state"))
error = json.loads(source("error"))
delta = source("term_delta")
api = json.loads(source("openapi"))
tests = source("tests")
r04 = source("r04_svo")
act = json.loads(subprocess.run(
    ["git", "show", "4e9e007:docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-action-contracts-v1.2.json"],
    capture_output=True, check=True, cwd=HERE).stdout.decode("utf-8"))

known = {
    "features": {f["feature_id"] for f in r03["feature_coverage"]},
    "user_stories": {s["story_id"] for s in r03["user_stories"]},
    "r04_svo": set(re.findall(r"^\| `(R04-SVO-\d+)` \|", r04, re.M)),
    "v31_nodes": {n["id"] for n in v31["nodes"]},
    "works": {w["id"] for w in work["works"]},
    "transitions": {t["id"] for t in state["transitions"]},
    "atomic": {a["id"] for a in state["atomic_boundaries"]},
    "errors": {e["id"] for e in error["error_cases"]},
    "actions": {c["proposed_action"] for c in act["contracts"]} | set(re.findall(r"^### (\S+)", delta, re.M)),
    "objects": set(re.findall(r"^\| ((?:OBJ|VAL|RULE|CTX)\.[A-Z_]+) \|", delta, re.M)),
    "operations": {o["operationId"] for p in api["paths"].values() for o in p.values() if isinstance(o, dict) and "operationId" in o},
    "tests": set(re.findall(r"^\| ((?:HV|RV)-\d+) \|", tests, re.M)),
}
gap_ids = {g["id"] for g in TRACE["gaps"]}

problems = []
for row in TRACE["rows"]:
    for field, ids in known.items():
        for value in row.get(field, []):
            if value not in ids:
                problems.append(f"{row['id']}.{field}: {value} not in source")
    for g in row.get("gaps", []):
        if g not in gap_ids:
            problems.append(f"{row['id']}.gaps: {g} undefined")

covered_ops = {o for r in TRACE["rows"] for o in r["operations"]}
covered_tests = {t for r in TRACE["rows"] for t in r["tests"]}
for op in sorted(known["operations"] - covered_ops):
    problems.append(f"reverse: operation {op} not traced")
for hv in sorted(known["tests"] - covered_tests, key=lambda x: (x[:2], int(x[3:]))):
    problems.append(f"reverse: test {hv} not traced")
no_story = [r["id"] for r in TRACE["rows"] if not r["user_stories"] and not r.get("r04_svo")]
no_test = [r["id"] for r in TRACE["rows"] if not r["tests"]]

for p in problems:
    print("FAIL", p)
print(f"rows={len(TRACE['rows'])} operations={len(covered_ops)}/{len(known['operations'])} "
      f"tests={len(covered_tests)}/{len(known['tests'])}")
print("rows without user story:", ", ".join(no_story) or "none")
print("rows without test:", ", ".join(no_test) or "none")
if problems:
    raise SystemExit(f"{len(problems)} problem(s)")
print("PASS: all IDs exist in pinned sources; every operation and test traced")
