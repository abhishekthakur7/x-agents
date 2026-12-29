#!/usr/bin/env python3
"""Validate a Structural Ref-Only Coordinator Dispatch Envelope JSON artifact.

Enforces schema shape plus structural anti-embellishment invariants:
1. mode == 'user_message' requires >= 1 source_messages and FORBIDS wake_note.
2. mode == 'automated_wake' requires source_messages == [] and wake_note <= 80 words.
3. Every ref entry is regex-validated strictly by its kind.
"""

from __future__ import annotations

import json
import os
import re
import sys
from typing import Any

REF_PATTERNS: dict[str, re.Pattern[str]] = {
    "pr_url": re.compile(r"^https://[^\s]+/(pull|merge_requests)/\d+$"),
    "issue_url": re.compile(r"^https://[^\s]+/(issues|issue)/[A-Za-z0-9_-]+$"),
    "diff_range": re.compile(r"^[A-Za-z0-9._/-]+\.{2,3}[A-Za-z0-9._/-]+$"),
    "filepath": re.compile(r"^(?!/)([A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+$"),
    "skill_path": re.compile(r"^(?!/)([A-Za-z0-9._-]+/)*SKILL\.md$"),
    "commit_sha": re.compile(r"^[0-9a-fA-F]{7,40}$"),
}


def validate_invariants(instance: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = [
        "dispatch_id",
        "mode",
        "blast_radius_zone",
        "source_messages",
        "refs",
        "worker_checksum_required",
        "direct_followup_to_user",
    ]
    allowed = set(required) | {"wake_note"}
    for key in required:
        if key not in instance:
            errors.append(f"$: missing required field '{key}'")
    for key in instance:
        if key not in allowed:
            errors.append(f"$: unexpected field '{key}'")

    if errors:
        return errors

    mode = instance["mode"]
    if mode not in ("user_message", "automated_wake"):
        errors.append(f"$.mode: invalid mode '{mode}'")

    zone = instance["blast_radius_zone"]
    if zone not in ("green", "yellow", "red"):
        errors.append(f"$.blast_radius_zone: invalid zone '{zone}'")

    source_messages = instance["source_messages"]
    if not isinstance(source_messages, list):
        errors.append("$.source_messages: expected array")
        source_messages = []

    wake_note = instance.get("wake_note")

    if mode == "user_message":
        if len(source_messages) < 1:
            errors.append("$.source_messages: user_message mode requires at least 1 immutable source message")
        if wake_note is not None:
            errors.append("$.wake_note: forbidden in user_message mode (prevents coordinator instruction drift)")
    elif mode == "automated_wake":
        if len(source_messages) > 0:
            errors.append("$.source_messages: must be empty in automated_wake mode")
        if not isinstance(wake_note, str) or not wake_note.strip():
            errors.append("$.wake_note: required non-empty string in automated_wake mode")
        elif len(wake_note.split()) > 80:
            errors.append(f"$.wake_note: {len(wake_note.split())} words exceeds 80-word cap")

    for idx, msg in enumerate(source_messages):
        if not isinstance(msg, dict) or not isinstance(msg.get("message_id"), str) or not msg["message_id"]:
            errors.append(f"$.source_messages[{idx}]: must be object with non-empty string 'message_id'")
            continue
        slices = msg.get("paragraph_slices")
        if slices is not None:
            if not isinstance(slices, list) or not slices or not all(isinstance(s, int) and not isinstance(s, bool) and s >= 0 for s in slices):
                errors.append(f"$.source_messages[{idx}].paragraph_slices: must be non-empty array of non-negative integers")

    refs = instance["refs"]
    if not isinstance(refs, list):
        errors.append("$.refs: expected array")
    else:
        for idx, ref in enumerate(refs):
            if not isinstance(ref, dict):
                errors.append(f"$.refs[{idx}]: expected object")
                continue
            kind = ref.get("kind")
            val = ref.get("value")
            if kind not in REF_PATTERNS:
                errors.append(f"$.refs[{idx}].kind: invalid kind '{kind}'")
                continue
            if not isinstance(val, str) or not REF_PATTERNS[kind].match(val):
                errors.append(f"$.refs[{idx}].value: '{val}' does not match strict format for kind '{kind}'")
            if kind in ("filepath", "skill_path") and ".." in val.split("/"):
                errors.append(f"$.refs[{idx}].value: path traversal '..' forbidden")

    for flag in ("worker_checksum_required", "direct_followup_to_user"):
        if not isinstance(instance[flag], bool):
            errors.append(f"$.{flag}: expected boolean")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print("Usage: validate-dispatch.py <dispatch-envelope.json>")
        return 0 if len(argv) >= 2 else 2

    path = argv[1]
    try:
        with open(path, "r", encoding="utf-8") as f:
            instance = json.load(f)
    except Exception as exc:
        print(f"ERROR: Could not load '{path}': {exc}", file=sys.stderr)
        return 2

    if not isinstance(instance, dict):
        print("INVALID dispatch envelope: root must be a JSON object", file=sys.stderr)
        return 1

    errors = validate_invariants(instance)
    if errors:
        print(f"INVALID dispatch envelope ({path}):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"VALID dispatch envelope: {path} "
        f"(id={instance['dispatch_id']}, mode={instance['mode']}, "
        f"refs={len(instance['refs'])})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
