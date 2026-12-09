#!/usr/bin/env python3
"""Step 5: Generate contract-compliant /app/output/result.json (allow_nan=False).

Zero external dependencies (Python standard library only).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REQUIRED_FILES = (
    "terms.json",
    "pending.json",
    "sources.json",
    "evidence.json",
    "changes.json",
    "run-log.json",
    "summary.md",
)


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_result(
    input_path: Path,
    output_dir: Path,
    result_path: Path,
    case_json_path: Path | None = None,
) -> dict[str, Any]:
    input_path = input_path.resolve()
    out_dir = output_dir.resolve()

    if not input_path.exists():
        raise FileNotFoundError(f"input.json not found: {input_path}")
    if not out_dir.exists():
        raise FileNotFoundError(f"output_dir not found: {out_dir}")

    # Verify all 7 deliverables exist and are non-empty
    artifact_paths: dict[str, str] = {}
    for fname in REQUIRED_FILES:
        fpath = out_dir / fname
        if not fpath.exists() or fpath.stat().st_size == 0:
            raise FileNotFoundError(f"Required deliverable missing or empty: {fpath}")
        artifact_paths[fname] = str(fpath)

    raw_dir = out_dir / "raw"
    if not raw_dir.exists() or not any(raw_dir.iterdir()):
        raise FileNotFoundError(f"Required raw/ snapshot directory missing or empty: {raw_dir}")

    cfg = load_json(input_path)
    terms_data = load_json(out_dir / "terms.json")
    pending_data = load_json(out_dir / "pending.json")
    sources_data = load_json(out_dir / "sources.json")
    evidence_data = load_json(out_dir / "evidence.json")
    changes_data = load_json(out_dir / "changes.json")
    run_log = load_json(out_dir / "run-log.json")

    sources = sources_data.get("sources", [])
    unique_works = {str(s.get("work_id") or s.get("source_id")) for s in sources}

    case_contract: dict[str, Any] = {}
    if case_json_path and case_json_path.exists():
        case_data = load_json(case_json_path)
        if isinstance(case_data, dict):
            case_contract = case_data.get("output_contract") or {}

    mirror_dir = run_log.get("mirror_directory")
    mirror_status = run_log.get("mirror_status", "not_needed")

    result_payload: dict[str, Any] = {
        "status": "completed",
        "case_id": str(cfg.get("case_id", "")),
        "mode": str(cfg.get("mode", "")),
        "domain": str(cfg.get("domain", "")),
        "subfield": str(cfg.get("subfield", "")),
        "output_directory": str(out_dir),
        "declared_output_directory": cfg.get("output_directory"),
        "mirror_directory": mirror_dir if (mirror_dir and Path(str(mirror_dir)).exists()) else None,
        "mirror_status": mirror_status,
        "raw_snapshot_directory": str(raw_dir),
        "artifacts": artifact_paths,
        "metrics": {
            "collected_terms": len(terms_data.get("terms", [])),
            "pending_terms": len(pending_data.get("terms", [])),
            "source_entries": len(sources),
            "unique_work_ids": len(unique_works),
            "evidence_records": len(evidence_data.get("evidence", [])),
            "change_records": len(changes_data.get("changes", [])),
            "network_used": bool(run_log.get("network_used", False)),
        },
        "verification": {
            "all_deliverables_present": True,
            "raw_snapshots_present": True,
        },
    }

    # Honor any extra contract metadata keys declared in /input/case.json
    if isinstance(case_contract, dict) and case_contract:
        result_payload["output_contract_applied"] = True
        contract_schema = case_contract.get("schema_version")
        if contract_schema:
            result_payload["schema_version"] = contract_schema

    result_path = result_path.resolve()
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(
        json.dumps(result_payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return result_payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write contract-compliant result.json after verification passes."
    )
    parser.add_argument("--input", required=True, help="Path to case input.json")
    parser.add_argument("--output-dir", required=True, help="Path to case output directory")
    parser.add_argument(
        "--case-json",
        default="/input/case.json",
        help="Optional path to /input/case.json",
    )
    parser.add_argument(
        "--result-path",
        default="/app/output/result.json",
        help="Destination path for result.json",
    )
    args = parser.parse_args(argv)

    case_json = Path(args.case_json) if args.case_json else None
    try:
        payload = write_result(
            Path(args.input),
            Path(args.output_dir),
            Path(args.result_path),
            case_json,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(
        f"OK: wrote result.json to {Path(args.result_path).resolve()} "
        f"(collected={payload['metrics']['collected_terms']}, pending={payload['metrics']['pending_terms']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
