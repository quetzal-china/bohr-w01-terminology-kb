#!/usr/bin/env python3
"""Step 4: Deterministic zero-dependency verification gate for W01 outputs.

Checks:
1. All 7 required files exist, are valid UTF-8, and parse cleanly without NaN/Infinity.
2. Every term in terms.json (status=collected) and pending.json (status=pending)
   contains all 10 required fields with valid types and unique term_id.
3. Verbatim short quote zero-fabrication check: every quote in evidence.json
   MUST appear as a whitespace-normalized substring of the referenced excerpt
   in sources.json (rejects paraphrases and fabricated quotes).
4. Referential integrity: evidence_ids -> evidence.json, source_id/excerpt_id ->
   sources.json, support_type in {term_usage, definition, bilingual_mapping}.
5. Legacy provenance in audit/maintain modes: every legacy term_id is preserved
   or explicitly recorded in changes.json with before/after (and merged_into for merges).
6. raw/ snapshots and run-log.json exist and honor network_policy.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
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
REQUIRED_TERM_FIELDS = (
    "term_id",
    "zh",
    "en",
    "subfield",
    "definition",
    "usage_boundary",
    "aliases",
    "evidence_ids",
    "status",
    "status_reason",
)
REQUIRED_EVIDENCE_FIELDS = (
    "evidence_id",
    "term_id",
    "source_id",
    "excerpt_id",
    "quote",
    "locator",
    "support_type",
    "concept_note",
)
VALID_SUPPORT_TYPES = {"term_usage", "definition", "bilingual_mapping"}
VALID_CHANGE_ACTIONS = {
    "add",
    "revise",
    "merge",
    "demote_to_pending",
    "promote_to_collected",
    "annotate_source",
    "deprecate",
}
PLACEHOLDER_BOUNDARIES = {
    "tbd",
    "todo",
    "n/a",
    "none",
    "unknown",
    "待定",
    "待核对",
    "待补证",
    "暂缺",
}


def normalize_quote(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip()


def reject_nan(token: str) -> Any:
    raise ValueError(f"Non-standard JSON constant not allowed: {token}")


def load_strict_json(path: Path) -> Any:
    raw_text = path.read_text(encoding="utf-8")
    return json.loads(raw_text, parse_constant=reject_nan)


def resolve_rel(base_dir: Path, rel_path: str | None) -> Path | None:
    if not rel_path:
        return None
    p = Path(rel_path)
    return p if p.is_absolute() else (base_dir / p).resolve()


def extract_list(data: Any, *keys: str) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for k in keys:
            val = data.get(k)
            if isinstance(val, list):
                return val
    return []


def verify_outputs(input_path: Path, output_dir: Path) -> tuple[bool, list[str], dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []
    input_path = input_path.resolve()
    base_dir = input_path.parent
    out_dir = output_dir.resolve()

    if not input_path.exists():
        return False, [f"input.json not found: {input_path}"], {}
    if not out_dir.exists() or not out_dir.is_dir():
        return False, [f"output directory not found: {out_dir}"], {}

    cfg = load_strict_json(input_path)
    mode = str(cfg.get("mode", "build"))
    network_policy = str(cfg.get("network_policy", "offline_materials_only"))

    # 1. File existence & strict UTF-8 JSON/MD parsing
    parsed: dict[str, Any] = {}
    for fname in REQUIRED_FILES:
        fpath = out_dir / fname
        if not fpath.exists() or not fpath.is_file():
            errors.append(f"Missing required deliverable file: {fname}")
            continue
        if fpath.stat().st_size == 0:
            errors.append(f"Deliverable file is empty: {fname}")
            continue
        if fname.endswith(".json"):
            try:
                parsed[fname] = load_strict_json(fpath)
            except Exception as exc:
                errors.append(f"Invalid UTF-8/JSON in {fname}: {exc}")
        else:
            try:
                md_text = fpath.read_text(encoding="utf-8").strip()
                if not md_text:
                    errors.append(f"Markdown file is blank: {fname}")
            except Exception as exc:
                errors.append(f"Invalid UTF-8 in {fname}: {exc}")

    if errors:
        return False, errors, {"checked_files": list(parsed.keys())}

    terms_list = extract_list(parsed["terms.json"], "terms")
    pending_list = extract_list(parsed["pending.json"], "terms")
    sources_list = extract_list(parsed["sources.json"], "sources")
    evidence_list = extract_list(parsed["evidence.json"], "evidence")
    changes_list = extract_list(parsed["changes.json"], "changes")
    run_log = parsed["run-log.json"]

    # Validate top-level containers
    if not isinstance(parsed["terms.json"].get("terms"), list):
        errors.append("terms.json must contain a 'terms' array")
    if not isinstance(parsed["pending.json"].get("terms"), list):
        errors.append("pending.json must contain a 'terms' array")
    if not isinstance(parsed["sources.json"].get("sources"), list):
        errors.append("sources.json must contain a 'sources' array")
    if not isinstance(parsed["evidence.json"].get("evidence"), list):
        errors.append("evidence.json must contain an 'evidence' array")
    if not isinstance(parsed["changes.json"].get("changes"), list):
        errors.append("changes.json must contain a 'changes' array")

    # 2. Index sources and excerpts (also verify reading scope field)
    source_ids: set[str] = set()
    excerpt_map: dict[tuple[str, str], dict[str, Any]] = {}
    for idx, src in enumerate(sources_list):
        sid = str(src.get("source_id", "")).strip()
        if not sid:
            errors.append(f"sources.json[{idx}] missing non-empty source_id")
            continue
        source_ids.add(sid)
        read_scope = str(src.get("read_scope") or src.get("reading_scope") or "").strip()
        if not read_scope:
            warnings.append(
                f"sources.json[{sid}] missing actual reading scope ('read_scope' or 'reading_scope')"
            )
        excerpts = src.get("excerpts")
        if not isinstance(excerpts, list):
            errors.append(f"sources.json[{sid}] 'excerpts' must be a list")
            continue
        for ex in excerpts:
            ex_id = str(ex.get("excerpt_id", "")).strip()
            if not ex_id:
                errors.append(f"sources.json[{sid}] has excerpt missing excerpt_id")
                continue
            excerpt_map[(sid, ex_id)] = ex

    # Compare retained input excerpt IDs against the frozen material as well.
    orig_excerpt_map: dict[tuple[str, str], str] = {}
    orig_src_path = resolve_rel(base_dir, cfg.get("source_index"))
    if orig_src_path and orig_src_path.is_file():
        try:
            orig_sources = extract_list(load_strict_json(orig_src_path), "sources")
            for osrc in orig_sources:
                osid = str(osrc.get("source_id", "")).strip()
                if not osid:
                    continue
                for oex in osrc.get("excerpts") or []:
                    oex_id = str(oex.get("excerpt_id", "")).strip()
                    if oex_id:
                        orig_excerpt_map[(osid, oex_id)] = normalize_quote(str(oex.get("quote", "")))
        except (OSError, ValueError, AttributeError, TypeError) as exc:
            warnings.append(f"Could not cross-check original input source_index: {exc}")

    # 3. Validate terms.json and pending.json (10 required fields + status + unique IDs)
    seen_term_ids: set[str] = set()
    active_term_ids: set[str] = set()
    term_ev_refs: list[tuple[str, str]] = []

    def check_term_bucket(items: list[dict[str, Any]], expected_status: str, filename: str) -> None:
        for idx, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(f"{filename}[{idx}] must be an object")
                continue
            missing = [f for f in REQUIRED_TERM_FIELDS if f not in item]
            if missing:
                errors.append(f"{filename}[{idx}] missing required fields: {missing}")
                continue
            tid = str(item["term_id"]).strip()
            if not tid:
                errors.append(f"{filename}[{idx}] has empty term_id")
                continue
            if tid in seen_term_ids:
                errors.append(f"Duplicate term_id across terms/pending: {tid}")
            seen_term_ids.add(tid)
            active_term_ids.add(tid)

            if item["status"] != expected_status:
                errors.append(
                    f"{filename}[{tid}] status={item['status']!r}, expected {expected_status!r}"
                )
            if not isinstance(item["aliases"], list):
                errors.append(f"{filename}[{tid}] 'aliases' must be a list")
            if not isinstance(item["evidence_ids"], list):
                errors.append(f"{filename}[{tid}] 'evidence_ids' must be a list")
            else:
                if expected_status == "collected" and len(item["evidence_ids"]) == 0:
                    errors.append(f"{filename}[{tid}] collected term must have >=1 evidence_id")
                for eid in item["evidence_ids"]:
                    term_ev_refs.append((tid, str(eid)))

            if expected_status == "collected":
                for req_str in ("zh", "en", "subfield", "definition", "usage_boundary", "status_reason"):
                    if not str(item.get(req_str, "")).strip():
                        errors.append(f"{filename}[{tid}] collected term has empty {req_str!r}")
                ub_norm = normalize_quote(str(item.get("usage_boundary", ""))).lower()
                if ub_norm in PLACEHOLDER_BOUNDARIES:
                    errors.append(
                        f"{filename}[{tid}] usage_boundary is a placeholder ({ub_norm!r}); "
                        f"must state real applicable conditions or boundary"
                    )
            else:
                if not str(item.get("status_reason", "")).strip():
                    errors.append(f"{filename}[{tid}] pending term must explain status_reason")

    check_term_bucket(terms_list, "collected", "terms.json")
    check_term_bucket(pending_list, "pending", "pending.json")

    # 4. Validate evidence.json (referential integrity + verbatim quote zero-fabrication)
    ev_by_id: dict[str, dict[str, Any]] = {}
    for idx, ev in enumerate(evidence_list):
        if not isinstance(ev, dict):
            errors.append(f"evidence.json[{idx}] must be an object")
            continue
        missing = [f for f in REQUIRED_EVIDENCE_FIELDS if f not in ev]
        if missing:
            errors.append(f"evidence.json[{idx}] missing required fields: {missing}")
            continue
        eid = str(ev["evidence_id"]).strip()
        if not eid:
            errors.append(f"evidence.json[{idx}] has empty evidence_id")
            continue
        if eid in ev_by_id:
            errors.append(f"Duplicate evidence_id in evidence.json: {eid}")
        ev_by_id[eid] = ev

        stype = str(ev["support_type"]).strip()
        if stype not in VALID_SUPPORT_TYPES:
            errors.append(
                f"evidence.json[{eid}] illegal support_type={stype!r}; allowed={sorted(VALID_SUPPORT_TYPES)}"
            )

        locator = str(ev["locator"]).strip()
        if not locator or locator.lower() in {"unknown", "n/a", "none", "tbd"}:
            errors.append(f"evidence.json[{eid}] invalid or missing locator={locator!r}")

        sid = str(ev["source_id"]).strip()
        ex_id = str(ev["excerpt_id"]).strip()
        if sid not in source_ids:
            errors.append(f"evidence.json[{eid}] broken source_id={sid!r} not in sources.json")
            continue
        if (sid, ex_id) not in excerpt_map:
            errors.append(
                f"evidence.json[{eid}] broken excerpt_id={ex_id!r} for source_id={sid!r}"
            )
            continue

        # Verbatim short quote zero-fabrication check
        src_quote_norm = normalize_quote(str(excerpt_map[(sid, ex_id)].get("quote", "")))
        ev_quote_norm = normalize_quote(str(ev["quote"]))
        if len(ev_quote_norm) < 2:
            errors.append(f"evidence.json[{eid}] quote is empty or too short")
        elif ev_quote_norm not in src_quote_norm:
            errors.append(
                f"evidence.json[{eid}] quote fabrication/paraphrase detected: "
                f"quote {ev_quote_norm!r} not found verbatim in {sid}/{ex_id}"
            )
        elif orig_excerpt_map:
            orig_quote_norm = orig_excerpt_map.get((sid, ex_id))
            if orig_quote_norm is None:
                warnings.append(
                    f"evidence.json[{eid}] original-source cross-check: ({sid!r}, {ex_id!r}) not found in original input source_index"
                )
            elif orig_quote_norm and ev_quote_norm not in orig_quote_norm:
                messages = errors if network_policy == "offline_materials_only" else warnings
                messages.append(
                    f"evidence.json[{eid}] original-source quote discrepancy: "
                    f"quote does not match original input {sid}/{ex_id}"
                )

    # 5. Validate changes.json and legacy term_id preservation in audit/maintain modes
    merged_or_retired_ids: dict[str, dict[str, Any]] = {}
    for idx, ch in enumerate(changes_list):
        if not isinstance(ch, dict):
            errors.append(f"changes.json[{idx}] must be an object")
            continue
        cid = str(ch.get("change_id", "")).strip()
        ctid = str(ch.get("term_id", "")).strip()
        action = str(ch.get("action", "")).strip()
        reason = str(ch.get("reason", "")).strip()
        if not cid or not ctid or not reason:
            errors.append(f"changes.json[{idx}] missing change_id, term_id, or reason")
        if "evidence_ids" in ch and not isinstance(ch.get("evidence_ids"), list):
            warnings.append(f"changes.json[{cid or idx}] 'evidence_ids' should be a list")
        if action not in VALID_CHANGE_ACTIONS:
            errors.append(
                f"changes.json[{cid or idx}] invalid action={action!r}; allowed={sorted(VALID_CHANGE_ACTIONS)}"
            )
        if "before" not in ch or "after" not in ch:
            errors.append(f"changes.json[{cid or idx}] must include both 'before' and 'after' fields")
        elif action != "add" and (ch["before"] is None or ch["after"] is None):
            errors.append(
                f"changes.json[{cid or idx}] action={action!r} requires non-null 'before' and 'after'"
            )
        if action == "merge":
            target_id = str(ch.get("merged_into", "")).strip()
            if not target_id:
                errors.append(f"changes.json[{cid or idx}] merge action must record 'merged_into'")
            elif target_id not in active_term_ids:
                errors.append(
                    f"changes.json[{cid or idx}] merged_into={target_id!r} does not exist in terms/pending"
                )
            merged_or_retired_ids[ctid] = ch
        elif action == "deprecate":
            merged_or_retired_ids[ctid] = ch

    for tid, eid in term_ev_refs:
        if eid not in ev_by_id:
            errors.append(f"Broken evidence_id link: term {tid} references missing {eid!r}")
            continue
        evidence_term = str(ev_by_id[eid]["term_id"]).strip()
        change = merged_or_retired_ids.get(evidence_term, {})
        if evidence_term != tid and change.get("merged_into") != tid:
            errors.append(f"Evidence ownership mismatch: term {tid} references {eid!r} for {evidence_term!r}")

    # Verify every evidence.term_id points to an active or tracked merged term_id
    for eid, ev in ev_by_id.items():
        etid = str(ev["term_id"]).strip()
        if etid not in active_term_ids and etid not in merged_or_retired_ids:
            errors.append(
                f"evidence.json[{eid}] term_id={etid!r} not found in terms.json, pending.json, or changes.json"
            )

    # Legacy term_id preservation check for audit / maintain
    legacy_ids: list[str] = []
    if mode in {"audit", "maintain"}:
        lib_path = resolve_rel(base_dir, cfg.get("existing_library"))
        if lib_path and lib_path.exists():
            legacy_terms = extract_list(load_strict_json(lib_path), "terms")
            legacy_ids = [str(t.get("term_id", "")).strip() for t in legacy_terms if t.get("term_id")]
            for ltid in legacy_ids:
                if ltid not in active_term_ids and ltid not in merged_or_retired_ids:
                    errors.append(
                        f"Legacy term_id silently dropped in {mode} mode: {ltid!r} "
                        f"(must remain in terms/pending or be recorded as merge/deprecate in changes.json)"
                    )

    # 6. raw/ snapshot & run-log.json checks
    raw_dir = out_dir / "raw"
    if not raw_dir.exists() or not raw_dir.is_dir():
        errors.append("Missing raw/ snapshot directory for automatic original outputs")
    else:
        raw_files = [p for p in raw_dir.iterdir() if p.is_file() and p.suffix == ".json"]
        if not raw_files:
            errors.append("raw/ directory contains no JSON snapshot files")

    if not isinstance(run_log, dict):
        errors.append("run-log.json must be a JSON object")
    else:
        for req_k in ("case_id", "mode", "network_policy", "network_used", "started_at", "finished_at", "tools"):
            if req_k not in run_log:
                errors.append(f"run-log.json missing required field: {req_k}")
        network_used = run_log.get("network_used")
        if network_used is not None and not isinstance(network_used, bool):
            errors.append("run-log.json network_used must be true, false, or null (unknown)")
        elif network_policy == "offline_materials_only" and network_used is True:
            errors.append("run-log.json must record network_used=false under offline_materials_only")
        elif "network_used" in run_log and network_used is None:
            warnings.append("run-log.json network_used was not reported by the draft")

    # 7. summary.md advisory completeness checks (non-blocking WARN)
    summary_text = (out_dir / "summary.md").read_text(encoding="utf-8")
    summary_lower = summary_text.lower()
    if not any(k in summary_lower for k in ("collected", "收录")):
        warnings.append("summary.md should report collected term count/status")
    if not any(k in summary_lower for k in ("pending", "待补证")):
        warnings.append("summary.md should report pending term count/status")
    if not any(k in summary_lower for k in ("change", "revision", "修订", "变更")):
        warnings.append("summary.md should summarize key revisions/changes")
    if not any(k in summary_lower for k in ("limitation", "unfinished", "未完成", "限制", "不足")):
        warnings.append("summary.md should state limitations or unfinished/shortfall reasons")

    summary = {
        "passed": len(errors) == 0,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "warnings": warnings,
        "mode": mode,
        "collected_count": len(terms_list),
        "pending_count": len(pending_list),
        "source_count": len(sources_list),
        "evidence_count": len(evidence_list),
        "change_count": len(changes_list),
        "legacy_term_count": len(legacy_ids),
    }
    return len(errors) == 0, errors, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic self-check gate for W01 terminology deliverables."
    )
    parser.add_argument("--input", required=True, help="Path to case input.json")
    parser.add_argument("--output-dir", required=True, help="Path to case output directory")
    parser.add_argument("--report-json", default=None, help="Optional verification JSON output")
    args = parser.parse_args(argv)

    passed, errors, summary = verify_outputs(Path(args.input), Path(args.output_dir))
    payload = {"summary": summary, "errors": errors}

    if args.report_json:
        rp = Path(args.report_json)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )

    if passed:
        print(
            f"PASS: verified {summary['collected_count']} collected, "
            f"{summary['pending_count']} pending, {summary['evidence_count']} evidence, "
            f"{summary['change_count']} changes (mode={summary['mode']}, warnings={summary['warning_count']})"
        )
        for w in summary.get("warnings") or []:
            print(f"  WARN: {w}")
        return 0

    print(f"FAIL: {len(errors)} verification error(s):", file=sys.stderr)
    for idx, err in enumerate(errors, 1):
        print(f"  {idx}. {err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
