#!/usr/bin/env python3
"""Validate the active candidate using the standard Draft 2020-12 library.

Run from any directory: python path/to/validate-v03.py
Requires jsonschema>=4.18 (not an application dependency). No network at runtime.
This verifies schema syntax, references, API paths, selected fixtures and field
examples. It does not validate actual HTTP, PostgreSQL, authority or all semantic
combinations. A nonzero exit means validation failed.
"""
from pathlib import Path
import json
import re
from importlib.metadata import version

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))

schema = load("exchange-v03.json")
contract = load("contract-v03.json")
dictionary = load("dictionary-v03.json")
fixtures = load("schema-regression-v03.json")
Draft202012Validator.check_schema(schema)
defs = schema["$defs"]
checker = FormatChecker()

def resolve_ref(ref):
    if not ref.startswith("#/$defs/"):
        raise AssertionError(f"nonlocal ref: {ref}")
    name = ref.removeprefix("#/$defs/")
    assert name in defs, f"unresolved: {ref}"

def walk(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref":
                resolve_ref(value)
                yield value
            else:
                yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)

refs = sum(1 for _ in walk(schema))
def validator(name):
    assert name in defs, name
    # Keep the original root ID and all local definitions.
    wrapped = {"$schema": schema["$schema"], "$id": schema["$id"],
               "$defs": defs, "$ref": "#/$defs/" + name}
    return Draft202012Validator(wrapped, format_checker=checker)

for name in defs:
    Draft202012Validator.check_schema(defs[name])

route_keys = set()
for route in contract["routes"]:
    key = (route["method"], route["path"])
    assert key not in route_keys, key
    route_keys.add(key)
    req, res = route["request"], route["response"]
    for name in (req["path"], req["query"], req["body"],
                 res["success_schema"], res["error_schema"]):
        if name:
            assert name in defs, (route["id"], name)
    fields = set(re.findall(r"\{([^}]+)\}", route["path"]))
    path_def = defs[req["path"]] if req["path"] else {}
    assert fields == set(path_def.get("properties", {})), route["id"]
    assert fields == set(path_def.get("required", [])), route["id"]

sample_count = null_count = 0
for table in dictionary["tables"]:
    for field in table["fields"]:
        ref = field.get("validation_ref")
        if not ref:
            continue
        resolve_ref(ref)
        if field["sample"] is None:
            assert field["requiredness"] != "required", field["name"]
            null_count += 1
            continue
        validator(ref.removeprefix("#/$defs/")).validate(field["sample"])
        sample_count += 1

for case in fixtures["cases"]:
    valid = validator(case["schema"]).is_valid(case["value"])
    assert valid == case["valid"], case["id"]

print(json.dumps({"validator": "jsonschema " + version("jsonschema"),
    "draft": "2020-12", "definitions": len(defs), "refs": refs,
    "routes": len(route_keys), "json_field_examples": sample_count,
    "sql_null_examples": null_count, "regression_cases": len(fixtures["cases"]),
    "status": "PASS"}, ensure_ascii=False))
