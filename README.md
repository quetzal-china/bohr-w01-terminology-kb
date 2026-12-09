# Bohr W01: Domain Bilingual Terminology Knowledge Base (`challenge-4ca18f1d`)

Pure Python stdlib closed-loop skill for building, auditing, and maintaining verifiable domain bilingual terminology libraries with verbatim quote verification, referential integrity checks, legacy `term_id` preservation, and `raw/` provenance snapshots.

## Layout
- [`skill/`](skill/) — Submission-ready pure UTF-8 text Skill package (`SKILL.md`, `SUBMISSION.md`, `GITHUB_URL.txt`, `references/AUDIT_AND_SCHEMA_RULES.md`, `scripts/*.py`)
- [`tests/test_w01.py`](tests/test_w01.py) — 9-test end-to-end (`build`/`audit`/`maintain`) & anti-hallucination regression suite
- [`tools/pack_check.py`](tools/pack_check.py) — Pure-text & stdlib preflight verifier
