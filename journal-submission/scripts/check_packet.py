"""Compare a frozen submission packet with fields observed in its files and portal."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path, PureWindowsPath


def load_object(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name}: expected a JSON object")
    return value


def normalized(value):
    if isinstance(value, str):
        return " ".join(value.split())
    if isinstance(value, list):
        return [normalized(item) for item in value]
    if isinstance(value, dict):
        return {key: normalized(item) for key, item in value.items()}
    return value


def comparable(value) -> str:
    return json.dumps(normalized(value), sort_keys=True)


def audit(plan_path: Path, observations_path: Path) -> dict:
    plan = load_object(plan_path)
    observed = load_object(observations_path)
    fields = plan["fields"]
    surfaces = observed["surfaces"]
    status = observed["portal_status"]
    if not isinstance(status, str) or not status.strip():
        raise ValueError("portal_status requires an observed status or 'unverified'")
    if not isinstance(fields, dict) or not isinstance(surfaces, dict):
        raise ValueError("fields and surfaces must be JSON objects")
    if not isinstance(plan["checks"], dict) or not plan["checks"]:
        raise ValueError("checks must name the source surfaces and fields to compare")
    if not isinstance(plan["files"], list) or not plan["files"]:
        raise ValueError("files must list the frozen package")
    if not isinstance(observed["portal_files"], list):
        raise ValueError("portal_files must be an ordered array")

    findings = []
    comparisons = 0
    for surface, keys in plan["checks"].items():
        actual = surfaces.get(surface, {})
        if not isinstance(actual, dict) or not isinstance(keys, list) or not keys:
            raise ValueError(f"{surface}: require a list of fields and an observation object")
        for field in keys:
            if field not in fields or fields[field] is None:
                raise ValueError(f"{surface}.{field}: freeze an approved value first")
            comparisons += 1
            if field not in actual or comparable(actual[field]) != comparable(fields[field]):
                findings.append({
                    "location": f"{surface}.{field}",
                    "expected": fields[field],
                    "observed": actual.get(field),
                    "issue": "mismatch" if field in actual else "not_observed",
                })

    root = plan_path.resolve().parent
    portal_files = []
    for file in plan["files"]:
        name = file["path"]
        role = file["role"]
        digest = file["sha256"]
        if not isinstance(name, str) or not isinstance(role, str) or not role.strip():
            raise ValueError("each file requires a path and role")
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(char not in "0123456789abcdef" for char in digest)
        ):
            raise ValueError(f"{name}: sha256 must be 64 lowercase hex characters")
        relative = Path(name)
        if not name.strip() or relative.anchor or PureWindowsPath(name).anchor:
            raise ValueError(f"{name}: path must stay inside the frozen package")
        try:
            path = (root / relative).resolve()
        except RuntimeError as error:
            raise ValueError(f"{name}: invalid attachment path") from error
        if not path.is_relative_to(root):
            raise ValueError(f"{name}: path must stay inside the frozen package")
        portal_files.append({"name": relative.name, "role": role})
        comparisons += 1
        actual_digest = None
        if path.is_file():
            with path.open("rb") as stream:
                actual_digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual_digest != digest:
            findings.append({
                "location": name,
                "expected": digest,
                "observed": actual_digest,
                "issue": "file_changed" if actual_digest else "file_missing",
            })

    comparisons += 1
    if observed["portal_files"] != portal_files:
        findings.append({
            "location": "portal_files",
            "expected": portal_files,
            "observed": observed["portal_files"],
            "issue": "upload_order_name_or_role",
        })
    return {
        "passed": not findings,
        "comparisons": comparisons,
        "portal_status_as_recorded": status,
        "findings": findings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="frozen packet manifest JSON")
    parser.add_argument("observations", type=Path, help="fields read from final files and draft")
    args = parser.parse_args()
    try:
        report = audit(args.plan, args.observations)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
