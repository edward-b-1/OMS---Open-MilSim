"""Validate canonical competency records and generate assessment reference."""
import json
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator

root = Path(__file__).resolve().parents[1]
schema = json.loads((root / "standards/schema.json").read_text())
validator = Draft202012Validator(schema)
records = []
seen = set()
for path in sorted((root / "standards/competencies").glob("*.yaml")):
    record = yaml.safe_load(path.read_text())
    validator.validate(record)
    ident = record["id"]
    if ident in seen or int(ident.split("-")[1]) != record["chapter"]:
        raise ValueError(f"Duplicate or inconsistent identifier: {ident}")
    seen.add(ident)
    records.append(record)
lines = ["# Assessment reference", "", "Generated from canonical competency records. Draft records are not established standards.", ""]
for r in sorted(records, key=lambda r: r["id"]):
    lines.extend([f'## {r["id"]} – {r["title"]}', "", f'Status: {r["status"]}. Method: {r["assessment"]["method"]}.', "", *["- " + c for c in r["assessment"]["criteria"]], ""])
(root / "docs/appendices/assessments.md").write_text("\n".join(lines), encoding="utf-8")
print(f"Validated {len(records)} competencies")
