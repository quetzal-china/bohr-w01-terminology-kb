#!/usr/bin/env python3
"""Step 1: Deterministic baseline inspection for W01 bilingual terminology tasks.

Zero external dependencies (Python standard library only).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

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
VALID_SUPPORT_TYPES = {"term_usage", "definition", "bilingual_mapping"}


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip()


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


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


def norm_en_stem(en: str) -> str:
    s = re.sub(r"[^a-z0-9]+", " ", en.lower()).strip()
    if s.endswith("ies") and len(s) > 4:
        return s[:-3] + "y"
    if s.endswith("s") and not s.endswith("ss") and len(s) > 3:
        return s[:-1]
    return s


def inspect_case(input_path: Path) -> dict[str, Any]:
    input_path = input_path.resolve()
    base_dir = input_path.parent
    cfg = load_json(input_path)

    mode = str(cfg.get("mode", "build"))
    case_id = str(cfg.get("case_id", "UNKNOWN"))
    domain = str(cfg.get("domain", ""))
    subfield = str(cfg.get("subfield", ""))
    scope = cfg.get("scope", [])
    target_term_count = cfg.get("target_term_count")
    network_policy = str(cfg.get("network_policy", "offline_materials_only"))

    source_path = resolve_rel(base_dir, cfg.get("source_index"))
    lib_path = resolve_rel(base_dir, cfg.get("existing_library"))
    ev_path = resolve_rel(base_dir, cfg.get("evidence_file"))
    cr_path = resolve_rel(base_dir, cfg.get("change_requests"))

    # Inspect sources
    sources: list[dict[str, Any]] = []
    work_to_sources: dict[str, list[str]] = {}
    excerpt_map: dict[tuple[str, str], dict[str, Any]] = {}
    source_ids: set[str] = set()
    inaccessible_sources: list[dict[str, Any]] = []

    if source_path and source_path.exists():
        sources = extract_list(load_json(source_path), "sources")
        for src in sources:
            sid = str(src.get("source_id", ""))
            wid = str(src.get("work_id") or sid)
            source_ids.add(sid)
            work_to_sources.setdefault(wid, []).append(sid)
            access_status = str(src.get("access_status", "available"))
            read_scope = str(src.get("read_scope", ""))
            if access_status in {"access_failed", "missing", "unread"} or read_scope in {
                "access_failed",
                "missing",
                "unread",
            }:
                inaccessible_sources.append(
                    {
                        "source_id": sid,
                        "work_id": wid,
                        "access_status": access_status,
                        "read_scope": read_scope,
                    }
                )
            for ex in src.get("excerpts", []) or []:
                ex_id = str(ex.get("excerpt_id", ""))
                if sid and ex_id:
                    excerpt_map[(sid, ex_id)] = ex

    duplicate_works = {w: sids for w, sids in work_to_sources.items() if len(sids) > 1}

    # Check optional brief.json and source-cards/
    brief_path = base_dir / "materials" / "brief.json"
    source_cards_dir = base_dir / "materials" / "source-cards"
    brief_topics: list[Any] = []
    if brief_path.exists():
        brief_data = load_json(brief_path)
        if isinstance(brief_data, dict):
            brief_topics = brief_data.get("topics") or brief_data.get("concepts") or []
    source_card_count = (
        len([p for p in source_cards_dir.iterdir() if p.is_file()])
        if source_cards_dir.exists() and source_cards_dir.is_dir()
        else 0
    )

    # Inspect existing library and evidence
    existing_terms: list[dict[str, Any]] = []
    existing_evidence: list[dict[str, Any]] = []
    anomalies: list[dict[str, Any]] = []

    if lib_path and lib_path.exists():
        existing_terms = extract_list(load_json(lib_path), "terms")
    if ev_path and ev_path.exists():
        existing_evidence = extract_list(load_json(ev_path), "evidence")

    ev_by_id: dict[str, dict[str, Any]] = {}
    for ev in existing_evidence:
        eid = str(ev.get("evidence_id", ""))
        if eid:
            ev_by_id[eid] = ev
        sid = str(ev.get("source_id", ""))
        ex_id = str(ev.get("excerpt_id", ""))
        quote = str(ev.get("quote", ""))
        locator = str(ev.get("locator", "")).strip()
        stype = str(ev.get("support_type", ""))

        if stype not in VALID_SUPPORT_TYPES:
            anomalies.append(
                {
                    "kind": "invalid_support_type",
                    "evidence_id": eid,
                    "term_id": ev.get("term_id"),
                    "detail": f"support_type={stype!r} not in {sorted(VALID_SUPPORT_TYPES)}",
                }
            )
        if not locator or locator.lower() in {"unknown", "n/a", "none", "tbd"}:
            anomalies.append(
                {
                    "kind": "missing_locator",
                    "evidence_id": eid,
                    "term_id": ev.get("term_id"),
                    "detail": f"locator={locator!r}",
                }
            )
        if sid not in source_ids:
            anomalies.append(
                {
                    "kind": "missing_source",
                    "evidence_id": eid,
                    "term_id": ev.get("term_id"),
                    "detail": f"source_id={sid!r} not found in sources.json",
                }
            )
        elif (sid, ex_id) not in excerpt_map:
            anomalies.append(
                {
                    "kind": "missing_excerpt",
                    "evidence_id": eid,
                    "term_id": ev.get("term_id"),
                    "detail": f"({sid!r}, {ex_id!r}) not found in sources.json",
                }
            )
        else:
            src_quote = normalize_text(str(excerpt_map[(sid, ex_id)].get("quote", "")))
            ev_quote = normalize_text(quote)
            if not ev_quote or ev_quote not in src_quote:
                anomalies.append(
                    {
                        "kind": "quote_mismatch_or_paraphrase",
                        "evidence_id": eid,
                        "term_id": ev.get("term_id"),
                        "detail": f"quote does not appear verbatim in {sid}/{ex_id}",
                    }
                )

    # Check existing terms for missing fields, broken evidence links, duplicates
    en_stem_to_ids: dict[str, list[str]] = {}
    zh_to_ids: dict[str, list[str]] = {}
    for term in existing_terms:
        tid = str(term.get("term_id", ""))
        missing_fields = [f for f in REQUIRED_TERM_FIELDS if f not in term]
        if missing_fields:
            anomalies.append(
                {
                    "kind": "missing_term_fields",
                    "term_id": tid,
                    "detail": f"missing fields: {missing_fields}",
                }
            )
        eids = term.get("evidence_ids") or []
        if not eids:
            anomalies.append(
                {
                    "kind": "no_evidence",
                    "term_id": tid,
                    "detail": "term has empty evidence_ids",
                }
            )
        for eid in eids:
            if eid not in ev_by_id:
                anomalies.append(
                    {
                        "kind": "broken_evidence_link",
                        "term_id": tid,
                        "detail": f"evidence_id={eid!r} missing in existing-evidence.json",
                    }
                )
        en_val = str(term.get("en", "")).strip()
        zh_val = str(term.get("zh", "")).strip()
        if en_val:
            en_stem_to_ids.setdefault(norm_en_stem(en_val), []).append(tid)
        if zh_val:
            zh_to_ids.setdefault(zh_val, []).append(tid)

    for stem, tids in en_stem_to_ids.items():
        if len(tids) > 1:
            anomalies.append(
                {
                    "kind": "potential_duplicate_en_form",
                    "term_ids": tids,
                    "detail": f"normalized en stem {stem!r} shared by {tids}",
                }
            )
    for zh_val, tids in zh_to_ids.items():
        if len(tids) > 1:
            anomalies.append(
                {
                    "kind": "potential_duplicate_zh_form",
                    "term_ids": tids,
                    "detail": f"zh {zh_val!r} shared by {tids}",
                }
            )

    # Inspect change requests
    change_requests: list[dict[str, Any]] = []
    if cr_path and cr_path.exists():
        change_requests = extract_list(
            load_json(cr_path), "change_requests", "requests", "items"
        )

    return {
        "case_id": case_id,
        "mode": mode,
        "domain": domain,
        "subfield": subfield,
        "scope": scope,
        "target_term_count": target_term_count,
        "network_policy": network_policy,
        "paths": {
            "input": str(input_path),
            "source_index": str(source_path) if source_path else None,
            "existing_library": str(lib_path) if lib_path else None,
            "evidence_file": str(ev_path) if ev_path else None,
            "change_requests": str(cr_path) if cr_path else None,
        },
        "sources_summary": {
            "source_entries": len(sources),
            "unique_work_ids": len(work_to_sources),
            "duplicate_work_ids": duplicate_works,
            "total_excerpts": len(excerpt_map),
            "source_cards_files": source_card_count,
            "inaccessible_or_limited": inaccessible_sources,
        },
        "brief_topics_count": len(brief_topics),
        "existing_library_summary": {
            "term_count": len(existing_terms),
            "term_ids": [str(t.get("term_id", "")) for t in existing_terms],
            "evidence_count": len(existing_evidence),
        },
        "anomalies": anomalies,
        "change_requests": change_requests,
    }


def format_report(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append(
        f"=== W01 Baseline Inspection: {report['case_id']} (mode={report['mode']}) ==="
    )
    lines.append(f"Domain / Subfield : {report['domain']} / {report['subfield']}")
    lines.append(f"Scope             : {', '.join(report['scope'])}")
    lines.append(
        f"Target / Network  : target={report['target_term_count']} | network_policy={report['network_policy']}"
    )
    ss = report["sources_summary"]
    lines.append(
        f"Sources           : {ss['source_entries']} entries ({ss['unique_work_ids']} unique work_id), "
        f"{ss['total_excerpts']} excerpts, {ss['source_cards_files']} source-cards (view only, do not double-count)"
    )
    if ss["duplicate_work_ids"]:
        lines.append(f"  [!] Same-paper duplicate work_id: {ss['duplicate_work_ids']}")
    if ss["inaccessible_or_limited"]:
        lines.append(
            f"  [!] Inaccessible/limited sources: {ss['inaccessible_or_limited']}"
        )
    if report["brief_topics_count"]:
        lines.append(f"Brief Topics      : {report['brief_topics_count']}")

    el = report["existing_library_summary"]
    if el["term_count"] or el["evidence_count"]:
        lines.append(
            f"Existing Library  : {el['term_count']} terms {el['term_ids']}, {el['evidence_count']} evidence rows"
        )
    if report["anomalies"]:
        lines.append(f"Detected Anomalies ({len(report['anomalies'])}):")
        for idx, a in enumerate(report["anomalies"], 1):
            lines.append(f"  {idx}. [{a['kind']}] {a['detail']}")
    else:
        lines.append("Detected Anomalies: 0")

    crs = report["change_requests"]
    if crs:
        lines.append(f"Change Requests ({len(crs)}):")
        for idx, cr in enumerate(crs, 1):
            rid = cr.get("request_id") or cr.get("id") or f"CR-{idx}"
            action = cr.get("action") or cr.get("type") or "unspecified"
            desc = cr.get("description") or cr.get("summary") or cr.get("detail") or ""
            lines.append(f"  {idx}. [{rid}] ({action}) {desc}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Inspect W01 terminology case inputs and print baseline diagnosis."
    )
    parser.add_argument("--input", required=True, help="Path to case input.json")
    parser.add_argument(
        "--report-json",
        default=None,
        help="Optional path to write machine-readable baseline JSON report",
    )
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"ERROR: input.json not found: {input_path}", file=sys.stderr)
        return 1

    report = inspect_case(input_path)
    print(format_report(report))

    if args.report_json:
        out_path = Path(args.report_json)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
