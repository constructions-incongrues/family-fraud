# ADR Review Manifest

## ADR Review Completed

- Date: 2026-11-29
- Reviewer: Claude (agent), for Tristan Rivoallan
- Change: curation-des-banques

## In-Force ADR Context Reviewed

- docs/adr/ADR-0001-question-banks.md - bank format and checks, unchanged by this change
- docs/adr/ADR-0003-python-mini-assembler.md - not concerned (superseded ADR-0002 not in force)
- docs/adr/engineering/ADR-0015-secrets.md - rules out a pipeline job calling a model
- docs/adr/engineering/ADR-0016-changes.md - this change follows OpenSpec with ADRs
- docs/adr/engineering/ADR-0017-agent-tooling.md - where the skill lives; its rule 3 read as covering third-party skills
- docs/adr/engineering/ADR-0022-review-and-merge.md - the agent never approves; the review blocks through line comments instead
- docs/adr/engineering/ADR-0023-license.md - code licence stays MIT
- docs/adr/engineering/ADR-0026-agent-identity.md - comments are posted under the maintainer's account

## Repository-Level ADRs Created

- docs/adr/ADR-0004-question-bank-licence.md - banks/ under CC BY-SA 4.0, code under MIT
- docs/adr/ADR-0005-bank-review-by-written-criteria.md - numbered criteria in banks/GUIDE.md; blocking findings as line comments; resolved threads required on main

## Notes

Both ADRs are `proposed` until the change is applied; they become `accepted` in the pull request that applies it.
