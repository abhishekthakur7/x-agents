#!/usr/bin/env python3
"""Validate an 11-field Agent Handoff Map JSON file against handoff-map.schema.json.

Uses jsonschema (Draft 2020-12) when available, with a full stdlib-only fallback
so it runs cleanly in minimal CI containers and developer machines without pip installs.
"""

from __future__ import annotations

import json
import os
import re
import sys
from typing import Any


def _validate_node(value: Any, schema: dict[str, Any], path: str, errors: list[str]) -> None:
    expected_type = schema.get("type")
    if expected_type == "object":
        if not isinstance(value, dict):
            errors.append(f"{path}: expected object, got {type(value).__name__}")
            return
        required = schema.get("required", [])
        for key in required:
            if key not in value:
                errors.append(f"{path}: missing required field '{key}'")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append(f"{path}: unexpected field '{key}' (additionalProperties is false)")
        for key, val in value.items():
            if key in props:
                _validate_node(val, props[key], f"{path}.{key}", errors)

    elif expected_type == "array":
        if not isinstance(value, list):
            errors.append(f"{path}: expected array, got {type(value).__name__}")
            return
        min_items = schema.get("minItems")
        if min_items is not None and len(value) < min_items:
            errors.append(f"{path}: expected at least {min_items} item(s), got {len(value)}")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(value):
                _validate_node(item, item_schema, f"{path}[{idx}]", errors)

    elif expected_type == "string":
        if not isinstance(value, str):
            errors.append(f"{path}: expected string, got {type(value).__name__}")
            return
        min_len = schema.get("minLength")
        if min_len is not None and len(value) < min_len:
            errors.append(f"{path}: string length {len(value)} < minLength {min_len}")
        max_len = schema.get("maxLength")
        if max_len is not None and len(value) > max_len:
            errors.append(f"{path}: string length {len(value)} > maxLength {max_len}")
        pattern = schema.get("pattern")
        if pattern is not None and re.search(pattern, value) is None:
            errors.append(f"{path}: value '{value}' does not match pattern '{pattern}'")
        enum_vals = schema.get("enum")
        if enum_vals is not None and value not in enum_vals:
            errors.append(f"{path}: value '{value}' not in allowed enum {enum_vals}")

    elif expected_type == "integer":
        if not isinstance(value, int) or isinstance(value, bool):
            errors.append(f"{path}: expected integer, got {type(value).__name__}")
            return
        minimum = schema.get("minimum")
        if minimum is not None and value < minimum:
            errors.append(f"{path}: value {value} < minimum {minimum}")
        maximum = schema.get("maximum")
        if maximum is not None and value > maximum:
            errors.append(f"{path}: value {value} > maximum {maximum}")


def validate(instance: Any, schema: dict[str, Any]) -> tuple[str, list[str]]:
    try:
        from jsonschema import Draft202012Validator  # type: ignore

        validator = Draft202012Validator(schema)
        errs = [
            f"$.{'.'.join(str(p) for p in e.path) or '<root>'}: {e.message}"
            for e in sorted(validator.iter_errors(instance), key=lambda x: list(x.path))
        ]
        return ("jsonschema-draft202012", errs)
    except ImportError:
        errs: list[str] = []
        _validate_node(instance, schema, "$", errs)
        return ("stdlib-fallback", errs)


def resolve_default_schema() -> str:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(script_dir, "..", "..", "schemas", "handoff-map.schema.json"),
        os.path.join(os.getcwd(), ".ci", "handoff-map.schema.json"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return os.path.normpath(path)
    return candidates[0]


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print("Usage: validate-handoff.py <handoff.json> [schema.json]")
        return 0 if len(argv) >= 2 else 2

    handoff_path = argv[1]
    schema_path = argv[2] if len(argv) >= 3 else resolve_default_schema()

    try:
        with open(handoff_path, "r", encoding="utf-8") as f:
            instance = json.load(f)
    except Exception as exc:
        print(f"ERROR: Could not read handoff JSON '{handoff_path}': {exc}", file=sys.stderr)
        return 2

    try:
        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)
    except Exception as exc:
        print(f"ERROR: Could not read schema JSON '{schema_path}': {exc}", file=sys.stderr)
        return 2

    engine, errors = validate(instance, schema)
    if errors:
        print(f"INVALID handoff artifact ({handoff_path}) [{engine}]:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"VALID handoff artifact: {handoff_path} "
        f"(id={instance.get('handoff_id')}, zone={instance.get('blast_radius_zone')}, "
        f"status={instance.get('status')}) [{engine}]"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
