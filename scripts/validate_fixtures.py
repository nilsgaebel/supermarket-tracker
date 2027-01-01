#!/usr/bin/env python3
"""Validate receipt fixtures in testdata/receipts/.

Checks the JSON schema (when the 'jsonschema' package is installed) and the
arithmetic rules that JSON Schema cannot express:
  - sum(lineTotalCents) + depositCents == totalCents
  - round(quantity * unitPriceCents) == lineTotalCents

Usage: python3 scripts/validate_fixtures.py
"""
import json
import sys
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent.parent / "testdata" / "receipts"


def check_arithmetic(name, doc):
    errors = []
    total = sum(item["lineTotalCents"] for item in doc["items"]) + doc["depositCents"]
    if total != doc["totalCents"]:
        errors.append(
            f"{name}: items plus deposit sum to {total}, totalCents is {doc['totalCents']}"
        )
    for index, item in enumerate(doc["items"], start=1):
        expected = round(item["quantity"] * item["unitPriceCents"])
        if expected != item["lineTotalCents"]:
            errors.append(
                f"{name}: item {index} ({item['rawName']}): "
                f"{item['quantity']} x {item['unitPriceCents']} = {expected}, "
                f"lineTotalCents is {item['lineTotalCents']}"
            )
    return errors


def main():
    schema = json.loads((FIXTURE_DIR / "receipt.schema.json").read_text(encoding="utf-8"))
    try:
        from jsonschema import Draft202012Validator
        validator = Draft202012Validator(schema)
    except ImportError:
        validator = None
        print("note: 'jsonschema' not installed, schema check skipped")

    files = sorted(p for p in FIXTURE_DIR.glob("*.json") if p.name != "receipt.schema.json")
    errors = []
    for path in files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        if validator is not None:
            errors += [f"{path.name}: {e.message}" for e in validator.iter_errors(doc)]
        errors += check_arithmetic(path.name, doc)
        print(f"checked {path.name}: {len(doc['items'])} items, total {doc['totalCents']}")

    for message in errors:
        print("ERROR", message)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
