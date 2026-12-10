# Audit, Maintain, Build & Schema Rules (W01 Reference)

This reference defines the exact JSON schemas, mode-specific decision rules, anti-conflation checklist, and verbatim quote rules for the **Bilingual Scientific Terminology Knowledge Base** skill.

---

## 1. Deliverable JSON Schemas (All UTF-8, `allow_nan=False`)

### 1.1 `terms.json`
```json
{
  "library_version": "1.1.0",
  "case_id": "C01",
  "domain": "材料科学",
  "subfield": "多孔材料的气体吸附与孔结构表征",
  "terms": [
    {
      "term_id": "T001",
      "zh": "比表面积",
      "en": "specific surface area",
      "subfield": "孔容与表面积",
      "definition": "单位质量多孔材料所具有的固体总表面积，常用 BET 法由低温氮气吸附等温线计算。",
      "usage_boundary": "仅指单位质量（m2/g）或单位体积的表面积，不可与总孔容混用；微孔主导材料需谨慎评估 BET 线性区适用性。",
      "aliases": ["BET surface area", "BET比表面积", "SSA"],
      "evidence_ids": ["E001", "E002"],
      "status": "collected",
      "status_reason": "已有中英文文献定义与用法原文摘录相互印证，概念边界清晰。"
    }
  ]
}
```

### 1.2 `pending.json`
Same 10-field term schema as `terms.json`, with `status: "pending"` and a concrete `status_reason` naming the missing evidence, reading limitation, or concept conflict. If there are no pending terms, emit `{"library_version": "...", "terms": []}`.

### 1.3 `sources.json`
```json
{
  "sources": [
    {
      "source_id": "S01",
      "work_id": "W01",
      "title": "Physisorption of gases, with special reference to the evaluation of surface area and pore size distribution (IUPAC Technical Report)",
      "language": "en",
      "url": "https://doi.org/10.1515/pac-2014-1117",
      "read_scope": "excerpt_only",
      "access_status": "available",
      "excerpts": [
        {
          "excerpt_id": "S01-EX01",
          "quote": "micropores: pores of internal width less than 2 nm",
          "locator": "Section 2, p. 1053"
        }
      ]
    }
  ]
}
```
- **Deduplicating same-paper entries**: Two `source_id` entries sharing the same `work_id` represent different access paths to the **same paper** (e.g., publisher DOI vs. repository mirror). Do NOT double-count them as independent literature confirmations.
- **Source cards vs `sources.json`**: `source-cards/` is the human-readable view of `sources.json`. Never double-count them.

### 1.4 `evidence.json`
```json
{
  "evidence": [
    {
      "evidence_id": "E001",
      "term_id": "T001",
      "source_id": "S01",
      "excerpt_id": "S01-EX01",
      "quote": "micropores: pores of internal width less than 2 nm",
      "locator": "Section 2, p. 1053",
      "support_type": "definition",
      "concept_note": "IUPAC 2015 technical report explicitly defines micropores by internal width < 2 nm."
    }
  ]
}
```
- `support_type` MUST be one of:
  - `term_usage`: term appears in real domain context (proves usage, NOT definition).
  - `definition`: excerpt explicitly states meaning, quantitative threshold, or operational definition.
  - `bilingual_mapping`: excerpt explicitly pairs Chinese and English expressions (or parallel bilingual abstract/terminology).

### 1.5 `changes.json`
Empty array `{"changes": []}` is valid for `build` mode. For `audit` and `maintain` modes, every modification, merge, addition, or demotion MUST be recorded:
```json
{
  "changes": [
    {
      "change_id": "CHG-001",
      "term_id": "T003",
      "action": "merge",
      "actor": "agent",
      "merged_into": "T002",
      "before": {"term_id": "T003", "zh": "介孔s", "en": "mesopores", "status": "collected"},
      "after": {"merged_into": "T002", "aliases_added": ["mesopores", "介孔s"]},
      "reason": "单复数重复词形归并至 T002（介孔 / mesopore），保留 T003 溯源去向。",
      "evidence_ids": ["E004"]
    }
  ]
}
```
Allowed `action` values: `add`, `revise`, `merge`, `demote_to_pending`, `promote_to_collected`, `annotate_source`, `deprecate`.
Human revisions (if any) MUST set `"actor": "human"`.

### 1.6 `run-log.json`
Records `case_id`, `mode`, `started_at`, `finished_at`, `model`, `tools`, `network_policy`, `network_used` (`false` when offline), `input_files`, `output_files`, `raw_snapshot_dir`, `human_revisions`, `counts`, and `limitations`.

### 1.7 `summary.md`
Human-readable Markdown summary covering: task scope & mode, collected vs. pending counts, key audit/maintenance revisions, source deduplication & reading-scope notes, and incomplete/limited items.

---

## 2. Draft Input Schema for `build_outputs.py`

`<work_dir>/draft.json` accepts:
```json
{
  "library_version": "1.1.0",
  "terms": [ /* collected terms (status="collected") */ ],
  "pending": [ /* pending terms (status="pending") */ ],
  "sources": [ /* optional override; defaults to input source_index */ ],
  "evidence": [ /* evidence list */ ],
  "changes": [ /* change records */ ],
  "run_log": {
    "model": "record actual model name/version",
    "tools": ["inspect_terminology.py", "build_outputs.py", "verify_terminology.py", "write_result.py"],
    "started_at": "ISO-8601 UTC",
    "finished_at": "ISO-8601 UTC",
    "human_revisions": [],
    "limitations": ["Offline excerpts only; full texts not distributed."]
  },
  "summary_notes": [
    "Optional bullet points appended to summary.md"
  ]
}
```

---

## 3. Mode-Specific Decision Rules

### 3.1 `build` Mode
1. **Scope fidelity**: Only collect terms inside `domain` / `subfield` / `scope`.
2. **Definition bar**. Require an original excerpt supporting the definition or operational meaning. Keyword-only evidence supports term usage. Keep only supported boundaries. Attach each definition row to the term it defines, and cite a neighbor's separate definition in its note or boundary if needed.
3. **Bilingual alignment**. Require original uses of both forms in the same sense. Separate Chinese and English sources suffice when their contexts establish the same concept. A working translation without an attested use goes to `pending` with the missing language or evidence specified.
4. **No quantity padding**: If only 5 of 6 target topics have sufficient evidence, collect 5 and put the 6th in `pending.json` with a clear reason.

### 3.2 `audit` Mode
Check every legacy entry against 7 common defects:
1. **Paraphrase-as-quote**: `quote` rewrites or summarizes the excerpt instead of quoting verbatim -> replace with verbatim substring from `sources.json`, or demote to `pending` if no supporting excerpt exists.
2. **Keyword-only-as-definition**: `support_type` labeled `definition` when the excerpt only mentions the keyword -> downgrade `support_type` to `term_usage` and demote term to `pending` if no definition excerpt exists.
3. **Missing / vague locator**: Empty locator or `"unknown"` -> restore exact locator from `sources.json` excerpt or demote.
4. **Non-academic source / old personal note**: Entry cites a note or missing source -> demote to `pending` (`status_reason`: missing academic literature source).
5. **Duplicate word forms**: Separate rows for singular/plural (`micropore` vs `micropores`) or abbreviation (`BET surface area` vs `specific surface area`) -> merge into the canonical legacy `term_id` and log `action: "merge"` with `merged_into`.
6. **Concept mismatch (`concept_mismatch`)**: Chinese and English refer to different physical quantities (e.g. `总孔容` paired with `specific surface area`, or `孔径分布` paired with `pore width`) -> fix mapping with evidence or demote to `pending` citing `concept_mismatch`.
7. **Forced concept merge**: Distinct concepts lumped into one row -> split into distinct entries (keeping legacy `term_id` for the primary concept and assigning a new ID for the split concept) and log in `changes.json`.

### 3.3 `maintain` Mode
- Record every request by ID in `changes.json` or, for no-change decisions, in the summary. Give the outcome and evidence or access limitation.
- Preserve all legacy `term_id`s (either active in `terms.json`/`pending.json` or explicitly retired via `action: "merge"` / `"deprecate"` in `changes.json`).
- Handle same-paper duplicate `source_id`s by normalizing via `work_id` and noting it in `changes.json` / `summary.md` (do not count as two independent papers).
- When full text cannot be accessed offline, record `access_failed` / `unread` / `missing` honestly; never fabricate quotes to satisfy an addition request.

---

## 4. Anti-Conflation & Substantive `usage_boundary` Checklist

Every collected term's `usage_boundary` MUST state **applicable conditions AND explicit distinction from neighboring confusable concepts** (never vague placeholders like `"待核对"` / `"通用"` / `"N/A"`):
- **孔径 / 孔宽 (`pore width` / `pore size`)** vs **孔径分布 (`pore size distribution, PSD`)** — single geometric dimension vs. statistical distribution of pore volume across widths.
- **比表面积 (`specific surface area`, BET)** vs **外表面积 (`external surface area`)** vs **总孔容 (`total pore volume`)** — total surface area per unit mass ($\mathrm{m^2/g}$, caution on BET linear range for microporous materials) vs. non-micropore external surface vs. pore volume per unit mass ($\mathrm{cm^3/g}$).
- **吸附等温线 (`adsorption isotherm`)** vs **回滞环 / 滞后环 (`hysteresis loop`)** — full equilibrium uptake-vs-relative-pressure curve vs. divergence between adsorption and desorption branches caused by capillary condensation in mesopores.
- **微孔 (`micropore`, width < 2 nm)** vs **介孔 (`mesopore`, 2–50 nm)** vs **大孔 (`macropore`, > 50 nm)** — distinct IUPAC physisorption pore-width regimes.

---

## 5. Verbatim Quote vs. Editor Paraphrase Examples

| Case | Example | Verdict |
|---|---|---|
| **PASS (Verbatim)** | Source excerpt: `"pores of internal width between 2 nm and 50 nm are termed mesopores."`<br>`quote`: `"pores of internal width between 2 nm and 50 nm are termed mesopores"` | Exact substring match (whitespace-normalized). Allowed. |
| **FAIL (Paraphrase)** | Source excerpt: `"pores of internal width between 2 nm and 50 nm are termed mesopores."`<br>`quote`: `"Mesopores are defined as pores with widths from 2 to 50 nanometers."` | Editor paraphrase, NOT verbatim. Rejected by `verify_terminology.py`. Put interpretation in `concept_note`, never in `quote`. |
| **FAIL (Fabricated)** | `quote`: `"Hysteresis loops occur in all microporous carbons."` (not in any source excerpt) | Fabricated quote. Rejected by `verify_terminology.py`. |

---

## 6. Standardized Status & Reading-Scope Labels

- `missing`: Material or full text was not provided in the input package.
- `unread`: Material exists locally but was not read within the run budget.
- `access_failed`: External link/full text could not be accessed (e.g. offline policy or paywall).
- `concept_mismatch`: Verified evidence shows the paired Chinese and English terms denote different concepts.
