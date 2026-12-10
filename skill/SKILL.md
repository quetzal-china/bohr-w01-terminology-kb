---
name: bilingual-terminology-kb
description: Build, audit, and maintain traceable Chinese-English scientific terminology libraries with verbatim literature quotes, strict schema verification, and full change provenance.
---

# Bilingual Scientific Terminology Knowledge Base (W01)

Build, audit, and maintain reliable Chinese-English scientific terminology tables (`build` | `audit` | `maintain`) with zero fabricated quotes, strict referential integrity, and full provenance. Uses **Python standard library only** (zero external dependencies; never import `cv2`).

## Step 0: Mandatory Context Discovery (Read First)

Before writing any artifact or running scripts, read all available run-context files:
1. `/input/case.json` (if present) — inspect `output_contract`, case metadata, and exact output paths.
2. `/input/task.md` (if present) — check task constraints and scoring rules.
3. Case `input.json` (e.g. `cases/C01/input.json`) — record:
   - `mode` (`build` | `audit` | `maintain`), `case_id`, `domain`, `subfield`, `scope`
   - `target_term_count`, `quantity_policy`, `network_policy` (e.g. `offline_materials_only`)
   - Relative paths (resolved against `input.json`'s parent directory): `source_index`, `existing_library`, `evidence_file`, `change_requests`, `output_directory`
4. `environment/resources.yaml` (if present) — confirm allowed local resources and offline constraints.

**Non-negotiable Rules:**
- **Offline honesty**: When `network_policy` is `offline_materials_only` (or `run_profile.network == false`), NEVER access the network or claim online search was performed.
- **No padding / no fabrication**: `target_term_count` is a scope control, NOT a quota to pad. Unverified, under-evidenced, or disputed terms MUST go to `pending.json` with a concrete `status_reason`.
- **Verbatim quotes only**: Every `evidence.json` `quote` MUST be an exact substring (whitespace-normalized) of the corresponding `sources.json` `excerpts[].quote`. NEVER put editor paraphrases into `quote`.
- **Reading-scope honesty**: Every `sources.json` entry MUST declare its actual `read_scope` (`abstract_only`, `excerpt_only`, `full_text`, `keywords_only`, `missing`, `unread`, `access_failed`); NEVER claim full-text verification from keywords/abstracts. Use `concept_mismatch` for confirmed non-equivalent concepts. Do NOT double-count `source-cards/` and `sources.json` (they are reading vs. structured views of the same source).
- **Substantive usage boundaries**: Every collected term's `usage_boundary` MUST state both **applicable conditions** and **distinction from neighboring confusable concepts** (e.g. micropore/mesopore/macropore thresholds, BET specific surface area vs. external surface area / total pore volume, adsorption isotherm vs. hysteresis loop) — never vague placeholders.
- **Full change provenance**: Every `changes.json` item MUST include `change_id`, `action`, `term_id`, `before`, `after`, and `reason` (plus `merged_into` on `merge`, `evidence_ids` when applicable, and `actor: "human"` for human revisions).
- **Dual-path safe delivery**: Never overwrite input `materials/`. When `--output-dir` (e.g. `/app/output`) differs from `input.json["output_directory"]` (e.g. `outputs/C01`), `build_outputs.py` automatically mirrors all 7 deliverables + `raw/` to both locations when writable.

---

## 5-Step Closed-Loop Execution Workflow

Always set `PYTHONDONTWRITEBYTECODE=1` when running scripts. Refer to [AUDIT_AND_SCHEMA_RULES.md](references/AUDIT_AND_SCHEMA_RULES.md) for full schemas, anti-conflation rules, and edge-case examples.

### Step 1: Baseline Diagnosis (`inspect_terminology.py`)

Run `scripts/inspect_terminology.py` on the case `input.json` to get a compact, deterministic plain-text baseline report:

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/inspect_terminology.py \
  --input <path/to/input.json> \
  --report-json <work_dir>/baseline_report.json
```

Inspect the printed summary:
- Mode, domain/subfield/scope, `target_term_count`, `network_policy`
- Count of unique `work_id` vs `source_id` (detects duplicate entries for the same paper) and total `excerpts`
- In `audit`/`maintain`: legacy `term_id` list, pre-detected anomalies (missing/paraphrased quotes, broken `evidence_id` links, duplicate forms, missing locators, keyword-only definitions, non-academic sources)
- In `maintain`: enumerated `change_requests` checklist

### Step 1.5: Deterministic Pre-Audit & Verbatim Candidate Extraction (`precheck_candidates.py`)

Run `scripts/precheck_candidates.py` immediately after Step 1 to compress reasoning turns and eliminate quote-copying errors:

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/precheck_candidates.py \
  --input <path/to/input.json> \
  --out-json <work_dir>/precheck.json
```

Mode-specific deterministic output in `precheck.json`:
- **`audit`**: pinpoints every defect line-by-line (non-verbatim/paraphrased `quote`, keyword-only mislabeled as `definition` or `collected`, same-`work_id` pseudo-independent evidence, missing `usage_boundary`/`aliases`/`locator` or illegal `support_type`, suspicious concept conflation / zh-en `concept_mismatch`).
- **`build`**: scans `sources.json` for bilingual pairs, abbreviations and definition patterns, with verbatim quotes and locators. Treat these matches as leads and check all requested concepts against the supplied excerpts.
- **`maintain`**: combines legacy pre-audit with a `changes_skeleton` covering every `change_requests` item, pre-filling `before` and preserving all legacy `term_id`s and `merged_into` destinations.

### Step 2: Mode-Specific Deterministic + Reasoning Processing

Produce a structured candidate draft JSON (`<work_dir>/draft.json`) following the draft schema in [AUDIT_AND_SCHEMA_RULES.md](references/AUDIT_AND_SCHEMA_RULES.md):

- **Mode `build` (New Table from Sources)**:
  1. Read every excerpt in `sources.json` (and `brief.json` / `source-cards/` if present) within declared `scope`.
  2. Extract candidate terms: canonical `zh`, `en`, `subfield`, concise `definition`, explicit `usage_boundary`, and `aliases` (merge singular/plural, abbreviations, and true synonyms ONLY; never merge distinct concepts like pore size vs. pore size distribution or surface area vs. pore volume).
  3. Distinguish `term_usage` (keyword mention) from `definition` (explicit conceptual definition) and `bilingual_mapping` (cross-lingual alignment).
  4. Route terms with missing definitions, conflicting zh-en mappings, or insufficient source support to `pending` (`status="pending"`) with an explicit `status_reason`.

- **Mode `audit` (Audit Legacy Library)**:
  1. Check every row in `existing_library` against `existing_evidence` and `sources.json`.
  2. Flag and fix: fabricated/paraphrased `quote`, keyword-only masquerading as `definition`, forced concept merges, `concept_mismatch` between `zh` and `en`, missing `locator`, duplicate word forms, and non-academic notes lacking literature evidence.
  3. Preserve legacy `term_id` wherever possible. Record every revision, demotion to `pending`, or merge in `changes` with full `before`, `after`, `action`, `reason`, and `evidence_ids`.

- **Mode `maintain` (Execute Change Requests)**:
  1. Start from `existing_library` and `existing_evidence`. For each request, record its ID, outcome and evidence or access limitation in `changes.json` or `summary.md`. Include no-change decisions, such as an already-correct boundary or a repeated entry point for the same `work_id`.
  2. Preserve legacy `term_id`. For merges, record the retired ID's fate (`merged_into`) in `changes`; NEVER silently delete any legacy `term_id`.
  3. If full text is unavailable, document `access_failed` / `unread` / `missing` honestly and route unverified additions to `pending`.

### Step 3: Materialize Standard Deliverables (`build_outputs.py`)

Write the complete UTF-8 deliverable set and automatic `raw/` snapshots from `<work_dir>/draft.json`:

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/build_outputs.py \
  --input <path/to/input.json> \
  --draft <work_dir>/draft.json \
  --output-dir <output_dir>
```

Generates all 7 required files (`terms.json`, `pending.json`, `sources.json`, `evidence.json`, `changes.json`, `run-log.json`, `summary.md`) plus `<output_dir>/raw/` raw snapshots, and automatically mirrors them to `input.json["output_directory"]` when it is a safe relative path distinct from `--output-dir` (gracefully skipping if read-only). Empty `pending` or `changes` are always emitted as valid empty-array JSON files.

### Step 4: Deterministic Self-Check Gate (`verify_terminology.py`)

Run the zero-dependency verification gate BEFORE finalizing:

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/verify_terminology.py \
  --input <path/to/input.json> \
  --output-dir <output_dir>
```

The gate enforces (exit code `0` = PASS, non-zero = FAIL):
1. All 7 required files exist, are valid UTF-8, and parse cleanly without `NaN`/`Infinity`.
2. Every term in `terms.json` (`status="collected"`) and `pending.json` (`status="pending"`) has all 10 required fields (`term_id`, `zh`, `en`, `subfield`, `definition`, `usage_boundary`, `aliases`, `evidence_ids`, `status`, `status_reason`), non-placeholder `usage_boundary` on collected terms (concise scientific boundaries like `<2 nm` are allowed), and no duplicate `term_id`.
3. **Verbatim quote check**: every evidence quote matches its referenced output excerpt. For a known excerpt supplied in the offline input, the quote must also match that original. Missing reading scope or an excerpt ID absent from the original index emits a warning.
4. **Referential integrity**: each evidence ID belongs to the citing term or a documented merge into it. Use a separate evidence row to support a different term with the same excerpt.
5. **Legacy provenance (`audit`/`maintain`)**: every legacy `term_id` is preserved in `terms.json`/`pending.json` or explicitly tracked in `changes.json` with `before`/`after` (and `merged_into` for merges; `actor` is optional for automated edits and `actor="human"` for manual edits).
6. **Run provenance**: `raw/` snapshot directory and `run-log.json` (honoring `network_policy`) exist and pass.

If FAIL, fix the exact violations reported by `verify_terminology.py`, re-run Steps 3–4 until PASS.

### Step 5: Emit Contract Result (`write_result.py`)

Write `/app/output/result.json` (or target path from `/input/case.json`) with `allow_nan=False` and verify all referenced files exist and are non-empty:

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/write_result.py \
  --input <path/to/input.json> \
  --output-dir <output_dir> \
  --case-json /input/case.json \
  --result-path /app/output/result.json
```
