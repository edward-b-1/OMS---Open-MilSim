# Competency registry

Each record has a permanent ID, semantic record version, chapter, review status, instructional section, prerequisites, learning outcomes, conditions, criteria, evidence, safety stops, sources and review evidence. Records use JSON-compatible YAML and UTF-8. The JSON Schema is the record contract. Run the generator from the repository root before building the website.

```text
python scripts/build_standards.py
python scripts/build_standards.py --check
python -m unittest discover -s tests -v
python -m mkdocs build --strict
```

The generator writes the chapter assessment pages and consolidated reference. `--check` fails on drift without rewriting files. Validation checks filenames, chapter consistency, instructional anchors, prerequisite existence/cycles and the identifier ledger. Safety-related records require source links. Reviewed/established records require review metadata, but humans must verify the reviewer's independence and qualifications.

## Permanent identifiers

Append new IDs to `identifier-ledger.yaml` when allocating them. Never remove allocated IDs. To retire an ID, keep its record, set status to `deprecated` and append the ID to `retired_ids`. Retain its old meaning as a tombstone and document any replacement separately. The validator prevents reuse of retired IDs against the current ledger; reviewers must use Git history to detect unauthorised ledger changes. Never rename an existing competency to conceal a different requirement. Increment record versions when requirements change and explain the change in the changelog.

Retired records require a retirement explanation. Their historical source anchors are preserved against the version in Git and are not required to exist in current instruction. The generator excludes retired records from the manual; their IDs remain reserved in the ledger. Chapter 0's optional `benchmark` objects own the numerical targets and assessment conditions; assessment views, the benchmark page and the marked numerical block in Chapter 0 are generated from them. Source URLs, currency and review evidence remain in canonical records and are not rendered into the manual.

## Assessment administration

Use a declared version of the record, suitable equipment and a safe environment. Record soldier identifier, assessor, date, version, evidence and result. Results are pass, not yet demonstrated or not assessed. All criteria must be demonstrated for a pass; terminate unsafe assessments and record the reason. Provide reasonable adjustments that preserve the competency being assessed. Medical exercises use simulation, not real casualties. Assessors must be competent in the subject and must not claim professional accreditation on the basis of OMS alone.

Records are draft until independently reviewed. Numerical tolerances are provisional and require review. Never reuse an identifier.
