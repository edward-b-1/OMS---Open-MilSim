# Persistent project instructions

OMS is an independent recreational physical MilSim handbook. Use British English, SI units, stable chapter numbering 0–7 and semantic versioning. Documentation is CC BY-SA 4.0; software is MIT. Preserve permanent competency identifiers; never reuse retired IDs. YAML competency records are canonical for requirements and assessment; Markdown is canonical for instructional prose. Generate consolidated assessment material from records rather than duplicating it.

All new material is draft until independently reviewed. Medical and safety-critical material requires authoritative evidence and suitably qualified review. Distinguish recreational simulation from real-world combat instruction. Respect site rules, consent, law and public safety.

## Required sequence
Infrastructure; syllabus; substantive handbook; assessments; publication research; gap analysis; stable release. Do not undertake comprehensive military publication research before the initial handbook and assessments are written. Afterwards prioritise current British, recent British, current US, recent US military publications, then other authoritative sources. Prefer official sources. Record title, identifier, issuer, edition/revision, date, current/superseded status, official URL, accessibility, copyright/licence, relevant sections, review status and gaps. Public access is not permission to reproduce. Compare recreational, educational and safety content only.

Inspect current repository before editing. Validate builds and records, use meaningful commits and report failures. Do not mark unreviewed content established.

## Current development state

The expanded manuscript and 40-record assessment baseline is commit `3d2d9bb`. The initial post-manuscript survey is in `research/publication-register.yaml`; comprehensive discovery and detailed comparison remain open. Continue from `docs/appendices/research-method.md` and `gap-analysis.md` rather than repeating the scaffold or assuming the survey is exhaustive. Preserve uncertainty and superseded editions. British originals not yet retrieved and failed US links remain explicit research tasks.

Run `python scripts/build_standards.py --check`, `python scripts/build_publications.py --check`, `python -m unittest discover -s tests -v` and `python -m mkdocs build --strict`. Regenerate the corresponding views after canonical edits. Keep the identifier ledger append-only and retain retired records as tombstones. A successful schema check cannot verify reviewer independence or clinical qualifications.

Chapter 0 has been replaced at the user's direction with British infantry fitness benchmarks. OMS-00-FIT-001–005 are permanently retired; current records start at 006. Use the live Infantry Soldier entry requirements and the explicitly version-limited public GCC RFT(S) benchmark, not generic wellness thresholds. Do not claim the introductory poster establishes the complete current Army protocol; the October 2026 MOD answer confirms RFT(S) is under review. Preserve the distinction between entry, trained-soldier benchmarks and SCA conditioning feedback.
