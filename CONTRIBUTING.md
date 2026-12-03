# Contributing

Write in the voice of a military training manual. Address soldiers, state the required task and standard, and use established training language: commanders, orders, appointments, directing staff, exercises and after-action reviews. Keep instructions direct and specific. Preserve source terminology in publication titles and quotations, and retain technical distinctions such as casualty simulation and actual emergencies. Editorial changes must not alter a fitness target, assessment requirement or clinical instruction without an explicit, evidenced substantive change.

Keep handbook prose and generated assessments free of external citations and reference lists. Maintain source and review evidence in the canonical records and the separate research and maintenance directories. Write necessary limitations as operating instructions. The handbook navigation contains instruction, training standards and assessment material.

Open an issue for substantive proposals. Submit focused pull requests explaining scope, evidence, licensing and affected competency IDs. Authors must not self-certify independent review. Reviewers should record competence, date, evidence and unresolved objections. Medical and safety content needs qualified review. Avoid reproducing third-party text without permission. Never renumber existing competency IDs. Run python scripts/build_standards.py and mkdocs build --strict before submission.

Use `python scripts/build_standards.py --check` and `python -m unittest discover -s tests -v` to verify record integrity and committed generated output. Update the append-only identifier ledger when allocating or retiring records. State the old and new record versions for requirement changes; keep historical results interpretable. See the [assessment administration](docs/appendices/assessment-administration.md) and [release gates](maintenance/release-checklist.md).

Document source verification dates, exact editions and uncertainty. Independently reviewing prose and checking software are different tasks. Do not promote a record because its build passes or because its author added a citation.

Validate publication metadata and committed output with `python scripts/build_publications.py --check`; regenerate with `python scripts/build_publications.py`. Use `requirements.lock.txt` for the tested dependency set. Update the lock deliberately from the direct ranges in `requirements.txt`, then rerun all checks. Keep unofficial discovery leads out of fields labelled official sources.
