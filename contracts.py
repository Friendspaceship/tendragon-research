"""Validate Tendragoncloud Research study and task-contract JSON files."""
import argparse
import json
from pathlib import Path
import re
import sys


REQUIRED_KEYS = ("question", "source", "evidence", "task", "review")
REQUIRED_SOURCE_KEYS = ("title", "url", "locator")
FORBIDDEN_PATTERNS = (
    (
        "local path",
        re.compile(r"(?:(?<![\w.])/(?:home|Users)/|/mnt/[a-z]/|\b[A-Za-z]:\\|\\\\wsl)"),
    ),
    (
        "credential token",
        re.compile(
            r"(?:ghp_[A-Za-z0-9]{10,}|github_pat_[A-Za-z0-9_]{10,}"
            r"|xai-[A-Za-z0-9]{20,}|AIza[A-Za-z0-9_-]{10,}"
            r"|AKIA[0-9A-Z]{16}|\bsk-[A-Za-z0-9_-]{10,})"
        ),
    ),
)


class ContractError(ValueError):
    """Raised when a study or task contract fails structural or disclosure checks."""


def unique_fields(pairs):
    """Reject duplicate keys when decoding JSON objects."""
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ContractError("duplicate JSON fields")
    return fields


def _scan_strings(value, path="root"):
    if isinstance(value, str):
        for label, pattern in FORBIDDEN_PATTERNS:
            if pattern.search(value):
                raise ContractError(f"disallowed {label} in {path}")
    elif isinstance(value, dict):
        for idx, (key, item) in enumerate(value.items()):
            _scan_strings(key, f"{path}.<key #{idx}>")
            _scan_strings(item, f"{path}.{key}")
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            _scan_strings(item, f"{path}[{idx}]")


def validate_contract(raw_json):
    """Parse and validate one study/task contract JSON string.

    Note: The forbidden-pattern scan is a basic hygiene check, not a disclosure guarantee.
    """
    try:
        data = json.loads(raw_json, object_pairs_hook=unique_fields)
    except ContractError:
        raise
    except (TypeError, ValueError) as error:
        raise ContractError("invalid JSON contract") from error
    if not isinstance(data, dict):
        raise ContractError("contract must be a JSON object")

    missing = [key for key in REQUIRED_KEYS if key not in data]
    if missing:
        raise ContractError(f"missing required contract keys: {', '.join(missing)}")

    for key in ("question", "task", "review"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise ContractError(f"{key} must be a non-empty string")

    source = data["source"]
    if not isinstance(source, dict):
        raise ContractError("source must be an object")
    missing_src = [key for key in REQUIRED_SOURCE_KEYS if key not in source]
    if missing_src:
        raise ContractError(f"missing source provenance keys: {', '.join(missing_src)}")
    for key in REQUIRED_SOURCE_KEYS:
        if not isinstance(source[key], str) or not source[key].strip():
            raise ContractError(f"source.{key} must be a non-empty string")

    evidence = data["evidence"]
    if not isinstance(evidence, dict) or not evidence:
        raise ContractError("evidence must be a non-empty object")

    _scan_strings(data)
    return data


def validate_file(path):
    """Read and validate one contract JSON file, returning summary metadata."""
    contract_path = Path(path)
    try:
        raw = contract_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ContractError("file is not valid UTF-8") from error
    data = validate_contract(raw)
    return {
        "path": str(contract_path),
        "title": data["source"]["title"],
        "evidence_keys": sorted(data["evidence"].keys()),
        "status": "ok",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contracts", nargs="+", type=Path, help="One or more study contract JSON files.")
    args = parser.parse_args(argv)
    summaries = []
    errors = []
    for path in args.contracts:
        try:
            summaries.append(validate_file(path))
        except (OSError, ContractError) as error:
            errors.append(f"{path}: {error}")
    if summaries:
        json.dump(summaries, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    if errors:
        for msg in errors:
            print(f"ERROR: {msg}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
