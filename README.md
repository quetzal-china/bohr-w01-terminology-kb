<p align="center">
  <img src="assets/hero-banner.svg" alt="Bohr W01 — Bilingual Scientific Terminology Knowledge Base Governance" width="100%" />
</p>

<h1 align="center">Bohr W01 · Bilingual Scientific Terminology Knowledge Base</h1>

<p align="center">
  <strong>Zero-dependency, pure Python stdlib closed-loop skill for building, auditing, and maintaining traceable Chinese-English scientific terminology KBs with verbatim literature quotes and zero-hallucination verification gates.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Bohrium%20W01-Best%2082.00%20%C2%B7%20Latest%2075.00-2B5E4E?style=flat-square&labelColor=141413" alt="Bohrium W01 latest score 75.00, historical best 82.00" />
  <img src="https://img.shields.io/badge/Python-3.10%2B%20Pure%20Stdlib-55524C?style=flat-square&labelColor=141413" alt="Python 3.10+ Pure Stdlib" />
  <img src="https://img.shields.io/badge/Pytest-20%2F20%20Passed-2B5E4E?style=flat-square&labelColor=141413" alt="Pytest 20/20 Passed" />
  <img src="https://img.shields.io/badge/Harbor%20Pack-50%20UTF--8%20Files-C85D3E?style=flat-square&labelColor=141413" alt="Harbor Pack Checked" />
</p>

<p align="center">
  <a href="#why-bohr-w01">Pain vs. Solution</a> ·
  <a href="#before--after">Before &amp; After</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#verified-results">Verified Results</a> ·
  <a href="#repository-layout">Layout</a>
</p>

```bash
# 1-line offline demo (pure Python 3.10+ stdlib, zero external dependencies)
python -B examples/demo.py
```

---

## Why Bohr W01?

Using an unassisted LLM to build or maintain bilingual scientific glossaries routinely produces paraphrased fake quotes, keyword lists disguised as formal definitions, `zh`–`en` physical concept mismatches (e.g., mapping `总孔容` to `specific surface area`), and silently dropped legacy IDs. **Bohr W01** pairs LLM semantic reasoning with a **100% pure Python stdlib** pre-audit, candidate extraction, and deterministic verification closed loop.

| Terminology Governance Pain Point | Naive Unassisted LLM Output | **Bohr W01 Closed-Loop Skill** |
|---|---|---|
| **Fabricated / Paraphrased Quotes** | Rewrites literature excerpts in `quote`, breaking academic traceability. | **NFKC Verbatim Quote Gate**: Every `evidence.json` quote MUST be an exact whitespace-normalized substring of `sources.json` (`100%` hit rate). |
| **Keywords Posing as Definitions** | Promotes paywalled/keyword-only entries (`关键词：回滞环`) to `collected` to pad `target_term_count`. | **Offline Honesty & Pending Routing**: Flags keyword-only quotes, honors `access_failed` / `abstract_only`, and routes under-evidenced terms to `pending.json`. |
| **Concept Mismatch & Duplicate Papers** | Conflates `总孔容` vs. `specific surface area`, or double-counts mirror sources (`S01`/`S02` sharing `work_id=W01`). | **Optional precheck**: Detects all 5 legacy defect classes, deduplicates `work_id`, and extracts verbatim bilingual candidates automatically. |
| **Over-Strict Gate False Blocking** | Naive length rules reject valid concise scientific boundaries like `<2 nm`. | **Precision Stratified Gate**: Hard-blocks placeholders (`待核对`, `TBD`), cleanly allows concise exact boundaries (`<2 nm`) & actor-free auto changes, and emits non-blocking `WARN` for missing `read_scope`. |
| **Broken Legacy Provenance & Delivery** | Silently deletes merged/retired `term_id`s and writes inconsistent output paths. | **Zero-Loss Lineage + Dual-Path Sync**: Preserves every legacy `term_id` (`before`/`after`/`merged_into`), saves `raw/` snapshots, and mirrors all 7 UTF-8 deliverables safely. |

---

## Before & After

<p align="center">
  <img src="assets/before-after.svg" alt="Before and After Bilingual Terminology KB Governance" width="100%" />
</p>

---

## Architecture

<p align="center">
  <img src="assets/architecture.svg" alt="Bohr W01 terminology tools" width="100%" />
</p>

### Build and verify a draft

Use [the Skill entrypoint](skill/SKILL.md) to decide whether each term has attested Chinese and English usage and a supported definition or operational meaning. Separate sources can support the two forms. Keep work translations pending until the missing usage is attested. Include only usage conditions the supplied material supports.

```bash
PYTHONDONTWRITEBYTECODE=1 python skill/scripts/build_outputs.py --input INPUT --draft DRAFT --output-dir OUTPUT --result-path RESULT
```

This command stages and verifies a draft, publishes the seven deliverables and raw snapshots, and then emits the completion result. A failed verification preserves the previous verified bundle. Use `inspect_terminology.py` or `precheck_candidates.py` when diagnostics would help. Existing standalone materialization, verification and result commands remain available.

The [supplemental study](skill/examples/c02-open-study/README.md) is an archive of an earlier run. Use the sources supplied with each new case.

---

## Quick Start

### Prerequisites

**Zero third-party dependencies** for the skill & roadshow demo — just **Python 3.10+**. (`pytest` is only needed to run `tests/test_w01.py`.)

### One-Command Live Roadshow Demo

Run the complete `maintain` governance showcase — source deduplication (`W01`), Step 1.5 defect detection & verbatim candidate extraction, negative gate interception (`Paraphrased Quote` & `'待核对'` placeholder → `FAIL`), precision non-false-blocking (`<2 nm` + missing `read_scope` → `PASS (WARN only)`), and dual-path Harbor export (uses an ephemeral temp dir by default; pass `--out-dir ./demo_out` to keep all exported files):

```bash
PYTHONDONTWRITEBYTECODE=1 python examples/demo.py
```

#### Real Verified Terminal Output

```text
==========================================================================================================
 BOHR W01 ROADSHOW DEMO | Bilingual Scientific Terminology KB Governance (Pure Python Stdlib)
==========================================================================================================
 Sources Audited : 4 source_ids -> 3 unique work_ids (deduped same-paper W01: S01 & S02)
 Step 1.5 Precheck: Detected 8 legacy defects across 8 classes | Extracted 7 verbatim bilingual candidates
   Defect Classes : collected_without_evidence, concept_conflation_or_mismatch, keyword_only_collected_term, keyword_only_mislabeled_as_definition, missing_locator, missing_usage_boundary, non_verbatim_or_paraphrase_quote, same_work_id_duplicate_evidence

 Governed Terminology Entries (Collected + Honest Pending):
+------+------------------+---------------------+----------------------------------------------------+-----------+-----------+
| ID   | 中文术语         | English Term        | Usage Boundary                                     | Evidence  | Status    |
+------+------------------+---------------------+----------------------------------------------------+-----------+-----------+
| T001 | 微孔             | micropore           | <2 nm                                              | E001,E007 | COLLECTED |
| T003 | 总孔容           | total pore volume   | 单位 cm3/g，区别于比表面积 (specific surface area) | E002      | COLLECTED |
| T004 | 介孔             | mesopore            | 2-50 nm (IUPAC 区分微孔 <2 nm 与大孔 >50 nm)       | E003      | COLLECTED |
| T005 | 吸附等温线       | adsorption isotherm | 完整吸附平衡曲线，区别于局部回滞环                 | E004      | COLLECTED |
| T006 | 回滞环           | hysteresis loop     | 介孔毛细凝聚区（待补全中文定义原文）               | E006,E008 | PENDING   |
| T007 | 实验室旧笔记条目 | legacy note term    | 待补充学术文献后复核                               | -         | PENDING   |
+------+------------------+---------------------+----------------------------------------------------+-----------+-----------+

 Deterministic Verification Gate Matrix:
+--------------------------------------+------------------+-------------------------------------------------+
| Scenario                             | Gate Verdict     | Observed Detail                                 |
+--------------------------------------+------------------+-------------------------------------------------+
| Paraphrased Quote Injection          | FAIL (Blocked)   | 1 error (quote fabrication/paraphrase)          |
| Placeholder Boundary ('待核对')      | FAIL (Blocked)   | 1 error (usage_boundary placeholder)            |
| Concise '<2 nm' + Missing read_scope | PASS (WARN only) | 0 errors, 1 non-blocking WARN                   |
| Final Governed KB (Dual-Path Sync)   | PASS (0 Errors)  | mirror_status=synced, legacy IDs 100% preserved |
+--------------------------------------+------------------+-------------------------------------------------+

 Exported Harbor Deliverables (7 UTF-8 Files + raw/ Snapshots + result.json):
   - terms.json         2,221 bytes  [OK]
   - pending.json       1,135 bytes  [OK]
   - sources.json       3,240 bytes  [OK]
   - evidence.json      2,692 bytes  [OK]
   - changes.json       2,340 bytes  [OK]
   - run-log.json       1,624 bytes  [OK]
   - summary.md         2,047 bytes  [OK]
   - result.json        1,775 bytes  [OK]
   - raw/                   5 snapshot files  [OK]

 Total closed-loop runtime: 324.1 ms | External deps: 0 (stdlib-only) | cv2: False
==========================================================================================================
```

### Run Test Suite & Harbor Compliance Check

```bash
PYTHONDONTWRITEBYTECODE=1 pytest -v tests/test_w01.py
PYTHONDONTWRITEBYTECODE=1 python tools/pack_check.py
```

---

## Verified Results

The leaderboard snapshot was checked on 2026-12-10 at 17:08:29 UTC+8.

| Verification Dimension | Verified Result | Details |
|---|---|---|
| **W01 latest attempt** | **`75.00`** | Submission `153801` finished 7.00 points below the best score. [Official attempt](https://play.bohrium.com/api/attempts/153801) |
| **W01 historical best and rank** | **`82.00`, `#4 / 16`** | Best score from submission `153017`. All `5/5` submissions used. [Best attempt](https://play.bohrium.com/api/attempts/153017), [official leaderboard](https://play.bohrium.com/api/leaderboard?challenge_id=challenge-4ca18f1d) |
| **Automated Test Suite (`pytest -v`)** | **`20 / 20 PASSED`** | Covers `C01 audit` / `C02 build` / `C03 maintain`, Step 1.5 across all 3 modes, C01 and C02 fault injection, frozen source quotes, evidence ownership, dual-path sync, `<2 nm` & v4 gate, `cv2=None`, and negative gates |
| **Harbor Pack Preflight (`pack_check.py`)** | **`PASS (0 issues)`** | `50` UTF-8 text files including the supplemental study and reviewed library, `SKILL.md` = `37` lines, stdlib-only |
| **C02 Fault Injection** | **Clean fixture passes** | The hand-written fixture has eight verbatim quotes. A copy with an injected paraphrase and broken link fails verification. |
| **C01 Defect Interception Ablation** | **`4 / 4 (100%)`** | Intercepted 100% of injected paraphrased quote, broken link, illegal `support_type`, and dropped legacy `term_id` errors (`cv2=None`) |

### Honest Limitations

- **Matched Agent study**. Two independent Codex sessions completed a self-prepared offline build case using the same input, model, tools and budget. Both collected six terms, left one pending and matched 17 of 17 quotations. The Skill arm took 118.577 s and seven tool calls, while the base arm took 107.134 s and five calls. This pair showed no net quality or efficiency gain. The bundle includes the frozen inputs, raw outputs, sanitized traces and scoring script. [Supplemental study](skill/examples/c02-open-study/README.md)
- **Supplemental contract check**. A separate archival check with the Skill verifier passed the Skill arm with no warnings. The base arm's run log lacked the verifier's required `network_policy` field. The frozen comparison rubric reports both arms independently of this check.
- **Reviewed terminology library**. A separate post-run review retained four terms and routed three to pending. Each edit records the original field values, revised values and supporting evidence. [Reviewed library](skill/examples/c02-open-study/curated/README.md)
- **Independent holdout**. Two matched three-arm blocks compared the basic agent, historical Skill `faa7029` and streamlined Skill `a3741b2` on a newly frozen gas-adsorption task. The candidate was faster than the historical Skill in both blocks. Its time ranking against the basic agent reversed, and the extra citations did not establish a quality gain. [Holdout inputs, measurements and verification](examples/holdout-adsorption/README.md)
- **Non-Standard Implicit Definitions**: `precheck_candidates.py` regex extractors cover bilingual parenthetical pairs, English abbreviations, and colon definitions; implicit cross-sentence definitions still rely on review of the actual source context.
- **Offline Paywall Honesty**: Under `offline_materials_only`, terms backed solely by `access_failed` or keyword-only abstracts remain honestly queued in `pending.json` until full-text excerpts are supplied.

---

## Repository Layout

Strict separation keeps [`skill/`](skill/) 100% pure UTF-8 Harbor-compliant, `stdlib-only`, and byte-identical to our verified submission, while visual assets and runnable demos live cleanly outside `skill/`:

```text
bohr-w01-terminology-kb/
├── skill/                                  # [Harbor Submission Bundle — 9 pure UTF-8 stdlib files, untouched]
│   ├── SKILL.md                            # Case workflow and evidence decisions (37 lines)
│   ├── SUBMISSION.md                       # Bohrium submission report (好任务 / 好作品 / 好效果)
│   ├── GITHUB_URL.txt                      # Canonical repository URL
│   ├── references/
│   │   └── AUDIT_AND_SCHEMA_RULES.md       # Deliverable JSON schemas, mode rules & anti-conflation guide
│   └── scripts/
│       ├── inspect_terminology.py          # Optional inventory, work_id dedup & anomaly scan
│       ├── precheck_candidates.py          # Optional audit diagnostics, verbatim extractor & change skeleton
│       ├── build_outputs.py                # Verified delivery and legacy materialization
│       ├── verify_terminology.py           # Standalone deterministic verification
│       └── write_result.py                 # Standalone result.json writer
├── examples/
│   └── demo.py                    # One-command live CLI roadshow showcase (pure Python stdlib)
├── assets/
│   ├── hero-banner.svg                     # Hero banner illustration
│   ├── before-after.svg                    # Before/After terminology governance comparison diagram
│   └── architecture.svg                    # 5-step pure-stdlib governance architecture diagram
├── tests/
│   └── test_w01.py                         # 20-test end-to-end, ablation & negative-gate regression suite
└── tools/
    └── pack_check.py                       # Harbor UTF-8 / AST stdlib-only / secret-scan preflight checker
```
