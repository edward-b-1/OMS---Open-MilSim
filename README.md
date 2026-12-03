# OMS – Open MilSim

An open-source, independent training handbook and competency standard for physical military simulation.

OMS aims to establish rigorous, transferable knowledge and practical competency through structured instruction, observable assessment and independent review. Adopting organisations may administer OMS assessments and record achievement against a specified version of the standard. OMS certification does not itself confer statutory authority, military accreditation or professional medical registration.

**Status: development draft.** Content is not an established standard until independently reviewed and formally adopted.

See [the handbook](docs/index.md), [roadmap](ROADMAP.md), [contribution process](CONTRIBUTING.md) and [project instructions](AGENTS.md).

Documentation: CC BY-SA 4.0. Software: MIT. British English and SI units.

Current development version: **0.3.0-dev.0** (see `VERSION`). Eight instructional chapters and 40 active draft competencies and five retired identifiers are available. The [delivery syllabus](docs/syllabus.md), [assessment administration](docs/appendices/assessment-administration.md) and [release gates](docs/appendices/release-checklist.md) define the scope and outstanding review. No stable release or professional accreditation is claimed.

## Local development

Use Python 3.12 or later and a virtual environment:

```text
python -m venv .venv
```

Activate it (`.venv\Scripts\Activate.ps1` on PowerShell or `source .venv/bin/activate` on POSIX), then run:

```text
python -m pip install -r requirements.lock.txt
python scripts/build_standards.py
python scripts/build_publications.py
python scripts/build_standards.py --check
python scripts/build_publications.py --check
python -m unittest discover -s tests -v
python -m mkdocs build --strict
python -m mkdocs serve
```

YAML records are canonical for standards and assessment. Markdown is canonical for instruction. Generated assessment views are committed and checked in CI; see [architecture decisions](docs/architecture.md) and the [registry guide](standards/README.md).

The [publication survey](docs/appendices/publications.md) contains 28 official-source entries; the [research method](docs/appendices/research-method.md) records unresolved retrieval and currency checks. The [gap analysis](docs/appendices/gap-analysis.md) distinguishes implemented draft corrections from open review work. See the [publication process](docs/appendices/publication-process.md) for the manual Pages workflow. No deployment is implied by a successful local build.

`LICENSE` applies to handbook prose, competency records and research metadata. `LICENSE-CODE` applies to scripts, tests, validation schemas and automation code. Third-party publications retain their own rights; a link or register entry does not relicense them.
