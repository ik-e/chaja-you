"""OpenAPI 17.5 contract access: the pinned spec is the single public wire authority.

`openapi-v17.5.json` next to this module is a byte-identical copy of docs/design/api/openapi-v17.5.json
(enforced by tests). Validation errors expose locations only, never submitted values.
"""

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

SPEC_PATH = Path(__file__).with_name("openapi-v17.5.json")
_BASE = "urn:chaja:openapi-v17.5"
_METHODS = {"get", "post", "put", "patch", "delete"}
_JSON = "application/json"


class ContractViolation(Exception):
    def __init__(self, locations: list[str]):
        super().__init__(f"contract violation at {locations}")
        self.locations = locations


def _escape(token: str) -> str:
    return token.replace("~", "~0").replace("/", "~1")


class Contract:
    def __init__(self, spec: dict[str, Any]):
        self._spec = spec
        resource = Resource.from_contents(spec, default_specification=DRAFT202012)
        self._registry = Registry().with_resource(_BASE, resource)
        self._ops: dict[str, tuple[str, str, dict[str, Any]]] = {}
        for path, item in spec["paths"].items():
            for method, op in item.items():
                if method in _METHODS:
                    self._ops[op["operationId"]] = (path, method, op)
        self._validators: dict[str, Draft202012Validator] = {}

    # --- discovery ---
    def operation_ids(self) -> set[str]:
        return set(self._ops)

    def operations_with_body(self) -> set[str]:
        return {op_id for op_id, (_, _, op) in self._ops.items() if "requestBody" in op}

    def request_fields(self, op_id: str) -> tuple[set[str], set[str]]:
        """Top-level (properties, required) of the request body, following $ref and allOf."""
        content = self._ops[op_id][2]["requestBody"]["content"]
        schema = next(iter(content.values()))["schema"]
        return self._collect(schema)

    def _collect(self, schema: dict[str, Any]) -> tuple[set[str], set[str]]:
        schema = self._deref(schema)
        props, required = set(schema.get("properties", {})), set(schema.get("required", []))
        for sub in schema.get("allOf", []):
            p, r = self._collect(sub)
            props |= p
            required |= r
        return props, required

    def _deref(self, schema: dict[str, Any]) -> dict[str, Any]:
        while "$ref" in schema:
            schema = self._lookup(schema["$ref"])
        return schema

    def _lookup(self, ref: str) -> Any:
        if not ref.startswith("#/"):
            raise KeyError(ref)
        node: Any = self._spec
        for raw in ref[2:].split("/"):
            token = raw.replace("~1", "/").replace("~0", "~")
            node = node[int(token)] if isinstance(node, list) else node[token]
        return node

    def unresolved_refs(self) -> list[str]:
        missing: list[str] = []

        def walk(node: Any) -> None:
            if isinstance(node, dict):
                ref = node.get("$ref")
                if isinstance(ref, str):
                    try:
                        self._lookup(ref)
                    except (KeyError, IndexError, ValueError):
                        missing.append(ref)
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(self._spec)
        return missing

    # --- validation ---
    def _pointer(self, op_id: str, *tail: str) -> str:
        path, method, _ = self._ops[op_id]
        return "#/" + "/".join(_escape(t) for t in ("paths", path, method, *tail))

    def _validator(self, pointer: str) -> Draft202012Validator:
        if pointer not in self._validators:
            self._validators[pointer] = Draft202012Validator(
                {"$ref": _BASE + pointer}, registry=self._registry, format_checker=FormatChecker()
            )
        return self._validators[pointer]

    @staticmethod
    def _check(validator: Draft202012Validator, instance: Any) -> None:
        locations = sorted(
            {"/".join(str(p) for p in e.absolute_path) for e in validator.iter_errors(instance)}
        )
        if locations:
            raise ContractViolation(locations)

    def validate_component(self, name: str, instance: Any) -> None:
        self._check(self._validator(f"#/components/schemas/{_escape(name)}"), instance)

    def validate_request(self, op_id: str, instance: Any) -> None:
        content = self._ops[op_id][2].get("requestBody", {}).get("content", {})
        if _JSON not in content:
            raise KeyError(f"{op_id} has no JSON request body")
        self._check(
            self._validator(self._pointer(op_id, "requestBody", "content", _JSON, "schema")),
            instance,
        )

    def validate_response(self, op_id: str, status: int, instance: Any) -> None:
        response = self._ops[op_id][2]["responses"].get(str(status))
        if response is None or _JSON not in response.get("content", {}):
            raise ContractViolation([f"<status {status} not declared with JSON body>"])
        self._check(
            self._validator(
                self._pointer(op_id, "responses", str(status), "content", _JSON, "schema")
            ),
            instance,
        )


CONTRACT = Contract(json.loads(SPEC_PATH.read_text(encoding="utf-8")))
