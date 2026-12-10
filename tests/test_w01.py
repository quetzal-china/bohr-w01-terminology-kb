"""End-to-end and negative-gate tests for W01 bilingual terminology skill."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "skill" / "scripts"


def load_module(script_name: str):
    path = SCRIPTS_DIR / f"{script_name}.py"
    spec = importlib.util.spec_from_file_location(f"w01_{script_name}", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def make_sources_fixture() -> dict[str, Any]:
    return {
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
                "work_id": "W01",
                "title": "IUPAC Technical Report (Repository Mirror Entry)",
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


def make_legacy_library_fixture() -> dict[str, Any]:
    return {
        "library_version": "0.9.0",
        "terms": [
            {
                "term_id": "T001",
                "zh": "微孔",
                "en": "micropore",
                "subfield": "孔尺度与孔径分布",
                "definition": "孔宽小于 2 nm 的孔道。",
                "usage_boundary": "IUPAC 物理吸附分类。",
                "aliases": [],
                "evidence_ids": ["E001"],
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
                "en": "specific surface area",
                "subfield": "孔容与表面积",
                "definition": "错误配对示例。",
                "usage_boundary": "待核对。",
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
                "definition": "孔宽 2–50 nm 的孔道。",
                "usage_boundary": "IUPAC 分类。",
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
                "zh": "孔径分布",
                "en": "pore size distribution",
                "subfield": "孔尺度与孔径分布",
                "definition": "孔容随孔宽的分布。",
                "usage_boundary": "不等于单一孔宽。",
                "aliases": ["PSD"],
                "evidence_ids": ["E005"],
                "status": "collected",
                "status_reason": "旧表已有。",
            },
            {
                "term_id": "T007",
                "zh": "实验室旧笔记条目",
                "en": "legacy note term",
                "subfield": "吸附表征曲线",
                "definition": "无文献来源的旧笔记。",
                "usage_boundary": "待补证。",
                "aliases": [],
                "evidence_ids": [],
                "status": "collected",
                "status_reason": "缺少学术来源。",
            },
        ],
    }


def make_legacy_evidence_fixture() -> dict[str, Any]:
    return {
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
                "quote": "Editor paraphrase that is not in the paper!",
                "locator": "unknown",
                "support_type": "definition",
                "concept_note": "Bad paraphrase + missing locator",
            },
            {
                "evidence_id": "E003",
                "term_id": "T004",
                "source_id": "S03",
                "excerpt_id": "S03-EX01",
                "quote": "介孔（mesopore）指孔宽介于 2 nm 与 50 nm 之间的孔道",
                "locator": "第2节, 第14页",
                "support_type": "definition",
                "concept_note": "Chinese bilingual definition",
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
                "term_id": "T006",
                "source_id": "S02",
                "excerpt_id": "S02-EX01",
                "quote": "pore size distribution (PSD) describes the distribution of pore volume with respect to pore width",
                "locator": "Section 5, p. 1063",
                "support_type": "definition",
                "concept_note": "PSD definition",
            },
        ]
    }


def setup_case_dir(tmp_path: Path, mode: str, case_id: str, include_legacy: bool, include_cr: bool) -> Path:
    case_dir = tmp_path / case_id
    mat_dir = case_dir / "materials"
    write_json(mat_dir / "sources.json", make_sources_fixture())
    if include_legacy:
        write_json(mat_dir / "existing-library.json", make_legacy_library_fixture())
        write_json(mat_dir / "existing-evidence.json", make_legacy_evidence_fixture())
    if include_cr:
        write_json(
            mat_dir / "change-requests.json",
            {
                "change_requests": [
                    {"request_id": "CR-01", "action": "revise", "description": "核对总孔容中英对应并补足原文引文"},
                    {"request_id": "CR-02", "action": "merge", "description": "合并微孔重复词形 T002 -> T001"},
                    {"request_id": "CR-03", "action": "annotate_source", "description": "标注 S01 与 S02 为同一论文 W01"},
                    {"request_id": "CR-04", "action": "revise", "description": "核对介孔孔宽边界 2-50 nm"},
                    {"request_id": "CR-05", "action": "add", "description": "尝试新增回滞环（hysteresis loop）"},
                    {"request_id": "CR-06", "action": "demote_to_pending", "description": "说明 S04 未取得全文的影响"},
                ]
            },
        )
    input_payload = {
        "schema_version": "writing25-input@1.0",
        "case_id": case_id,
        "title": f"Test {case_id}",
        "mode": mode,
        "domain": "材料科学",
        "subfield": "多孔材料的气体吸附与孔结构表征",
        "scope": ["孔尺度与孔径分布", "孔容与表面积", "吸附表征曲线"],
        "target_term_count": 7 if mode == "maintain" else 6,
        "network_policy": "offline_materials_only",
        "source_index": "materials/sources.json",
        "output_directory": f"outputs/{case_id}",
        "existing_library": "materials/existing-library.json" if include_legacy else None,
        "evidence_file": "materials/existing-evidence.json" if include_legacy else None,
        "change_requests": "materials/change-requests.json" if include_cr else None,
    }
    input_path = case_dir / "input.json"
    write_json(input_path, input_payload)
    return input_path


def make_clean_audit_or_maintain_draft(case_id: str, include_hysteresis: bool = False) -> dict[str, Any]:
    terms = [
        {
            "term_id": "T001",
            "zh": "微孔",
            "en": "micropore",
            "subfield": "孔尺度与孔径分布",
            "definition": "内部孔宽小于 2 nm 的孔道。",
            "usage_boundary": "IUPAC 物理吸附孔尺度分类，不与介孔（2–50 nm）混用。",
            "aliases": ["micropores"],
            "evidence_ids": ["E001", "E006"],
            "status": "collected",
            "status_reason": "中英文文献定义原文相互印证，已合并重复复数词形 T002。",
        },
        {
            "term_id": "T003",
            "zh": "总孔容",
            "en": "total pore volume",
            "subfield": "孔容与表面积",
            "definition": "单位质量多孔材料在接近饱和蒸气压处由液氮吸附量换算得到的总孔体积。",
            "usage_boundary": "单位通常为 cm3/g，不可与比表面积（specific surface area）混用。",
            "aliases": ["total pore volume"],
            "evidence_ids": ["E002"],
            "status": "collected",
            "status_reason": "已修正旧表中英错配（原误配 specific surface area）并补足原文摘录。",
        },
        {
            "term_id": "T004",
            "zh": "介孔",
            "en": "mesopore",
            "subfield": "孔尺度与孔径分布",
            "definition": "内部孔宽介于 2 nm 与 50 nm 之间的孔道。",
            "usage_boundary": "IUPAC 物理吸附分类区间 2–50 nm。",
            "aliases": ["mesopores"],
            "evidence_ids": ["E003"],
            "status": "collected",
            "status_reason": "已有中文文献定义与 IUPAC 原文一致。",
        },
        {
            "term_id": "T005",
            "zh": "吸附等温线",
            "en": "adsorption isotherm",
            "subfield": "吸附表征曲线",
            "definition": "恒温条件下气体吸附量随相对压力 p/p0 变化的曲线。",
            "usage_boundary": "描述完整吸附平衡过程，不与局部回滞环混为一谈。",
            "aliases": [],
            "evidence_ids": ["E004"],
            "status": "collected",
            "status_reason": "中文文献明确给出中英对应与定义。",
        },
        {
            "term_id": "T006",
            "zh": "孔径分布",
            "en": "pore size distribution",
            "subfield": "孔尺度与孔径分布",
            "definition": "孔容随孔宽变化的分布函数。",
            "usage_boundary": "统计分布概念，不可与单一孔宽（pore width）混用。",
            "aliases": ["PSD"],
            "evidence_ids": ["E005"],
            "status": "collected",
            "status_reason": "IUPAC 文献给出明确定义，注意 S02 与 S01 同属 W01 不可重复计数。",
        },
    ]
    pending = [
        {
            "term_id": "T007",
            "zh": "实验室旧笔记条目",
            "en": "legacy note term",
            "subfield": "吸附表征曲线",
            "definition": "旧笔记遗留条目，缺乏学术文献定义。",
            "usage_boundary": "待补证后方可收录。",
            "aliases": [],
            "evidence_ids": [],
            "status": "pending",
            "status_reason": "missing: 缺少可回查学术文献来源，转入待补证表。",
        }
    ]
    evidence = [
        {
            "evidence_id": "E001",
            "term_id": "T001",
            "source_id": "S01",
            "excerpt_id": "S01-EX01",
            "quote": "micropores: pores of internal width less than 2 nm",
            "locator": "Section 2, p. 1053",
            "support_type": "definition",
            "concept_note": "IUPAC definition of micropores.",
        },
        {
            "evidence_id": "E006",
            "term_id": "T001",
            "source_id": "S03",
            "excerpt_id": "S03-EX01",
            "quote": "微孔（micropore）指孔宽小于 2 nm 的孔道",
            "locator": "第2节, 第14页",
            "support_type": "bilingual_mapping",
            "concept_note": "Chinese-English mapping and definition.",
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
            "concept_note": "Mesopore width boundary 2-50 nm.",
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
            "evidence_id": "E005",
            "term_id": "T006",
            "source_id": "S02",
            "excerpt_id": "S02-EX01",
            "quote": "pore size distribution (PSD) describes the distribution of pore volume with respect to pore width",
            "locator": "Section 5, p. 1063",
            "support_type": "definition",
            "concept_note": "PSD definition (S02 shares work_id W01 with S01).",
        },
    ]
    changes = [
        {
            "change_id": "CHG-001",
            "term_id": "T002",
            "action": "merge",
            "actor": "agent",
            "merged_into": "T001",
            "before": {"term_id": "T002", "en": "micropores", "status": "collected"},
            "after": {"merged_into": "T001", "aliases_added": ["micropores"]},
            "reason": "单复数重复词形归并至 T001，保留旧 ID 去向。",
            "evidence_ids": ["E001"],
        },
        {
            "change_id": "CHG-002",
            "term_id": "T003",
            "action": "revise",
            "actor": "agent",
            "before": {"en": "specific surface area", "quote": "Editor paraphrase"},
            "after": {"en": "total pore volume", "evidence_ids": ["E002"]},
            "reason": "修正 concept_mismatch 并将转述替换为原文短引文。",
            "evidence_ids": ["E002"],
        },
        {
            "change_id": "CHG-003",
            "term_id": "T007",
            "action": "demote_to_pending",
            "actor": "agent",
            "before": {"status": "collected", "evidence_ids": []},
            "after": {"status": "pending"},
            "reason": "缺少学术文献来源，转入 pending.json。",
            "evidence_ids": [],
        },
    ]
    if include_hysteresis:
        pending.append(
            {
                "term_id": "T008",
                "zh": "回滞环",
                "en": "hysteresis loop",
                "subfield": "吸附表征曲线",
                "definition": "吸附与脱附分支分离形成的滞后回路（中文全文受限，暂仅见关键词）。",
                "usage_boundary": "常见于介孔毛细凝聚过程。",
                "aliases": ["adsorption hysteresis"],
                "evidence_ids": ["E007", "E008"],
                "status": "pending",
                "status_reason": "access_failed: S04 仅读到关键词（term_usage），缺少完整中文定义原文，暂入待补证。",
            }
        )
        evidence.extend(
            [
                {
                    "evidence_id": "E007",
                    "term_id": "T008",
                    "source_id": "S01",
                    "excerpt_id": "S01-EX03",
                    "quote": "Adsorption hysteresis is associated with capillary condensation in mesopore structures",
                    "locator": "Section 3.2, p. 1056",
                    "support_type": "term_usage",
                    "concept_note": "English usage linking hysteresis to mesopore capillary condensation.",
                },
                {
                    "evidence_id": "E008",
                    "term_id": "T008",
                    "source_id": "S04",
                    "excerpt_id": "S04-EX01",
                    "quote": "关键词：回滞环；介孔材料；脱附分支",
                    "locator": "摘要与关键词, 第1页",
                    "support_type": "term_usage",
                    "concept_note": "Keyword only; full text access_failed.",
                },
            ]
        )
        changes.append(
            {
                "change_id": "CHG-004",
                "term_id": "T008",
                "action": "add",
                "actor": "agent",
                "before": None,
                "after": {"term_id": "T008", "zh": "回滞环", "status": "pending"},
                "reason": "响应新增回滞环请求；因 S04 access_failed 仅见关键词，诚实转入 pending。",
                "evidence_ids": ["E007", "E008"],
            }
        )
    return {
        "library_version": "1.1.0",
        "terms": terms,
        "pending": pending,
        "evidence": evidence,
        "changes": changes,
        "run_log": {
            "model": "test-harness-v1",
            "limitations": [f"{case_id} offline test fixture; S04 access_failed."],
        },
    }


def test_c01_audit_end_to_end(tmp_path: Path) -> None:
    inspect_mod = load_module("inspect_terminology")
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")
    result_mod = load_module("write_result")

    input_path = setup_case_dir(tmp_path, "audit", "C01", include_legacy=True, include_cr=False)
    report_json = tmp_path / "c01_baseline.json"
    assert inspect_mod.main(["--input", str(input_path), "--report-json", str(report_json)]) == 0
    baseline = json.loads(report_json.read_text(encoding="utf-8"))
    anomaly_kinds = {a["kind"] for a in baseline["anomalies"]}
    assert "quote_mismatch_or_paraphrase" in anomaly_kinds
    assert "missing_locator" in anomaly_kinds
    assert "no_evidence" in anomaly_kinds
    assert "potential_duplicate_en_form" in anomaly_kinds

    draft_path = tmp_path / "c01_draft.json"
    write_json(draft_path, make_clean_audit_or_maintain_draft("C01", include_hysteresis=False))
    out_dir = tmp_path / "outputs" / "C01"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0
    assert verify_mod.main(["--input", str(input_path), "--output-dir", str(out_dir)]) == 0

    case_json = tmp_path / "case.json"
    write_json(case_json, {"output_contract": {"schema_version": "w01-result@1.0"}})
    result_path = tmp_path / "result_c01.json"
    assert (
        result_mod.main(
            [
                "--input",
                str(input_path),
                "--output-dir",
                str(out_dir),
                "--case-json",
                str(case_json),
                "--result-path",
                str(result_path),
            ]
        )
        == 0
    )
    res = json.loads(result_path.read_text(encoding="utf-8"))
    assert res["status"] == "completed"
    assert res["metrics"]["collected_terms"] == 5
    assert res["metrics"]["pending_terms"] == 1
    assert res["metrics"]["unique_work_ids"] == 3


def test_c02_build_end_to_end(tmp_path: Path) -> None:
    inspect_mod = load_module("inspect_terminology")
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")
    result_mod = load_module("write_result")

    input_path = setup_case_dir(tmp_path, "build", "C02", include_legacy=False, include_cr=False)
    assert inspect_mod.main(["--input", str(input_path)]) == 0

    draft = make_clean_audit_or_maintain_draft("C02", include_hysteresis=True)
    draft["changes"] = []  # Build mode has empty changes array
    draft["pending"] = [p for p in draft["pending"] if p["term_id"] == "T008"]
    draft_path = tmp_path / "c02_draft.json"
    write_json(draft_path, draft)

    out_dir = tmp_path / "outputs" / "C02"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0
    assert verify_mod.main(["--input", str(input_path), "--output-dir", str(out_dir)]) == 0
    assert json.loads((out_dir / "changes.json").read_text(encoding="utf-8")) == {"changes": []}

    result_path = tmp_path / "result_c02.json"
    assert result_mod.main(["--input", str(input_path), "--output-dir", str(out_dir), "--result-path", str(result_path)]) == 0
    assert json.loads(result_path.read_text(encoding="utf-8"))["mode"] == "build"


def test_c03_maintain_end_to_end(tmp_path: Path) -> None:
    inspect_mod = load_module("inspect_terminology")
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")
    result_mod = load_module("write_result")

    input_path = setup_case_dir(tmp_path, "maintain", "C03", include_legacy=True, include_cr=True)
    report_json = tmp_path / "c03_baseline.json"
    assert inspect_mod.main(["--input", str(input_path), "--report-json", str(report_json)]) == 0
    baseline = json.loads(report_json.read_text(encoding="utf-8"))
    assert len(baseline["change_requests"]) == 6
    assert "W01" in baseline["sources_summary"]["duplicate_work_ids"]

    draft_path = tmp_path / "c03_draft.json"
    write_json(draft_path, make_clean_audit_or_maintain_draft("C03", include_hysteresis=True))
    out_dir = tmp_path / "outputs" / "C03"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0
    assert verify_mod.main(["--input", str(input_path), "--output-dir", str(out_dir)]) == 0

    result_path = tmp_path / "result_c03.json"
    assert result_mod.main(["--input", str(input_path), "--output-dir", str(out_dir), "--result-path", str(result_path)]) == 0
    res = json.loads(result_path.read_text(encoding="utf-8"))
    assert res["metrics"]["change_records"] == 4


def test_rejects_fabricated_or_paraphrased_quote(tmp_path: Path) -> None:
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")

    input_path = setup_case_dir(tmp_path, "build", "C02_QUOTE", include_legacy=False, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C02_QUOTE", include_hysteresis=False)
    draft["changes"] = []
    # Replace verbatim quote with editor paraphrase
    draft["evidence"][0]["quote"] = "Micropores are defined as pores narrower than two nanometers."
    draft_path = tmp_path / "draft_bad_quote.json"
    write_json(draft_path, draft)

    out_dir = tmp_path / "outputs" / "C02_QUOTE"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0
    passed, errors, _ = verify_mod.verify_outputs(input_path, out_dir)
    assert not passed
    assert any("quote fabrication/paraphrase" in e for e in errors)


def test_rejects_broken_evidence_id(tmp_path: Path) -> None:
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")

    input_path = setup_case_dir(tmp_path, "build", "C02_EVID", include_legacy=False, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C02_EVID", include_hysteresis=False)
    draft["changes"] = []
    draft["terms"][0]["evidence_ids"].append("E999_MISSING")
    draft_path = tmp_path / "draft_bad_evid.json"
    write_json(draft_path, draft)

    out_dir = tmp_path / "outputs" / "C02_EVID"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0
    passed, errors, _ = verify_mod.verify_outputs(input_path, out_dir)
    assert not passed
    assert any("Broken evidence_id link" in e for e in errors)


def test_rejects_illegal_support_type(tmp_path: Path) -> None:
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")

    input_path = setup_case_dir(tmp_path, "build", "C02_STYPE", include_legacy=False, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C02_STYPE", include_hysteresis=False)
    draft["changes"] = []
    draft["evidence"][0]["support_type"] = "editor_summary"
    draft_path = tmp_path / "draft_bad_stype.json"
    write_json(draft_path, draft)

    out_dir = tmp_path / "outputs" / "C02_STYPE"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0
    passed, errors, _ = verify_mod.verify_outputs(input_path, out_dir)
    assert not passed
    assert any("illegal support_type" in e for e in errors)


def test_rejects_dropped_legacy_term_id(tmp_path: Path) -> None:
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")

    input_path = setup_case_dir(tmp_path, "audit", "C01_DROP", include_legacy=True, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C01_DROP", include_hysteresis=False)
    # Silently drop T007 from pending and remove its change record
    draft["pending"] = []
    draft["changes"] = [c for c in draft["changes"] if c["term_id"] != "T007"]
    draft_path = tmp_path / "draft_drop_id.json"
    write_json(draft_path, draft)

    out_dir = tmp_path / "outputs" / "C01_DROP"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0
    passed, errors, _ = verify_mod.verify_outputs(input_path, out_dir)
    assert not passed
    assert any("Legacy term_id silently dropped" in e and "T007" in e for e in errors)


def test_cv2_none_regression(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "cv2", None)
    inspect_mod = load_module("inspect_terminology")
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")
    result_mod = load_module("write_result")

    input_path = setup_case_dir(tmp_path, "build", "C02_CV2", include_legacy=False, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C02_CV2", include_hysteresis=False)
    draft["changes"] = []
    draft_path = tmp_path / "draft_cv2.json"
    write_json(draft_path, draft)
    out_dir = tmp_path / "outputs" / "C02_CV2"
    result_path = tmp_path / "result_cv2.json"

    assert inspect_mod.main(["--input", str(input_path)]) == 0
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0
    assert verify_mod.main(["--input", str(input_path), "--output-dir", str(out_dir)]) == 0
    assert result_mod.main(["--input", str(input_path), "--output-dir", str(out_dir), "--result-path", str(result_path)]) == 0


def test_write_result_rejects_missing_deliverable(tmp_path: Path) -> None:
    build_mod = load_module("build_outputs")
    result_mod = load_module("write_result")

    input_path = setup_case_dir(tmp_path, "build", "C02_MISS", include_legacy=False, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C02_MISS", include_hysteresis=False)
    draft["changes"] = []
    draft_path = tmp_path / "draft_miss.json"
    write_json(draft_path, draft)
    out_dir = tmp_path / "outputs" / "C02_MISS"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out_dir)]) == 0

    (out_dir / "summary.md").unlink()
    result_path = tmp_path / "result_miss.json"
    assert result_mod.main(["--input", str(input_path), "--output-dir", str(out_dir), "--result-path", str(result_path)]) == 1


def test_precheck_audit_detects_all_five_defect_classes(tmp_path: Path) -> None:
    precheck_mod = load_module("precheck_candidates")
    input_path = setup_case_dir(tmp_path, "audit", "C01_PRE", include_legacy=True, include_cr=False)

    # Enrich legacy library & evidence to cover all 5 defect classes explicitly
    mat_dir = input_path.parent / "materials"
    lib = json.loads((mat_dir / "existing-library.json").read_text(encoding="utf-8"))
    ev = json.loads((mat_dir / "existing-evidence.json").read_text(encoding="utf-8"))

    # Add keyword-only mislabeled as definition + same-work_id duplicate evidence + empty usage_boundary
    lib["terms"][0]["evidence_ids"] = ["E001", "E005"]  # S01 + S02 share work_id W01
    lib["terms"][3]["usage_boundary"] = ""
    lib["terms"].append(
        {
            "term_id": "T008",
            "zh": "回滞环",
            "en": "hysteresis loop",
            "subfield": "吸附表征曲线",
            "definition": "关键词冒充定义",
            "usage_boundary": "介孔",
            "aliases": [],
            "evidence_ids": ["E009"],
            "status": "collected",
            "status_reason": "仅见关键词却误标 collected",
        }
    )
    ev["evidence"].append(
        {
            "evidence_id": "E009",
            "term_id": "T008",
            "source_id": "S04",
            "excerpt_id": "S04-EX01",
            "quote": "关键词：回滞环；介孔材料；脱附分支",
            "locator": "摘要与关键词, 第1页",
            "support_type": "definition",
            "concept_note": "Keyword-only mislabeled as definition",
        }
    )
    write_json(mat_dir / "existing-library.json", lib)
    write_json(mat_dir / "existing-evidence.json", ev)

    out_json = tmp_path / "precheck_audit.json"
    assert precheck_mod.main(["--input", str(input_path), "--out-json", str(out_json)]) == 0
    res = json.loads(out_json.read_text(encoding="utf-8"))
    cats = {d["category"] for d in res["audit"]["defects"]}

    assert "non_verbatim_or_paraphrase_quote" in cats
    assert "keyword_only_mislabeled_as_definition" in cats
    assert "same_work_id_duplicate_evidence" in cats
    assert "missing_usage_boundary" in cats
    assert "concept_conflation_or_mismatch" in cats


def test_precheck_build_extracts_verbatim_candidates(tmp_path: Path) -> None:
    precheck_mod = load_module("precheck_candidates")
    input_path = setup_case_dir(tmp_path, "build", "C02_PRE", include_legacy=False, include_cr=False)

    out_json = tmp_path / "precheck_build.json"
    assert precheck_mod.main(["--input", str(input_path), "--out-json", str(out_json)]) == 0
    res = json.loads(out_json.read_text(encoding="utf-8"))
    build_res = res["build"]
    assert build_res["candidate_count"] >= 5

    # Verify every auto-extracted candidate evidence quote is strictly verbatim in sources.json
    sources = json.loads((input_path.parent / "materials" / "sources.json").read_text(encoding="utf-8"))["sources"]
    ex_map = {
        (s["source_id"], ex["excerpt_id"]): precheck_mod.normalize_text(ex["quote"])
        for s in sources
        for ex in s["excerpts"]
    }
    for cev in build_res["candidate_evidence"]:
        src_q = ex_map[(cev["source_id"], cev["excerpt_id"])]
        assert precheck_mod.normalize_text(cev["quote"]) in src_q
        assert cev["locator"]


def test_precheck_maintain_builds_change_skeleton(tmp_path: Path) -> None:
    precheck_mod = load_module("precheck_candidates")
    input_path = setup_case_dir(tmp_path, "maintain", "C03_PRE", include_legacy=True, include_cr=True)

    out_json = tmp_path / "precheck_maintain.json"
    assert precheck_mod.main(["--input", str(input_path), "--out-json", str(out_json)]) == 0
    res = json.loads(out_json.read_text(encoding="utf-8"))
    maint = res["maintain"]
    assert len(maint["legacy_term_ids"]) == 7
    assert len(maint["changes_skeleton"]) == 6
    merge_items = [c for c in maint["changes_skeleton"] if c["action"] == "merge"]
    assert len(merge_items) == 1
    assert merge_items[0]["term_id"] == "T002"
    assert merge_items[0]["merged_into"] == "T001"
    assert merge_items[0]["before"] is not None


def test_c01_injected_fault_interception(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Reproducible ablation: naive/unassisted outputs with 4 typical errors vs Skill gate."""
    import time

    monkeypatch.setitem(sys.modules, "cv2", None)
    precheck_mod = load_module("precheck_candidates")
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")

    input_path = setup_case_dir(tmp_path, "audit", "C01_ABLATION", include_legacy=True, include_cr=False)

    # 4 representative faults injected into a clean fixture
    naive_cases = [
        ("paraphrased_quote", lambda d: d["evidence"][0].__setitem__("quote", "Paraphrased micropore < 2 nm")),
        ("broken_evidence_link", lambda d: d["terms"][0]["evidence_ids"].append("E404_NONE")),
        ("illegal_support_type", lambda d: d["evidence"][0].__setitem__("support_type", "guess")),
        ("silently_dropped_legacy_id", lambda d: (d["pending"].clear(), d["changes"].pop())),
    ]

    t0 = time.perf_counter()
    # 1. Precheck on legacy input
    precheck_res = precheck_mod.run_precheck(input_path)
    assert precheck_res["audit"]["defect_count"] >= 4

    # 2. Verify Skill gate catches 4/4 injected faults (100% interception)
    intercepted = 0
    for name, mutator in naive_cases:
        draft = make_clean_audit_or_maintain_draft("C01_ABLATION", include_hysteresis=False)
        mutator(draft)
        dp = tmp_path / f"draft_{name}.json"
        write_json(dp, draft)
        od = tmp_path / "outputs" / name
        assert build_mod.main(["--input", str(input_path), "--draft", str(dp), "--output-dir", str(od)]) == 0
        passed, errs, _ = verify_mod.verify_outputs(input_path, od)
        if not passed and errs:
            intercepted += 1

    # 3. Verify repaired Skill output passes 100%
    clean_draft = make_clean_audit_or_maintain_draft("C01_ABLATION", include_hysteresis=False)
    clean_dp = tmp_path / "draft_clean.json"
    write_json(clean_dp, clean_draft)
    clean_od = tmp_path / "outputs" / "clean"
    assert build_mod.main(["--input", str(input_path), "--draft", str(clean_dp), "--output-dir", str(clean_od)]) == 0
    clean_passed, clean_errs, _ = verify_mod.verify_outputs(input_path, clean_od)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert intercepted == len(naive_cases) == 4
    assert clean_passed and not clean_errs
    assert elapsed_ms < 5000.0


def test_dual_path_output_sync(tmp_path: Path) -> None:
    """Verify dual-path syncing to primary --output-dir (e.g. /app/output) and declared output_directory."""
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")
    result_mod = load_module("write_result")

    input_path = setup_case_dir(tmp_path, "build", "C02_DUAL", include_legacy=False, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C02_DUAL", include_hysteresis=False)
    draft["changes"] = []
    draft_path = tmp_path / "draft_dual.json"
    write_json(draft_path, draft)

    primary_dir = tmp_path / "app_output"
    declared_mirror = input_path.parent / "outputs" / "C02_DUAL"
    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(primary_dir)]) == 0

    # Both primary and mirrored output directories must exist and pass verification
    assert verify_mod.main(["--input", str(input_path), "--output-dir", str(primary_dir)]) == 0
    assert verify_mod.main(["--input", str(input_path), "--output-dir", str(declared_mirror)]) == 0
    assert (declared_mirror / "raw" / "terms.raw.json").is_file()

    result_path = primary_dir / "result.json"
    assert result_mod.main(["--input", str(input_path), "--output-dir", str(primary_dir), "--result-path", str(result_path)]) == 0
    res = json.loads(result_path.read_text(encoding="utf-8"))
    assert res["mirror_status"] == "synced"
    assert Path(res["mirror_directory"]).resolve() == declared_mirror.resolve()


def test_usage_boundary_and_relaxed_v4_gates(tmp_path: Path) -> None:
    """Verify v4 gate: rejects placeholder usage_boundary, allows '<2 nm', allows actor-free changes, warns on missing read_scope."""
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")

    # Part A: Placeholder usage_boundary ('待核对') MUST still fail
    input_path = setup_case_dir(tmp_path, "audit", "C01_V4_FAIL", include_legacy=True, include_cr=False)
    bad_draft = make_clean_audit_or_maintain_draft("C01_V4_FAIL", include_hysteresis=False)
    bad_draft["terms"][0]["usage_boundary"] = "待核对"
    bad_dp = tmp_path / "draft_v4_bad.json"
    write_json(bad_dp, bad_draft)
    bad_od = tmp_path / "outputs" / "C01_V4_FAIL"
    assert build_mod.main(["--input", str(input_path), "--draft", str(bad_dp), "--output-dir", str(bad_od), "--no-mirror"]) == 0
    passed_bad, errors_bad, _ = verify_mod.verify_outputs(input_path, bad_od)
    assert not passed_bad
    assert any("usage_boundary is a placeholder" in e for e in errors_bad)

    # Part B: Concise exact boundary '<2 nm' (5 chars), actor-free automated change, and missing read_scope (WARN only) MUST pass
    ok_input = setup_case_dir(tmp_path, "audit", "C01_V4_PASS", include_legacy=True, include_cr=False)
    ok_draft = make_clean_audit_or_maintain_draft("C01_V4_PASS", include_hysteresis=False)
    ok_draft["terms"][0]["usage_boundary"] = "<2 nm"
    ok_draft["changes"][0].pop("actor", None)
    sources = json.loads((ok_input.parent / "materials" / "sources.json").read_text(encoding="utf-8"))["sources"]
    sources[0]["read_scope"] = ""
    ok_draft["sources"] = sources

    ok_dp = tmp_path / "draft_v4_ok.json"
    write_json(ok_dp, ok_draft)
    ok_od = tmp_path / "outputs" / "C01_V4_PASS"
    assert build_mod.main(["--input", str(ok_input), "--draft", str(ok_dp), "--output-dir", str(ok_od), "--no-mirror"]) == 0
    passed_ok, errors_ok, summary_ok = verify_mod.verify_outputs(ok_input, ok_od)
    assert passed_ok, f"Unexpected errors: {errors_ok}"
    assert summary_ok["warning_count"] >= 1
    assert any("missing actual reading scope" in w for w in summary_ok["warnings"])


def test_c02_clean_fixture_and_injected_faults(tmp_path: Path) -> None:
    """Check a hand-written C02 fixture and an intentionally corrupted copy."""

    precheck_mod = load_module("precheck_candidates")
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")

    input_path = setup_case_dir(tmp_path, "build", "C02_COMPARE", include_legacy=False, include_cr=False)
    sources = json.loads((input_path.parent / "materials" / "sources.json").read_text(encoding="utf-8"))["sources"]
    excerpt_lookup = {
        (s["source_id"], ex["excerpt_id"]): verify_mod.normalize_quote(ex["quote"])
        for s in sources
        for ex in s["excerpts"]
    }

    # --- Group A: Intentionally corrupted fixture ---
    base_draft = make_clean_audit_or_maintain_draft("C02_COMPARE", include_hysteresis=True)
    base_draft["changes"] = []
    # Injected faults: (1) paraphrased quote, (2) keyword-only S04 mislabeled as definition + collected, (3) broken evidence_id
    base_draft["evidence"][0]["quote"] = "Micropores have internal width below 2 nanometers."
    hyst = [p for p in base_draft["pending"] if p["term_id"] == "T008"][0]
    hyst["status"] = "collected"
    base_draft["terms"].append(hyst)
    base_draft["pending"] = []
    for ev in base_draft["evidence"]:
        if ev["evidence_id"] == "E008":
            ev["support_type"] = "definition"
    base_draft["terms"][1]["evidence_ids"].append("E999_BROKEN")
    base_dp = tmp_path / "c02_baseline_draft.json"
    write_json(base_dp, base_draft)
    base_od = tmp_path / "outputs" / "C02_BASE"
    build_mod.main(["--input", str(input_path), "--draft", str(base_dp), "--output-dir", str(base_od), "--no-mirror"])

    # Count the faults in the corrupted fixture
    base_ev = base_draft["evidence"]
    base_ev_ids = {e["evidence_id"] for e in base_ev}
    base_verbatim_hits = sum(
        1
        for e in base_ev
        if verify_mod.normalize_quote(e["quote"])
        in excerpt_lookup.get((e["source_id"], e["excerpt_id"]), "")
    )
    base_mislabeled_defs = sum(
        1
        for e in base_ev
        if e["support_type"] == "definition" and precheck_mod.is_keyword_only_quote(e["quote"])
    )
    base_broken_links = sum(
        1
        for t in base_draft["terms"]
        for eid in t["evidence_ids"]
        if eid not in base_ev_ids
    )
    base_passed, base_errors, _ = verify_mod.verify_outputs(input_path, base_od)

    # --- Group B: Clean fixture and separate candidate extraction check ---
    precheck_res = precheck_mod.run_precheck(input_path)
    assert precheck_res["build"]["candidate_count"] >= 5

    skill_draft = make_clean_audit_or_maintain_draft("C02_COMPARE", include_hysteresis=True)
    skill_draft["changes"] = []
    skill_draft["pending"] = [p for p in skill_draft["pending"] if p["term_id"] == "T008"]
    skill_dp = tmp_path / "c02_skill_draft.json"
    write_json(skill_dp, skill_draft)
    skill_od = tmp_path / "outputs" / "C02_SKILL"
    assert build_mod.main(["--input", str(input_path), "--draft", str(skill_dp), "--output-dir", str(skill_od), "--no-mirror"]) == 0
    skill_passed, skill_errors, _ = verify_mod.verify_outputs(input_path, skill_od)

    skill_ev = skill_draft["evidence"]
    skill_ev_ids = {e["evidence_id"] for e in skill_ev}
    skill_verbatim_hits = sum(
        1
        for e in skill_ev
        if verify_mod.normalize_quote(e["quote"])
        in excerpt_lookup.get((e["source_id"], e["excerpt_id"]), "")
    )
    skill_mislabeled_defs = sum(
        1
        for e in skill_ev
        if e["support_type"] == "definition" and precheck_mod.is_keyword_only_quote(e["quote"])
    )
    skill_broken_links = sum(
        1
        for t in skill_draft["terms"] + skill_draft["pending"]
        for eid in t["evidence_ids"]
        if eid not in skill_ev_ids
    )

    # Check rejection of corruption and acceptance of the clean fixture
    assert not base_passed and len(base_errors) >= 2
    assert base_verbatim_hits == len(base_ev) - 1  # 7/8 = 87.5%
    assert base_mislabeled_defs == 1
    assert base_broken_links == 1

    assert skill_passed and not skill_errors
    assert len(skill_draft["terms"]) == 5
    assert len(skill_draft["pending"]) == 1
    assert skill_verbatim_hits == len(skill_ev)  # 8/8 = 100%
    assert skill_mislabeled_defs == 0
    assert skill_broken_links == 0



def test_v5_longest_match_no_false_positive_on_t006() -> None:
    """Verify longest-match precedence: T006 (孔径分布/pore size distribution) has 0 warnings while 孔径分布/pore width still flags."""
    precheck_mod = load_module("precheck_candidates")

    # (a) Clean T006 row from fixture must NOT trigger a false bilingual mismatch
    clean_t006 = {
        "term_id": "T006",
        "zh": "孔径分布",
        "en": "pore size distribution",
        "aliases": ["PSD"],
    }
    assert precheck_mod.detect_conflation_or_mismatch(clean_t006) == []

    # (b) True bilingual mismatch '孔径分布 / pore width' MUST still be flagged
    mismatched_term = {
        "term_id": "T006_BAD",
        "zh": "孔径分布",
        "en": "pore width",
        "aliases": [],
    }
    warnings = precheck_mod.detect_conflation_or_mismatch(mismatched_term)
    assert len(warnings) == 1
    assert "concept_mismatch between zh and en" in warnings[0]


def test_v5_frozen_original_source_quote_crosscheck(tmp_path: Path) -> None:
    """Verify that changing both copies of a frozen offline quote still fails."""
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")

    input_path = setup_case_dir(tmp_path, "build", "C02_ORIGCHECK", include_legacy=False, include_cr=False)

    # Case 1: Faithful quote -> PASS with 0 original-source warnings
    faithful_draft = make_clean_audit_or_maintain_draft("C02_ORIGCHECK", include_hysteresis=False)
    faithful_draft["changes"] = []
    faithful_dp = tmp_path / "draft_faithful.json"
    write_json(faithful_dp, faithful_draft)
    faithful_od = tmp_path / "outputs" / "C02_FAITHFUL"
    assert build_mod.main(["--input", str(input_path), "--draft", str(faithful_dp), "--output-dir", str(faithful_od), "--no-mirror"]) == 0
    ok_f, errs_f, sum_f = verify_mod.verify_outputs(input_path, faithful_od)
    assert ok_f and not errs_f
    assert not any("original-source" in w for w in sum_f["warnings"])

    # Case 2: Mutate output sources excerpt AND evidence quote together -> FAIL against the frozen input excerpt
    tampered_draft = make_clean_audit_or_maintain_draft("C02_ORIGCHECK", include_hysteresis=False)
    tampered_draft["changes"] = []
    sources = json.loads((input_path.parent / "materials" / "sources.json").read_text(encoding="utf-8"))["sources"]
    fake_text = "Fabricated excerpt text not present in the original paper."
    sources[0]["excerpts"][0]["quote"] = fake_text
    tampered_draft["sources"] = sources
    tampered_draft["evidence"][0]["quote"] = fake_text

    tampered_dp = tmp_path / "draft_tampered.json"
    write_json(tampered_dp, tampered_draft)
    tampered_od = tmp_path / "outputs" / "C02_TAMPERED"
    assert build_mod.main(["--input", str(input_path), "--draft", str(tampered_dp), "--output-dir", str(tampered_od), "--no-mirror"]) == 0
    run_log = json.loads((tampered_od / "run-log.json").read_text(encoding="utf-8"))
    assert run_log["sources_overridden_from_draft"] is True

    ok_t, errs_t, _ = verify_mod.verify_outputs(input_path, tampered_od)
    assert not ok_t
    assert any("original-source quote discrepancy" in e for e in errs_t)


def test_rejects_evidence_assigned_to_a_different_concept(tmp_path: Path) -> None:
    build_mod = load_module("build_outputs")
    verify_mod = load_module("verify_terminology")
    input_path = setup_case_dir(tmp_path, "audit", "C01_WRONG_OWNER", include_legacy=True, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C01_WRONG_OWNER")
    draft["terms"][0]["evidence_ids"].append("E002")
    draft_path = tmp_path / "draft.json"
    write_json(draft_path, draft)
    out = tmp_path / "output"

    assert build_mod.main(["--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(out), "--no-mirror"]) == 0
    ok, errors, _ = verify_mod.verify_outputs(input_path, out)
    assert not ok
    assert any("Evidence ownership mismatch: term T001 references 'E002' for 'T003'" in err for err in errors)


def test_combined_cli_preserves_completed_bundle_on_invalid_retry(tmp_path: Path) -> None:
    input_path = setup_case_dir(tmp_path, "build", "C02_FINALIZE", include_legacy=False, include_cr=False)
    draft = make_clean_audit_or_maintain_draft("C02_FINALIZE", include_hysteresis=True)
    draft["changes"] = []
    draft["run_log"].pop("tools", None)
    draft["run_log"].pop("network_used", None)
    draft_path = tmp_path / "draft.json"
    sources = json.loads((input_path.parent / "materials" / "sources.json").read_text(encoding="utf-8"))["sources"]
    for field in ("read_scope", "reading_scope"):
        sources[0].pop(field, None)
    draft["sources"] = sources
    write_json(draft_path, draft)

    case_path = tmp_path / "case.json"
    write_json(case_path, {"output_contract": {"schema_version": "test-contract"}})
    output = tmp_path / "primary"
    mirror = tmp_path / "mirror"
    result = tmp_path / "result.json"
    command = [
        sys.executable, str(SCRIPTS_DIR / "build_outputs.py"),
        "--input", str(input_path), "--draft", str(draft_path), "--output-dir", str(output),
        "--mirror-dir", str(mirror), "--case-json", str(case_path), "--result-path", str(result),
    ]
    first = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    assert first.returncode == 0, first.stderr
    assert "WARN:" in first.stdout
    assert json.loads(result.read_bytes())["schema_version"] == "test-contract"
    assert json.loads(result.read_bytes())["metrics"]["network_used"] is None
    run_log = json.loads((output / "run-log.json").read_bytes())
    assert run_log["tools"] == ["build_outputs.py", "verify_terminology.py"]
    assert run_log["draft_tools_reported"] is False
    assert run_log["network_used"] is None

    draft["run_log"].update(tools=[], network_used=False)
    write_json(draft_path, draft)
    second = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    assert second.returncode == 0, second.stderr
    run_log = json.loads((output / "run-log.json").read_bytes())
    assert run_log["tools"] == ["build_outputs.py", "verify_terminology.py"]
    assert run_log["draft_tools_reported"] is True
    assert run_log["network_used"] is False
    assert json.loads(result.read_bytes())["metrics"]["network_used"] is False
    archived = {p: p.read_bytes() for p in [*output.rglob("*.json"), *mirror.rglob("*.json"), result]}
    assert output / "evidence.json" in archived and mirror / "evidence.json" in archived

    draft["run_log"]["network_used"] = True
    write_json(draft_path, draft)
    retry = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    assert retry.returncode == 1
    assert "network_used=false under offline_materials_only" in retry.stderr
    assert {p: p.read_bytes() for p in archived} == archived

    draft["run_log"]["network_used"] = False
    original_quote = draft["evidence"][0]["quote"]
    draft["evidence"][0]["quote"] = "This quote is fabricated."
    write_json(draft_path, draft)
    retry = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    assert retry.returncode == 1
    assert "quote fabrication/paraphrase" in retry.stderr
    assert {p: p.read_bytes() for p in archived} == archived

    permitted = json.loads(input_path.read_bytes())
    permitted["network_policy"] = "network_allowed"
    write_json(input_path, permitted)
    draft["evidence"][0]["quote"] = original_quote
    draft["run_log"]["network_used"] = True
    write_json(draft_path, draft)
    online = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    assert online.returncode == 0, online.stderr
    assert json.loads(result.read_bytes())["metrics"]["network_used"] is True
