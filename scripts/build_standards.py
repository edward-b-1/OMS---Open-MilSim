"""Validate canonical records and render reproducible chapter and combined assessments."""
import argparse
import json
from pathlib import Path

import markdown
import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject ambiguous YAML rather than silently replacing a requirement."""


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if key in result:
            raise ValueError(f"Duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node)
    return result


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping
)


def read_yaml(path):
    return yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)


def heading_ids(path):
    md = markdown.Markdown(extensions=["toc"])
    md.convert(path.read_text(encoding="utf-8"))

    def walk(tokens):
        for token in tokens:
            yield token["id"]
            yield from walk(token.get("children", []))

    return set(walk(md.toc_tokens))


def load_records(root=ROOT):
    schema = json.loads((root / "standards/schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    records = {}
    chapters = set()
    for path in sorted((root / "standards/competencies").glob("*.yaml")):
        record = read_yaml(path)
        validator.validate(record)
        ident = record["id"]
        if ident in records or path.stem != ident:
            raise ValueError(f"Duplicate ID or filename mismatch: {path.name}")
        if int(ident.split("-")[1]) != record["chapter"]:
            raise ValueError(f"Chapter mismatch: {ident}")
        if record["status"] != "deprecated":
            source, anchor = record["source_section"].split("#")
            target = (root / "docs" / source).resolve()
            if not target.is_relative_to((root / "docs").resolve()) or not target.is_file():
                raise ValueError(f"Missing or unsafe instructional source: {ident}")
            if not source.startswith(f'{record["chapter"]:02d}-'):
                raise ValueError(f"Instructional chapter mismatch: {ident}")
            if anchor not in heading_ids(target):
                raise ValueError(f"Missing instructional heading: {ident}: {anchor}")
        if "benchmark" in record and record["benchmark"]["source_url"] not in record["references"]:
            raise ValueError(f"Benchmark source missing from references: {ident}")
        records[ident] = record
        if record["status"] != "deprecated":
            chapters.add(record["chapter"])
    ledger = read_yaml(root / "standards/identifier-ledger.yaml")
    if not isinstance(ledger, dict) or set(ledger) != {"allocated_ids", "retired_ids"}:
        raise ValueError("Identifier ledger must contain allocated_ids and retired_ids")
    allocated, retired = ledger["allocated_ids"], ledger["retired_ids"]
    if not isinstance(allocated, list) or not isinstance(retired, list):
        raise ValueError("Identifier ledger entries must be lists")
    if len(allocated) != len(set(allocated)) or len(retired) != len(set(retired)):
        raise ValueError("Duplicate identifier in ledger")
    if set(allocated) != set(records):
        raise ValueError("Allocated IDs must retain records, including retirement tombstones")
    deprecated = {ident for ident, r in records.items() if r["status"] == "deprecated"}
    if set(retired) != deprecated:
        raise ValueError("Retired IDs cannot be reused; deprecated records must be in the ledger")
    if chapters != set(range(8)):
        raise ValueError("Active competency coverage is required for chapters 0-7")
    for ident, record in records.items():
        for prerequisite in record["prerequisites"]:
            if prerequisite not in records or prerequisite in retired:
                raise ValueError(f"Missing or retired prerequisite: {ident}: {prerequisite}")

    visited, visiting = set(), set()

    def visit(ident):
        if ident in visiting:
            raise ValueError(f"Cyclic prerequisite: {ident}")
        if ident in visited:
            return
        visiting.add(ident)
        for prerequisite in records[ident]["prerequisites"]:
            visit(prerequisite)
        visiting.remove(ident)
        visited.add(ident)

    for ident in records:
        visit(ident)
    return list(records.values())


def render_benchmark(record):
    benchmark = record["benchmark"]
    return [
        f'### {benchmark["profile"]}', "",
        f'[Official source]({benchmark["source_url"]}) — {benchmark["source_locator"]}.', "",
        '**Currency:** ' + benchmark["currency"], "",
        '| Activity | Published target |', '| --- | --- |',
        *[f'| {row["activity"]} | {row["requirement"]} |' for row in benchmark["targets"]], "",
        '**Protocol limits:** ' + benchmark["protocol_limits"], "",
    ]


def render_record(record, chapter_view=False):
    source = record["source_section"] if chapter_view else "../" + record["source_section"]
    if chapter_view:
        source = "index.md#" + record["source_section"].split("#")[1]
    assessment = record["assessment"]
    lines = [
        f'## {record["id"]} – {record["title"]}', "",
        f'Status: **{record["status"]}**. Record version: **{record["version"]}**. '
        f'Method: **{assessment["method"]}**.', "",
        f'[Instructional section]({source})', "",
        "**Prerequisites:** " + (", ".join(record["prerequisites"]) or "None specified."), "",
        "**Conditions:** " + record["conditions"], "",
        "### Learning outcomes", "",
        *["- " + value for value in record["learning_outcomes"]], "",
        "### Assessment criteria", "",
        *[f"{i}. {value}" for i, value in enumerate(assessment["criteria"], 1)], "",
        "### Evidence", "",
        *["- " + value for value in assessment["evidence"]], "",
        "### Safety stops", "",
        *["- " + value for value in assessment["safety_stops"]], "",
        "### References", "",
        *([f"- [Source {i}]({url})" for i, url in enumerate(record["references"], 1)]
          or ["No external source claimed; original recreational teaching design."]), "",
        "**Review:** " + ("Recorded; inspect the canonical review evidence."
                         if record["review"] else "Independent review outstanding."), "",
    ]
    if "benchmark" in record:
        lines.extend(render_benchmark(record))
    return lines


def generated_outputs(records, root=ROOT):
    notice = (
        "Generated from canonical YAML competency records; do not edit this file. "
        "Draft records are not established standards."
    )
    lines = [
        "# Assessment reference", "", notice, "",
        "[Administration, decisions and recording](assessment-administration.md)", "",
    ]
    active = [r for r in records if r["status"] != "deprecated"]
    retired = sorted((r for r in records if r["status"] == "deprecated"), key=lambda r: r["id"])
    for record in sorted(active, key=lambda r: r["id"]):
        lines.extend(render_record(record))
    if retired:
        lines.extend(["## Retired identifiers", "",
                      "These records are retained as canonical tombstones and cannot be used for new assessments. "
                      "Historical teaching references belong to the retired version in Git.", "",
                      "| Identifier | Former title | Retirement |", "| --- | --- | --- |"])
        for record in retired:
            lines.append(f'| {record["id"]} | {record["title"]} | {record["retirement"]} |')
        lines.append("")
    outputs = {root / "docs/appendices/assessments.md": "\n".join(lines)}
    for chapter in range(8):
        selected = sorted((r for r in active if r["chapter"] == chapter), key=lambda r: r["id"])
        folder = selected[0]["source_section"].split("/")[0]
        lines = [
            f"# Chapter {chapter} assessment standards", "", notice, "",
            "[Instruction](index.md) · "
            "[Administration](../appendices/assessment-administration.md) · "
            "[Consolidated reference](../appendices/assessments.md)", "",
        ]
        for record in selected:
            lines.extend(render_record(record, chapter_view=True))
        outputs[root / "docs" / folder / "assessments.md"] = "\n".join(lines)
    benchmarks = [r for r in active if "benchmark" in r]
    if benchmarks:
        lines = ["# Infantry fitness benchmarks", "", notice, "",
                 "[Chapter 0 instruction](index.md) · [Assessment standards](assessments.md)", "",
                 "The entry profile is preparatory. The trained-infantry benchmark comprises both GCC profiles below. "
                 "Check each profile's currency and protocol limits before using it.", ""]
        for record in sorted(benchmarks, key=lambda r: r["id"]):
            lines.extend([f'## {record["id"]}', "", *render_benchmark(record)])
        outputs[root / "docs/00-physical-fitness/benchmarks.md"] = "\n".join(lines)
        chapter_path = root / "docs/00-physical-fitness/index.md"
        chapter_text = chapter_path.read_text(encoding="utf-8")
        start = "<!-- OMS:FITNESS-BENCHMARKS:START -->"
        end = "<!-- OMS:FITNESS-BENCHMARKS:END -->"
        if chapter_text.count(start) != 1 or chapter_text.count(end) != 1:
            raise ValueError("Chapter 0 needs exactly one generated benchmark block")
        before, _, remainder = chapter_text.partition(start)
        _, found, after = remainder.partition(end)
        if not found:
            raise ValueError("Chapter 0 benchmark markers are out of order")
        embedded = ["<!-- Generated from canonical competency benchmark objects. -->", ""]
        for record in sorted(benchmarks, key=lambda r: r["id"]):
            embedded.extend(render_benchmark(record))
        outputs[chapter_path] = before + start + "\n\n" + "\n".join(embedded) + "\n" + end + after
    return outputs


def write_outputs(outputs, check=False):
    stale = []
    for path, content in outputs.items():
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        stale.append(str(path))
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    if check and stale:
        raise ValueError("Generated output is stale:\n" + "\n".join(stale))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate generated output without writing")
    args = parser.parse_args()
    records = load_records()
    write_outputs(generated_outputs(records), args.check)
    active = sum(record["status"] != "deprecated" for record in records)
    print(f"Validated {active} active and {len(records) - active} retired competencies; "
          f"generated views {'checked' if args.check else 'updated'}")


if __name__ == "__main__":
    main()

