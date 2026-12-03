# Architecture decisions

**Draft development decisions, 3 December 2026.**

## 001 – Sources and generated views

Markdown owns instructional prose. YAML competency records own learning outcomes, conditions and assessment criteria. The standards generator renders a consolidated reference and one assessment page per chapter. Generated files are committed for ordinary GitHub readers; CI checks for drift. Records point to specific instructional sections. This keeps assessment requirements out of independently maintained chapter text.

Chapter 0 additionally contains a marked generated benchmark block. Its numerical targets and conduct instructions come from the competency records, as do the separate benchmark page and assessment views. Edit the prose outside the markers; regenerate after changing any benchmark. Retired records are excluded from manual pages while their original definitions remain reserved tombstones.

## 002 – Identifier lifecycle and review

An append-only identifier ledger reserves every allocated ID. Retirement is explicit and irreversible; retired records remain as tombstones. Validation rejects missing records, filename/ID mismatch, retired ID reuse, broken prerequisites and unsupported review promotion. Git history and independent review remain necessary to protect the ledger itself. Record versions describe changes independently of handbook versions.

## 003 – Minimal publication pipeline

Use Python, PyYAML, JSON Schema and MkDocs Material. Generate Markdown without a custom documentation plugin. Validate on pull requests and pushes. Provide a manually triggered Pages workflow so deployment is an explicit operation. Hosting and successful remote CI are separate from local validation; do not claim either without observing them. PDF production is deferred until a reviewed content baseline exists.

## 004 – Evidence and deferred research

Civilian safety and regulatory evidence can be consulted while drafting. Comprehensive military-publication discovery follows the first substantive manuscript and assessment set. Record source metadata, verification limits and gaps in a canonical YAML register; generate its maintenance view in `research/`. Keep external citations, bibliographies and source commentary out of the instructional manual. Preserve provenance and review evidence in canonical records and research files. Do not copy manuals or assume public access grants reuse rights.
