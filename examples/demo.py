#!/usr/bin/env python3
"""One-command live roadshow CLI demo for Bohr W01 (Bilingual Scientific Terminology KB).

Pure Python standard library ONLY (zero third-party packages, zero `cv2`).
Demonstrates the complete 5-step closed loop using W01's actual `skill/scripts/` modules:
  1. Synthetic offline bilingual scientific corpus (4 sources, 3 unique `work_id`,
     same-paper mirror S01/S02 -> W01, paywalled S04 -> `access_failed`) + defective legacy KB
  2. Step 1 (`inspect_terminology.py`) & Step 1.5 (`precheck_candidates.py`):
     Detects all 5 legacy defect classes + extracts verbatim bilingual candidates + change skeleton
  3. Deterministic Anti-Hallucination & Precision Gate Demonstration (`verify_terminology.py`):
     - Paraphrased / fabricated quote -> FAIL blocked
     - Placeholder `usage_boundary` ("待核对") -> FAIL blocked
     - Concise scientific boundary (`<2 nm`), actor-free automated change, & missing `read_scope`
       -> PASS with non-blocking WARN (zero false blocking!)
  4. Full Governed `maintain` Pipeline (`build_outputs.py` -> `verify_terminology.py` -> `write_result.py`):
     Resolves `concept_mismatch`, merges duplicate plural (`T002 -> T001`), routes `access_failed`
     & sourceless legacy note honestly to `pending.json`, emits all 7 UTF-8 deliverables + `raw/` + `result.json`

Usage:
    PYTHONDONTWRITEBYTECODE=1 python examples/roadshow_demo.py
    PYTHONDONTWRITEBYTECODE=1 python examples/roadshow_demo.py --out-dir ./demo_out
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import time
import unicodedata
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skill" / "scripts"


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _load_script(name: str):
    path = SCRIPTS_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"w01_demo_{name}", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load W01 script: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _display_width(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)


def _pad_cell(text: str, width: int) -> str:
    pad = max(0, width - _display_width(text))
    return text + (" " * pad)


def _fmt_table(headers: list[str], rows: list[list[str]]) -> str:
    widths = [_display_width(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], _display_width(cell))
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    hdr = "| " + " | ".join(_pad_cell(h, widths[i]) for i, h in enumerate(headers)) + " |"
    lines = [sep, hdr, sep]
    for row in rows:
        lines.append("| " + " | ".join(_pad_cell(row[i], widths[i]) for i in range(len(headers))) + " |")
    lines.append(sep)
    return "\n".join(lines)


def _create_synthetic_case(case_dir: Path) -> Path:
    mat = case_dir / "materials"

    sources = {
        "sources": [
            {
                "source_id": "S01",
                "work_id": "W01",
                "title": "Physisorption of gases, with special reference to surface area and pore size distribution (IUPAC)",
                "language": "en",
                "url": "https://doi.org/10.1515/pac-2014-1117",
                "read_scope": "excerpt_only",
                "access_status": "available",
                "excerpts": [
                    {
                        "excerpt_id": "S01-EX01",
                        "quote": "micropores: pores of internal width less than 2 nm; mesopores: pores of internal width between 2 nm and 50 nm.",
                        "locator": "Section 2, p. 1053",
                    },
                    {
                        "excerpt_id": "S01-EX02",
                        "quote": "The BET method continues to be the most widely used procedure for evaluating the specific surface area of porous materials.",
                        "locator": "Section 4.1, p. 1058",
                    },
                    {
                        "excerpt_id": "S01-EX03",
                        "quote": "Adsorption hysteresis is associated with capillary condensation in mesopore structures.",
                        "locator": "Section 3.2, p. 1056",
                    },
                ],
            },
            {
                "source_id": "S02",
                "work_id": "W01",  # Same work_id as S01 (mirror entry — must NOT double-count!)
                "title": "IUPAC Technical Report (Institutional Repository Mirror)",
                "language": "en",
                "url": "https://repo.example.org/pac-2014-1117",
                "read_scope": "excerpt_only",
                "access_status": "available",
                "excerpts": [
                    {
                        "excerpt_id": "S02-EX01",
                        "quote": "pore size distribution (PSD) describes the distribution of pore volume with respect to pore width.",
                        "locator": "Section 5, p. 1063",
                    }
                ],
            },
            {
                "source_id": "S03",
                "work_id": "W02",
                "title": "多孔碳材料低温氮气吸附表征方法综述",
                "language": "zh",
                "url": "https://cnki.example.org/porous-carbon-n2",
                "read_scope": "excerpt_only",
                "access_status": "available",
                "excerpts": [
                    {
                        "excerpt_id": "S03-EX01",
                        "quote": "微孔（micropore）指孔宽小于 2 nm 的孔道，介孔（mesopore）指孔宽介于 2 nm 与 50 nm 之间的孔道。",
                        "locator": "第2节, 第14页",
                    },
                    {
                        "excerpt_id": "S03-EX02",
                        "quote": "总孔容（total pore volume）通常由相对压力接近饱和蒸气压（如 p/p0 = 0.99）处的液氮吸附量换算得到。",
                        "locator": "第3.2节, 第16页",
                    },
                    {
                        "excerpt_id": "S03-EX03",
                        "quote": "吸附等温线（adsorption isotherm）记录恒温条件下气体吸附量随相对压力 p/p0 的变化曲线。",
                        "locator": "第3.1节, 第15页",
                    },
                ],
            },
            {
                "source_id": "S04",
                "work_id": "W03",
                "title": "毛细凝聚与回滞环分类（全文受限）",
                "language": "zh",
                "url": "https://paywall.example.org/hysteresis",
                "read_scope": "abstract_only",
                "access_status": "access_failed",
                "excerpts": [
                    {
                        "excerpt_id": "S04-EX01",
                        "quote": "关键词：回滞环；介孔材料；脱附分支。",
                        "locator": "摘要与关键词, 第1页",
                    }
                ],
            },
        ]
    }

    legacy_library = {
        "library_version": "0.9.0",
        "terms": [
            {
                "term_id": "T001",
                "zh": "微孔",
                "en": "micropore",
                "subfield": "孔尺度与孔径分布",
                "definition": "孔宽小于 2 nm 的孔道。",
                "usage_boundary": "<2 nm",
                "aliases": [],
                "evidence_ids": ["E001", "E005"],  # S01 + S02 share W01!
                "status": "collected",
                "status_reason": "旧表已有。",
            },
            {
                "term_id": "T002",
                "zh": "微孔（复数重复项）",
                "en": "micropores",
                "subfield": "孔尺度与孔径分布",
                "definition": "同微孔。",
                "usage_boundary": "重复词形。",
                "aliases": [],
                "evidence_ids": ["E001"],
                "status": "collected",
                "status_reason": "旧表重复录入。",
            },
            {
                "term_id": "T003",
                "zh": "总孔容",
                "en": "specific surface area",  # Concept mismatch!
                "subfield": "孔容与表面积",
                "definition": "错误配对示例。",
                "usage_boundary": "待核对",  # Placeholder!
                "aliases": [],
                "evidence_ids": ["E002"],
                "status": "collected",
                "status_reason": "旧表中英错配。",
            },
            {
                "term_id": "T004",
                "zh": "介孔",
                "en": "mesopore",
                "subfield": "孔尺度与孔径分布",
                "definition": "孔宽 2-50 nm 的孔道。",
                "usage_boundary": "",  # Missing usage_boundary!
                "aliases": [],
                "evidence_ids": ["E003"],
                "status": "collected",
                "status_reason": "旧表已有。",
            },
            {
                "term_id": "T005",
                "zh": "吸附等温线",
                "en": "adsorption isotherm",
                "subfield": "吸附表征曲线",
                "definition": "恒温吸附量随相对压力变化曲线。",
                "usage_boundary": "物理吸附测试。",
                "aliases": [],
                "evidence_ids": ["E004"],
                "status": "collected",
                "status_reason": "旧表已有。",
            },
            {
                "term_id": "T006",
                "zh": "回滞环",
                "en": "hysteresis loop",
                "subfield": "吸附表征曲线",
                "definition": "仅关键词误标定义。",
                "usage_boundary": "介孔毛细凝聚。",
                "aliases": [],
                "evidence_ids": ["E006"],
                "status": "collected",
                "status_reason": "关键词误作定义。",
            },
            {
                "term_id": "T007",
                "zh": "实验室旧笔记条目",
                "en": "legacy note term",
                "subfield": "吸附表征曲线",
                "definition": "无学术来源的旧笔记。",
                "usage_boundary": "待补证",
                "aliases": [],
                "evidence_ids": [],
                "status": "collected",
                "status_reason": "缺少学术来源。",
            },
        ],
    }

    legacy_evidence = {
        "evidence": [
            {
                "evidence_id": "E001",
                "term_id": "T001",
                "source_id": "S01",
                "excerpt_id": "S01-EX01",
                "quote": "micropores: pores of internal width less than 2 nm",
                "locator": "Section 2, p. 1053",
                "support_type": "definition",
                "concept_note": "IUPAC micropore definition",
            },
            {
                "evidence_id": "E002",
                "term_id": "T003",
                "source_id": "S01",
                "excerpt_id": "S01-EX02",
                "quote": "Paraphrased summary that does not exist in S01!",
                "locator": "unknown",
                "support_type": "definition",
                "concept_note": "Paraphrased quote + missing locator",
            },
            {
                "evidence_id": "E003",
                "term_id": "T004",
                "source_id": "S03",
                "excerpt_id": "S03-EX01",
                "quote": "介孔（mesopore）指孔宽介于 2 nm 与 50 nm 之间的孔道",
                "locator": "第2节, 第14页",
                "support_type": "definition",
                "concept_note": "Chinese bilingual mesopore definition",
            },
            {
                "evidence_id": "E004",
                "term_id": "T005",
                "source_id": "S03",
                "excerpt_id": "S03-EX03",
                "quote": "吸附等温线（adsorption isotherm）记录恒温条件下气体吸附量随相对压力 p/p0 的变化曲线",
                "locator": "第3.1节, 第15页",
                "support_type": "definition",
                "concept_note": "Isotherm definition",
            },
            {
                "evidence_id": "E005",
                "term_id": "T001",
                "source_id": "S02",
                "excerpt_id": "S02-EX01",
                "quote": "pore size distribution (PSD) describes the distribution of pore volume with respect to pore width",
                "locator": "Section 5, p. 1063",
                "support_type": "definition",
                "concept_note": "Mirror source sharing work_id W01",
            },
            {
                "evidence_id": "E006",
                "term_id": "T006",
                "source_id": "S04",
                "excerpt_id": "S04-EX01",
                "quote": "关键词：回滞环；介孔材料；脱附分支",
                "locator": "摘要与关键词, 第1页",
                "support_type": "definition",  # Keyword-only mislabeled as definition!
                "concept_note": "Keyword list falsely marked as definition",
            },
        ]
    }

    change_requests = {
        "change_requests": [
            {"request_id": "CR-01", "action": "merge", "description": "合并微孔重复词形 T002 -> T001"},
            {"request_id": "CR-02", "action": "revise", "description": "修正 T003 总孔容中英错配并替换为原文短引文"},
            {"request_id": "CR-03", "action": "revise", "description": "补齐 T004 介孔边界 2-50 nm，保留 T001 简短精确边界 <2 nm"},
            {"request_id": "CR-04", "action": "demote_to_pending", "description": "T006 仅见关键词且 S04 access_failed，降级入 pending"},
            {"request_id": "CR-05", "action": "demote_to_pending", "description": "T007 无学术文献来源，降级入 pending"},
        ]
    }

    _write_json(mat / "sources.json", sources)
    _write_json(mat / "existing-library.json", legacy_library)
    _write_json(mat / "existing-evidence.json", legacy_evidence)
    _write_json(mat / "change-requests.json", change_requests)

    input_path = case_dir / "input.json"
    _write_json(
        input_path,
        {
            "schema_version": "writing25-input@1.0",
            "case_id": "W01-ROADSHOW",
            "title": "多孔材料气体吸附与孔结构表征中英术语治理",
            "mode": "maintain",
            "domain": "材料科学",
            "subfield": "多孔材料的气体吸附与孔结构表征",
            "scope": ["孔尺度与孔径分布", "孔容与表面积", "吸附表征曲线"],
            "target_term_count": 6,
            "network_policy": "offline_materials_only",
            "source_index": "materials/sources.json",
            "existing_library": "materials/existing-library.json",
            "evidence_file": "materials/existing-evidence.json",
            "change_requests": "materials/change-requests.json",
            "output_directory": "outputs/W01-ROADSHOW",
        },
    )
    return input_path


def _make_governed_draft() -> dict[str, Any]:
    """Governed clean draft showcasing `<2 nm` concise boundary, conflict fix, merge, & honest pending."""
    return {
        "library_version": "1.2.0",
        "terms": [
            {
                "term_id": "T001",
                "zh": "微孔",
                "en": "micropore",
                "subfield": "孔尺度与孔径分布",
                "definition": "内部孔宽小于 2 nm 的孔道。",
                "usage_boundary": "<2 nm",  # Concise exact boundary — allowed without false blocking!
                "aliases": ["micropores"],
                "evidence_ids": ["E001", "E007"],
                "status": "collected",
                "status_reason": "IUPAC 与中文综述原文互证，已合并重复复数词形 T002。",
            },
            {
                "term_id": "T003",
                "zh": "总孔容",
                "en": "total pore volume",
                "subfield": "孔容与表面积",
                "definition": "接近饱和蒸气压（p/p0=0.99）处由液氮吸附量换算的总孔体积。",
                "usage_boundary": "单位 cm3/g，区别于比表面积 (specific surface area)",
                "aliases": ["Vt"],
                "evidence_ids": ["E002"],
                "status": "collected",
                "status_reason": "修正 concept_mismatch（原误配 specific surface area）并替换原文短引文。",
            },
            {
                "term_id": "T004",
                "zh": "介孔",
                "en": "mesopore",
                "subfield": "孔尺度与孔径分布",
                "definition": "内部孔宽介于 2 nm 与 50 nm 之间的孔道。",
                "usage_boundary": "2-50 nm (IUPAC 区分微孔 <2 nm 与大孔 >50 nm)",
                "aliases": ["mesopores"],
                "evidence_ids": ["E003"],
                "status": "collected",
                "status_reason": "中英文文献孔宽边界一致。",
            },
            {
                "term_id": "T005",
                "zh": "吸附等温线",
                "en": "adsorption isotherm",
                "subfield": "吸附表征曲线",
                "definition": "恒温下气体吸附量随相对压力 p/p0 变化的平衡曲线。",
                "usage_boundary": "完整吸附平衡曲线，区别于局部回滞环",
                "aliases": [],
                "evidence_ids": ["E004"],
                "status": "collected",
                "status_reason": "中文综述给出明确中英对照定义。",
            },
        ],
        "pending": [
            {
                "term_id": "T006",
                "zh": "回滞环",
                "en": "hysteresis loop",
                "subfield": "吸附表征曲线",
                "definition": "吸附与脱附分支分离形成的滞后回路（中文全文受限）。",
                "usage_boundary": "介孔毛细凝聚区（待补全中文定义原文）",
                "aliases": ["adsorption hysteresis"],
                "evidence_ids": ["E006", "E008"],
                "status": "pending",
                "status_reason": "access_failed: S04 仅读到关键词（term_usage），禁止冒充 definition。",
            },
            {
                "term_id": "T007",
                "zh": "实验室旧笔记条目",
                "en": "legacy note term",
                "subfield": "吸附表征曲线",
                "definition": "无学术文献定义的旧笔记遗留条目。",
                "usage_boundary": "待补充学术文献后复核",
                "aliases": [],
                "evidence_ids": [],
                "status": "pending",
                "status_reason": "missing: 缺少可回查学术来源，降级转入 pending.json。",
            },
        ],
        "evidence": [
            {
                "evidence_id": "E001",
                "term_id": "T001",
                "source_id": "S01",
                "excerpt_id": "S01-EX01",
                "quote": "micropores: pores of internal width less than 2 nm",
                "locator": "Section 2, p. 1053",
                "support_type": "definition",
                "concept_note": "IUPAC micropore width threshold (<2 nm).",
            },
            {
                "evidence_id": "E007",
                "term_id": "T001",
                "source_id": "S03",
                "excerpt_id": "S03-EX01",
                "quote": "微孔（micropore）指孔宽小于 2 nm 的孔道",
                "locator": "第2节, 第14页",
                "support_type": "bilingual_mapping",
                "concept_note": "Chinese-English alignment for micropore.",
            },
            {
                "evidence_id": "E002",
                "term_id": "T003",
                "source_id": "S03",
                "excerpt_id": "S03-EX02",
                "quote": "总孔容（total pore volume）通常由相对压力接近饱和蒸气压（如 p/p0 = 0.99）处的液氮吸附量换算得到",
                "locator": "第3.2节, 第16页",
                "support_type": "definition",
                "concept_note": "Fixes concept_mismatch from legacy specific surface area.",
            },
            {
                "evidence_id": "E003",
                "term_id": "T004",
                "source_id": "S03",
                "excerpt_id": "S03-EX01",
                "quote": "介孔（mesopore）指孔宽介于 2 nm 与 50 nm 之间的孔道",
                "locator": "第2节, 第14页",
                "support_type": "definition",
                "concept_note": "IUPAC mesopore range 2-50 nm.",
            },
            {
                "evidence_id": "E004",
                "term_id": "T005",
                "source_id": "S03",
                "excerpt_id": "S03-EX03",
                "quote": "吸附等温线（adsorption isotherm）记录恒温条件下气体吸附量随相对压力 p/p0 的变化曲线",
                "locator": "第3.1节, 第15页",
                "support_type": "definition",
                "concept_note": "Adsorption isotherm definition.",
            },
            {
                "evidence_id": "E006",
                "term_id": "T006",
                "source_id": "S04",
                "excerpt_id": "S04-EX01",
                "quote": "关键词：回滞环；介孔材料；脱附分支",
                "locator": "摘要与关键词, 第1页",
                "support_type": "term_usage",
                "concept_note": "Downgraded from definition to term_usage; S04 access_failed.",
            },
            {
                "evidence_id": "E008",
                "term_id": "T006",
                "source_id": "S01",
                "excerpt_id": "S01-EX03",
                "quote": "Adsorption hysteresis is associated with capillary condensation in mesopore structures",
                "locator": "Section 3.2, p. 1056",
                "support_type": "term_usage",
                "concept_note": "English usage linking hysteresis to mesopore capillary condensation.",
            },
        ],
        "changes": [
            {
                "change_id": "CHG-001",
                "term_id": "T002",
                "action": "merge",
                "merged_into": "T001",
                "before": {"term_id": "T002", "en": "micropores", "status": "collected"},
                "after": {"merged_into": "T001", "aliases_added": ["micropores"]},
                "reason": "单复数重复词形归并至 T001，保留旧 ID 溯源（自动变更省略 actor 亦可放行）。",
                "evidence_ids": ["E001"],
            },
            {
                "change_id": "CHG-002",
                "term_id": "T003",
                "action": "revise",
                "actor": "agent",
                "before": {"en": "specific surface area", "usage_boundary": "待核对"},
                "after": {"en": "total pore volume", "evidence_ids": ["E002"]},
                "reason": "修正 concept_mismatch 并将编者转述替换为原文短引文。",
                "evidence_ids": ["E002"],
            },
            {
                "change_id": "CHG-003",
                "term_id": "T004",
                "action": "revise",
                "actor": "agent",
                "before": {"usage_boundary": ""},
                "after": {"usage_boundary": "2-50 nm (IUPAC 区分微孔 <2 nm 与大孔 >50 nm)"},
                "reason": "补齐缺失的孔宽适用边界。",
                "evidence_ids": ["E003"],
            },
            {
                "change_id": "CHG-004",
                "term_id": "T006",
                "action": "demote_to_pending",
                "actor": "agent",
                "before": {"status": "collected", "support_type": "definition"},
                "after": {"status": "pending", "support_type": "term_usage"},
                "reason": "S04 全文 access_failed 且仅见关键词，诚实转入 pending.json。",
                "evidence_ids": ["E006", "E008"],
            },
            {
                "change_id": "CHG-005",
                "term_id": "T007",
                "action": "demote_to_pending",
                "actor": "agent",
                "before": {"status": "collected", "evidence_ids": []},
                "after": {"status": "pending"},
                "reason": "缺少可回查学术文献来源，降级至 pending.json。",
                "evidence_ids": [],
            },
        ],
        "run_log": {
            "model": "roadshow-deterministic-demo",
            "network_used": False,
            "tools": ["inspect_terminology.py", "precheck_candidates.py", "build_outputs.py"],
            "limitations": ["Offline excerpts only; S04 full text is access_failed."],
        },
    }


def run_demo(workspace: Path) -> dict[str, Any]:
    t0 = time.perf_counter()

    inspect_mod = _load_script("inspect_terminology")
    precheck_mod = _load_script("precheck_candidates")
    build_mod = _load_script("build_outputs")
    verify_mod = _load_script("verify_terminology")
    result_mod = _load_script("write_result")

    case_dir = workspace / "case_w01"
    work_dir = workspace / "work"
    out_dir = workspace / "app_output"
    work_dir.mkdir(parents=True, exist_ok=True)

    input_path = _create_synthetic_case(case_dir)

    # Step 1: Baseline Diagnosis (quiet stdout capture for clean showcase output)
    baseline_path = work_dir / "baseline.json"
    with contextlib.redirect_stdout(io.StringIO()):
        assert inspect_mod.main(["--input", str(input_path), "--report-json", str(baseline_path)]) == 0
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))

    # Step 1.5: Deterministic Pre-Audit & Change Skeleton (+ verbatim bilingual build extraction)
    precheck_path = work_dir / "precheck.json"
    with contextlib.redirect_stdout(io.StringIO()):
        assert precheck_mod.main(["--input", str(input_path), "--out-json", str(precheck_path)]) == 0
    precheck = json.loads(precheck_path.read_text(encoding="utf-8"))
    audit_pre = precheck["maintain"]["audit_precheck"]
    defect_cats = sorted({d["category"] for d in audit_pre["defects"]})
    cfg_obj = json.loads(input_path.read_text(encoding="utf-8"))
    src_obj = json.loads((case_dir / "materials" / "sources.json").read_text(encoding="utf-8"))["sources"]
    build_pre = precheck_mod.precheck_build(cfg_obj, src_obj)

    # Gate Demo A: Paraphrased / Fabricated Quote -> FAIL
    bad_quote_draft = _make_governed_draft()
    bad_quote_draft["evidence"][0]["quote"] = "Micropores are defined as pores narrower than two nanometers."
    bad_quote_dp = work_dir / "draft_bad_quote.json"
    bad_quote_od = work_dir / "out_bad_quote"
    _write_json(bad_quote_dp, bad_quote_draft)
    with contextlib.redirect_stdout(io.StringIO()):
        assert build_mod.main(["--input", str(input_path), "--draft", str(bad_quote_dp), "--output-dir", str(bad_quote_od), "--no-mirror"]) == 0
    ok_q, errs_q, _ = verify_mod.verify_outputs(input_path, bad_quote_od)
    assert not ok_q

    # Gate Demo B: Placeholder usage_boundary ("待核对") -> FAIL
    bad_ub_draft = _make_governed_draft()
    bad_ub_draft["terms"][0]["usage_boundary"] = "待核对"
    bad_ub_dp = work_dir / "draft_bad_ub.json"
    bad_ub_od = work_dir / "out_bad_ub"
    _write_json(bad_ub_dp, bad_ub_draft)
    with contextlib.redirect_stdout(io.StringIO()):
        assert build_mod.main(["--input", str(input_path), "--draft", str(bad_ub_dp), "--output-dir", str(bad_ub_od), "--no-mirror"]) == 0
    ok_ub, errs_ub, _ = verify_mod.verify_outputs(input_path, bad_ub_od)
    assert not ok_ub

    # Gate Demo C: Missing read_scope emits non-blocking WARN while `<2 nm` passes cleanly
    warn_draft = _make_governed_draft()
    src_copy = json.loads((case_dir / "materials" / "sources.json").read_text(encoding="utf-8"))["sources"]
    src_copy[0]["read_scope"] = ""
    warn_draft["sources"] = src_copy
    warn_dp = work_dir / "draft_warn_pass.json"
    warn_od = work_dir / "out_warn_pass"
    _write_json(warn_dp, warn_draft)
    with contextlib.redirect_stdout(io.StringIO()):
        assert build_mod.main(["--input", str(input_path), "--draft", str(warn_dp), "--output-dir", str(warn_od), "--no-mirror"]) == 0
    ok_warn, errs_warn, sum_warn = verify_mod.verify_outputs(input_path, warn_od)
    assert ok_warn and not errs_warn and sum_warn["warning_count"] >= 1

    # Step 3-5: Full Governed Production Output + Dual-Path Sync + Contract Result
    clean_draft = _make_governed_draft()
    clean_dp = work_dir / "draft_governed.json"
    _write_json(clean_dp, clean_draft)
    with contextlib.redirect_stdout(io.StringIO()):
        assert build_mod.main(["--input", str(input_path), "--draft", str(clean_dp), "--output-dir", str(out_dir)]) == 0
    ok_final, errs_final, sum_final = verify_mod.verify_outputs(input_path, out_dir)
    assert ok_final and not errs_final, f"Final verify failed: {errs_final}"

    result_path = out_dir / "result.json"
    with contextlib.redirect_stdout(io.StringIO()):
        assert result_mod.main(["--input", str(input_path), "--output-dir", str(out_dir), "--result-path", str(result_path)]) == 0
    result_obj = json.loads(result_path.read_text(encoding="utf-8"))

    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    # Render showcase tables
    term_rows = []
    for entry in clean_draft["terms"] + clean_draft["pending"]:
        term_rows.append(
            [
                entry["term_id"],
                entry["zh"],
                entry["en"],
                entry["usage_boundary"],
                ",".join(entry["evidence_ids"]) if entry["evidence_ids"] else "-",
                entry["status"].upper(),
            ]
        )

    gate_rows = [
        ["Paraphrased Quote Injection", "FAIL (Blocked)", f"{len(errs_q)} error (quote fabrication/paraphrase)"],
        ["Placeholder Boundary ('待核对')", "FAIL (Blocked)", f"{len(errs_ub)} error (usage_boundary placeholder)"],
        ["Concise '<2 nm' + Missing read_scope", "PASS (WARN only)", f"0 errors, {sum_warn['warning_count']} non-blocking WARN"],
        ["Final Governed KB (Dual-Path Sync)", "PASS (0 Errors)", f"mirror_status={result_obj['mirror_status']}, legacy IDs 100% preserved"],
    ]

    print("=" * 106)
    print(" BOHR W01 ROADSHOW DEMO | Bilingual Scientific Terminology KB Governance (Pure Python Stdlib)")
    print("=" * 106)
    print(
        f" Sources Audited : {baseline['sources_summary']['source_entries']} source_ids -> "
        f"{baseline['sources_summary']['unique_work_ids']} unique work_ids "
        f"(deduped same-paper W01: S01 & S02)"
    )
    print(
        f" Step 1.5 Precheck: Detected {audit_pre['defect_count']} legacy defects across {len(defect_cats)} classes "
        f"| Extracted {build_pre['candidate_count']} verbatim bilingual candidates"
    )
    print(f"   Defect Classes : {', '.join(defect_cats)}")
    print()
    print(" Governed Terminology Entries (Collected + Honest Pending):")
    print(
        _fmt_table(
            ["ID", "中文术语", "English Term", "Usage Boundary", "Evidence", "Status"],
            term_rows,
        )
    )
    print()
    print(" Deterministic Verification Gate Matrix:")
    print(_fmt_table(["Scenario", "Gate Verdict", "Observed Detail"], gate_rows))
    print()
    print(" Exported Harbor Deliverables (7 UTF-8 Files + raw/ Snapshots + result.json):")
    for fname in (
        "terms.json",
        "pending.json",
        "sources.json",
        "evidence.json",
        "changes.json",
        "run-log.json",
        "summary.md",
        "result.json",
    ):
        fpath = out_dir / fname
        print(f"   - {fname:<16} {fpath.stat().st_size:>7,} bytes  [OK]")
    raw_count = sum(1 for p in (out_dir / "raw").glob("*") if p.is_file())
    print(f"   - raw/             {raw_count:>7} snapshot files  [OK]")
    print(f"\n Total closed-loop runtime: {elapsed_ms:.1f} ms | External deps: 0 (stdlib-only) | cv2: {'cv2' in sys.modules}")
    print("=" * 106)

    return {
        "elapsed_ms": round(elapsed_ms, 2),
        "defect_classes": defect_cats,
        "collected": len(clean_draft["terms"]),
        "pending": len(clean_draft["pending"]),
        "final_pass": ok_final,
        "mirror_status": result_obj["mirror_status"],
    }


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Run the Bohr W01 interactive roadshow demo.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Optional directory to persist demo artifacts (defaults to an ephemeral temp directory).",
    )
    args = parser.parse_args(argv)

    if args.out_dir is not None:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        run_demo(args.out_dir.resolve())
        print(f" Artifacts saved to: {args.out_dir.resolve()}")
    else:
        with tempfile.TemporaryDirectory(prefix="bohr_w01_demo_") as tmp:
            run_demo(Path(tmp))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
