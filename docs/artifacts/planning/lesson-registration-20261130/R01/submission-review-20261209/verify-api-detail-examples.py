"""Reproduce the full standard Draft 2020-12 schema validation locally.

Run from this directory with Python and jsonschema installed:
    python verify-api-detail-examples.py
No HTTP, external execution, DB mutation or network access.
The two shared-type JSON files are pinned transitive copies; compare to original
source pins separately when changing contracts.
"""
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

here = Path(__file__).resolve().parent
examples = json.loads((here / "api-detail-examples.json").read_text(encoding="utf-8"))["examples"]
total = 0
failures = []
for generation, samples in examples.items():
    schema = json.loads((here / f"api-detail-{generation}-shared-types.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    for name, sample in samples.items():
        root = {**schema, "$ref": f"#/$defs/{name}"}
        errors = list(Draft202012Validator(root, format_checker=FormatChecker()).iter_errors(sample))
        total += 1
        if errors:
            failures.append({"generation": generation, "type": name, "errors": [x.message for x in errors]})
print(json.dumps({"total": total, "passed": total - len(failures), "failed": failures}, ensure_ascii=False, indent=2))
raise SystemExit(bool(failures))
