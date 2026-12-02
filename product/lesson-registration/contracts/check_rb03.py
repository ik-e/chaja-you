#!/usr/bin/env python3
"""Verify the pinned RB-03 design and optionally run its original validator.

Run in the R01 preparation checkout, not the legacy product checkout.
No source files, database, external provider or application state are changed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

BASELINE = Path("docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/DEV-BASELINE-20261202.json")
EXPECTED = {"README.md", "lifecycle-v03.json", "semantics-v03.json", "contract-v03.json",
            "trace-v03.json", "dictionary-v03.json", "exchange-v03.json", "native-schema-v03.sql",
            "R04-INTERACTION-CHECKLIST.md", "validate-v03.py", "schema-regression-v03.json"}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def check(repo, run_validator=False):
    design = json.loads((repo / BASELINE).read_text(encoding="utf-8"))["design"]
    if design["review_baseline"] != "RB-20261202-03":
        raise ValueError("unexpected review baseline")
    sha = design["sha"]
    if git(repo, "rev-parse", "--verify", sha + "^{commit}").decode().strip() != sha:
        raise ValueError("design commit must be the exact full SHA")
    pins = design["pins"]
    names = [Path(pin["path"]).name for pin in pins]
    if len(names) != len(EXPECTED) or set(names) != EXPECTED:
        raise ValueError("missing, duplicate or unexpected design pins")
    with tempfile.TemporaryDirectory(prefix="rb03-") as tmp:
        for pin in pins:
            path = pin["path"]
            if pin["ref"] != sha or path != design["path"] + Path(path).name:
                raise ValueError("unexpected pin reference: " + path)
            raw = git(repo, "show", sha + ":" + path)
            blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            if blob != pin["blob"]:
                raise ValueError("blob mismatch: " + path)
            (Path(tmp) / Path(path).name).write_bytes(raw)
        print(json.dumps({"baseline": design["review_baseline"], "sha": sha,
                          "pins": len(pins), "pin_status": "PASS"}), flush=True)
        if run_validator:
            subprocess.run([sys.executable, str(Path(tmp) / "validate-v03.py")], check=True)
        else:
            print("Official validator: NOT_RUN (use --validate)", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate", action="store_true", help="run pinned original Python validator")
    args = parser.parse_args()
    try:
        check(Path(__file__).resolve().parents[3], args.validate)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"RB-03 check failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
