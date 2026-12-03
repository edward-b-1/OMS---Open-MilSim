"""Validate publication metadata and generate the reader-facing register (offline)."""
import argparse
import json
from urllib.parse import urlparse

from jsonschema import Draft202012Validator, FormatChecker

from build_standards import ROOT, heading_ids, read_yaml, write_outputs


def load_register(root=ROOT):
    schema = json.loads((root / "research/schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    register = read_yaml(root / "research/publication-register.yaml")
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(register)
    seen = set()
    for record in register["publications"]:
        if record["key"] in seen:
            raise ValueError(f'Duplicate publication key: {record["key"]}')
        seen.add(record["key"])
        for url in [record["official_url"], record["document_url"], *record["verification_evidence"]]:
            if url is None:
                continue
            host = urlparse(url).hostname or ""
            if not any(host == d or host.endswith("." + d)
                       for d in ("gov.uk", "mod.uk", "army.mil", "health.mil", "nato.int", "parliament.uk")):
                raise ValueError(f"Non-official publication source: {url}")
        for section in record["relevant_oms_sections"]:
            path, _, anchor = section.partition("#")
            target = (root / "docs" / path).resolve()
            if not target.is_relative_to((root / "docs").resolve()) or not target.is_file():
                raise ValueError(f"Missing OMS section: {section}")
            if anchor and anchor not in heading_ids(target):
                raise ValueError(f"Missing OMS heading: {section}")
        if record["verification_date"] > register["as_of"]:
            raise ValueError("Verification date is later than register date")
    return register


def generated_output(register, root=ROOT):
    lines = [
        "# Publication register", "",
        "Generated from research/publication-register.yaml; edit the canonical records.", "",
        f'**As of {register["as_of"]}.** {register["scope"]}', "",
        "**Status:** " + register["status"].replace("_", " ") + ".", "",
        "The initial manuscript and assessment baseline predates this survey "
        f'(Git commit {register["baseline_commit"]}). '
        "Currently listed means available on an official source at verification, "
        "not a guarantee that no later amendment exists. Current-source priority "
        "groups also contain explicitly unconfirmed discovery candidates.", "",
        "[Research method and outstanding searches](research-method.md) · "
        "[Scoped gap analysis](gap-analysis.md) · [Civilian evidence](references.md)", "",
        "| Register key | Identifier | Edition | Currency | Review |",
        "| --- | --- | --- | --- | --- |",
    ]
    for record in register["publications"]:
        lines.append(
            f'| [{record["key"]}](#{record["key"].lower()}) | '
            f'{record["identifier"]} | {record["edition_revision"]} | '
            f'{record["currency_status"].replace("_", " ")} | '
            f'{record["review_status"].replace("_", " ")} |'
        )
    lines.append("")
    for record in register["publications"]:
        lines += [
            f'## {record["key"]}', "", f'**{record["title"]}**', "",
            f'- Identifier: {record["identifier"]}',
            f'- Issuer: {record["issuing_organisation"]}',
            f'- Edition/revision: {record["edition_revision"]}',
            f'- Publication date: {record["publication_date"]}',
            f'- Priority: {record["priority"].replace("_", " ")}',
            f'- Currency: {record["currency_status"].replace("_", " ")}',
            f'- [Official source]({record["official_url"]})',
        ]
        if record["document_url"]:
            lines.append(
                f'- [Document link]({record["document_url"]}) '
                "(check the accessibility note before relying on this link)"
            )
        lines += [
            f'- Accessibility: {record["accessibility"]}',
            f'- Copyright/licence: {record["copyright_licence"]}',
            f'- Review: {record["review_status"].replace("_", " ")}; '
            "independent specialist review outstanding.",
            f'- Verification date: {record["verification_date"]}', "",
            "### Relevant OMS sections", "",
            *[f"- [{section}](../docs/{section})" for section in record["relevant_oms_sections"]], "",
            "### Relevant publication sections", "",
            *["- " + value for value in record["relevant_publication_sections"]], "",
            "### Identified gaps and proposed comparison", "",
            *["- " + value for value in record["identified_gaps"]], "",
            "**Notes:** " + record["notes"], "",
            "Verification evidence: " + ", ".join(
                f"[Official evidence {i}]({url})"
                for i, url in enumerate(record["verification_evidence"], 1)
            ), "",
        ]
    return {root / "research/publication-register.md": "\n".join(lines)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    register = load_register()
    write_outputs(generated_output(register), args.check)
    print(f'Validated {len(register["publications"])} publication entries; '
          f'generated view {"checked" if args.check else "updated"}')


if __name__ == "__main__":
    main()
