#!/usr/bin/env python3
"""Step 1.5: Deterministic candidate extraction & pre-audit assistant for W01.

Supports all three modes using Python standard library only (zero external deps):
- audit:    detects non-verbatim quotes, keyword-only mislabeled as definition,
            same-work_id pseudo-independent evidence, missing usage_boundary /
            aliases / locator / illegal support_type, and suspicious concept conflations.
- build:    scans sources.json excerpts for bilingual parenthetical pairs,
            abbreviation patterns, and scope cues, emitting candidate terms &
            evidence with exact verbatim quote, source_id, excerpt_id, locator.
- maintain: runs legacy pre-audit and builds a change_requests before/after
            skeleton preserving all legacy term_ids and merged_into lineage.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

VALID_SUPPORT_TYPES = {"term_usage", "definition", "bilingual_mapping"}

# Curated scientific concept pairs that must NOT be conflated or cross-mapped
ANTI_CONFLATION_PAIRS: tuple[tuple[tuple[str, ...], tuple[str, ...], str], ...] = (
    (
        ("总孔容", "孔容", "total pore volume", "pore volume"),
        ("比表面积", "表面积", "specific surface area", "bet surface area"),
        "总孔容 (total pore volume) vs 比表面积 (specific surface area)",
    ),
    (
        ("孔径分布", "pore size distribution", "psd"),
        ("孔宽", "孔径", "pore width", "pore diameter"),
        "孔径分布 (pore size distribution) vs 单一孔宽 (pore width)",
    ),
    (
        ("吸附等温线", "adsorption isotherm"),
        ("回滞环", "滞后环", "hysteresis loop", "adsorption hysteresis"),
        "吸附等温线 (adsorption isotherm) vs 回滞环 (hysteresis loop)",
    ),
    (
        ("微孔", "micropore", "micropores"),
        ("介孔", "mesopore", "mesopores"),
        "微孔 (micropore <2 nm) vs 介孔 (mesopore 2-50 nm)",
    ),
)

KEYWORD_ONLY_PATTERNS = (
    re.compile(r"^\s*(关键词|关键字|keywords?)\s*[:：]", re.IGNORECASE),
)

DEFINITION_CUES = (
    "指",
    "定义为",
    "是指",
    "通常由",
    "记录",
    "表示",
    "pores of",
    "is defined as",
    "defined as",
    "describes",
    "refers to",
    "procedure for evaluating",
    "is the",
)

# Bilingual parenthetical extraction: e.g. "微孔（micropore）" or "比表面积 (specific surface area, SSA)"
ZH_EN_PAREN_RE = re.compile(
    r"([\u4e00-\u9fff]{2,12})\s*[（(]\s*([A-Za-z][A-Za-z0-9\-\s/,]{2,55}?)\s*[）)]"
)
# English term with abbreviation: e.g. "pore size distribution (PSD)"
EN_ABBR_RE = re.compile(
    r"\b([A-Za-z][a-z]+(?:\s+[a-z]+){1,4})\s*\(([A-Z]{2,6})\)"
)
# English colon definition: e.g. "micropores: pores of internal width less than 2 nm"
EN_COLON_DEF_RE = re.compile(
    r"\b([A-Za-z][A-Za-z\-\s]{2,32}):\s*([^.;]{10,140})"
)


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


def is_keyword_only_quote(quote: str) -> bool:
    norm = normalize_text(quote)
    if any(p.search(norm) for p in KEYWORD_ONLY_PATTERNS):
        return True
    # Short semicolon/comma list with no definition verb
    lower = norm.lower()
    if len(norm) < 40 and ((";" in norm or "；" in norm) and not any(c in lower for c in DEFINITION_CUES)):
        return True
    return False


def has_definition_cue(quote: str) -> bool:
    lower = normalize_text(quote).lower()
    return any(cue in lower for cue in DEFINITION_CUES)


def _match_concept_sides(
    text: str, group_a: tuple[str, ...], group_b: tuple[str, ...]
) -> tuple[bool, bool]:
    """Match concept tokens with longest-match span precedence within a single field."""
    if not text:
        return False, False
    candidates: list[tuple[int, int, str]] = []
    for side, group in (("a", group_a), ("b", group_b)):
        for tok in group:
            if tok.isascii():
                pattern = re.compile(rf"(?<![a-z0-9]){re.escape(tok)}(?![a-z0-9])")
                for m in pattern.finditer(text):
                    candidates.append((m.start(), m.end(), side))
            else:
                start = 0
                while True:
                    idx = text.find(tok, start)
                    if idx == -1:
                        break
                    candidates.append((idx, idx + len(tok), side))
                    start = idx + 1

    # Longest span wins; ignore any shorter token overlapping an already-accepted span
    candidates.sort(key=lambda item: (-(item[1] - item[0]), item[0]))
    accepted: list[tuple[int, int, str]] = []
    for s, e, side in candidates:
        if any(not (e <= as_ or s >= ae) for as_, ae, _ in accepted):
            continue
        accepted.append((s, e, side))

    has_a = any(side == "a" for _, _, side in accepted)
    has_b = any(side == "b" for _, _, side in accepted)
    return has_a, has_b


def detect_conflation_or_mismatch(term: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    zh = str(term.get("zh", "")).lower()
    en = str(term.get("en", "")).lower()
    aliases = [str(a).lower() for a in (term.get("aliases") or [])]

    for group_a, group_b, label in ANTI_CONFLATION_PAIRS:
        zh_a, zh_b = _match_concept_sides(zh, group_a, group_b)
        en_a, en_b = _match_concept_sides(en, group_a, group_b)
        alias_hits = [_match_concept_sides(a, group_a, group_b) for a in aliases]
        hit_a = zh_a or en_a or any(a for a, _ in alias_hits)
        hit_b = zh_b or en_b or any(b for _, b in alias_hits)
        if hit_a and hit_b:
            if (zh_a and en_b) or (zh_b and en_a):
                warnings.append(f"concept_mismatch between zh and en: {label}")
            else:
                warnings.append(f"suspicious_forced_conflation: {label}")
    return warnings


def precheck_audit(
    terms: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
    sources: list[dict[str, Any]],
) -> dict[str, Any]:
    source_to_work: dict[str, str] = {}
    excerpt_map: dict[tuple[str, str], dict[str, Any]] = {}
    for src in sources:
        sid = str(src.get("source_id", ""))
        wid = str(src.get("work_id") or sid)
        if sid:
            source_to_work[sid] = wid
        for ex in src.get("excerpts") or []:
            ex_id = str(ex.get("excerpt_id", ""))
            if sid and ex_id:
                excerpt_map[(sid, ex_id)] = ex

    ev_by_id = {str(e.get("evidence_id", "")): e for e in evidence if e.get("evidence_id")}
    defects: list[dict[str, Any]] = []

    # 1. Evidence-level checks
    for ev in evidence:
        eid = str(ev.get("evidence_id", ""))
        tid = str(ev.get("term_id", ""))
        sid = str(ev.get("source_id", ""))
        ex_id = str(ev.get("excerpt_id", ""))
        quote = str(ev.get("quote", ""))
        locator = str(ev.get("locator", "")).strip()
        stype = str(ev.get("support_type", ""))

        if stype not in VALID_SUPPORT_TYPES:
            defects.append(
                {
                    "category": "illegal_support_type",
                    "term_id": tid,
                    "evidence_id": eid,
                    "detail": f"support_type={stype!r} not in {sorted(VALID_SUPPORT_TYPES)}",
                    "suggested_action": "Replace with term_usage, definition, or bilingual_mapping.",
                }
            )
        if not locator or locator.lower() in {"unknown", "n/a", "none", "tbd"}:
            ex = excerpt_map.get((sid, ex_id))
            hint = f"Use exact locator {ex.get('locator')!r}" if ex and ex.get("locator") else "Provide exact section/page locator or demote."
            defects.append(
                {
                    "category": "missing_locator",
                    "term_id": tid,
                    "evidence_id": eid,
                    "detail": f"locator={locator!r} is missing or vague",
                    "suggested_action": hint,
                }
            )

        ex = excerpt_map.get((sid, ex_id))
        if ex is None:
            defects.append(
                {
                    "category": "missing_source_or_excerpt",
                    "term_id": tid,
                    "evidence_id": eid,
                    "detail": f"({sid!r}, {ex_id!r}) does not exist in sources.json",
                    "suggested_action": "Re-link to real excerpt or demote term to pending.",
                }
            )
        else:
            src_q = normalize_text(str(ex.get("quote", "")))
            ev_q = normalize_text(quote)
            if not ev_q or ev_q not in src_q:
                defects.append(
                    {
                        "category": "non_verbatim_or_paraphrase_quote",
                        "term_id": tid,
                        "evidence_id": eid,
                        "detail": f"quote does not appear verbatim in {sid}/{ex_id}",
                        "suggested_action": f"Replace quote with verbatim substring of {sid}/{ex_id} or demote.",
                        "source_excerpt_quote": src_q,
                    }
                )
            elif is_keyword_only_quote(ev_q) and stype == "definition":
                defects.append(
                    {
                        "category": "keyword_only_mislabeled_as_definition",
                        "term_id": tid,
                        "evidence_id": eid,
                        "detail": f"quote in {sid}/{ex_id} is keyword-only but labeled support_type='definition'",
                        "suggested_action": "Downgrade support_type to 'term_usage' and demote term to pending unless another definition excerpt exists.",
                    }
                )

    # 2. Term-level checks
    for term in terms:
        tid = str(term.get("term_id", ""))
        status = str(term.get("status", ""))
        eids = term.get("evidence_ids") or []

        if not str(term.get("usage_boundary", "")).strip():
            defects.append(
                {
                    "category": "missing_usage_boundary",
                    "term_id": tid,
                    "detail": "usage_boundary is empty",
                    "suggested_action": "Add explicit conceptual/operational usage boundary.",
                }
            )
        if not isinstance(term.get("aliases"), list):
            defects.append(
                {
                    "category": "missing_or_invalid_aliases",
                    "term_id": tid,
                    "detail": "aliases must be a list",
                    "suggested_action": "Set aliases to a list of strings (may be empty []).",
                }
            )

        # Check conflation / zh-en mismatch
        for w in detect_conflation_or_mismatch(term):
            defects.append(
                {
                    "category": "concept_conflation_or_mismatch",
                    "term_id": tid,
                    "detail": w,
                    "suggested_action": "Fix bilingual mapping or split distinct concepts; record before/after in changes.json.",
                }
            )

        # Check keyword-only collected term & same-work_id double-counting
        linked_evs = [ev_by_id[eid] for eid in eids if eid in ev_by_id]
        if status == "collected" and not linked_evs:
            defects.append(
                {
                    "category": "collected_without_evidence",
                    "term_id": tid,
                    "detail": "status='collected' but has no valid linked evidence",
                    "suggested_action": "Demote to pending.json with status_reason='missing: ...'.",
                }
            )
        elif status == "collected":
            has_def_or_bilingual = any(
                e.get("support_type") in {"definition", "bilingual_mapping"}
                and not is_keyword_only_quote(str(e.get("quote", "")))
                for e in linked_evs
            )
            if not has_def_or_bilingual:
                defects.append(
                    {
                        "category": "keyword_only_collected_term",
                        "term_id": tid,
                        "detail": "collected term only has term_usage/keyword evidence, no verified definition",
                        "suggested_action": "Add real definition excerpt or demote to pending.json.",
                    }
                )

        # Same work_id pseudo-independent evidence check
        work_sources: dict[str, set[str]] = {}
        for ev in linked_evs:
            sid = str(ev.get("source_id", ""))
            wid = source_to_work.get(sid, sid)
            work_sources.setdefault(wid, set()).add(sid)
        for wid, sids in work_sources.items():
            if len(sids) > 1:
                defects.append(
                    {
                        "category": "same_work_id_duplicate_evidence",
                        "term_id": tid,
                        "detail": f"term cites multiple source_ids {sorted(sids)} sharing same work_id={wid!r}",
                        "suggested_action": "Note in concept_note/summary that these are one paper, not independent confirmations.",
                    }
                )

    return {
        "defect_count": len(defects),
        "defects": defects,
    }


def precheck_build(
    cfg: dict[str, Any],
    sources: list[dict[str, Any]],
) -> dict[str, Any]:
    candidates: list[dict[str, Any]] = []
    candidate_evidence: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    ev_seq = 1
    term_seq = 1

    default_subfield = (cfg.get("scope") or [cfg.get("subfield", "")])[0]

    for src in sources:
        sid = str(src.get("source_id", ""))
        wid = str(src.get("work_id") or sid)
        access_status = str(src.get("access_status", "available"))
        for ex in src.get("excerpts") or []:
            ex_id = str(ex.get("excerpt_id", ""))
            raw_quote = str(ex.get("quote", ""))
            quote = normalize_text(raw_quote)
            locator = str(ex.get("locator", "")).strip()
            if not quote:
                continue

            kw_only = is_keyword_only_quote(quote)
            is_def = (not kw_only) and has_definition_cue(quote)

            # 1. Extract Chinese(English) bilingual pairs
            for m in ZH_EN_PAREN_RE.finditer(quote):
                zh = m.group(1).strip()
                en_raw = m.group(2).strip()
                parts = [p.strip() for p in re.split(r"[,;/]", en_raw) if p.strip()]
                en = parts[0]
                aliases = parts[1:] if len(parts) > 1 else []
                key = en.lower()
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                tid = f"T{term_seq:03d}"
                eid = f"E{ev_seq:03d}"
                term_seq += 1
                ev_seq += 1
                stype = "definition" if is_def else "bilingual_mapping"
                status = "collected" if (is_def and access_status == "available") else "pending"
                candidates.append(
                    {
                        "term_id": tid,
                        "zh": zh,
                        "en": en,
                        "subfield": default_subfield,
                        "definition": quote if is_def else "",
                        "usage_boundary": "",
                        "aliases": aliases,
                        "evidence_ids": [eid],
                        "status": status,
                        "status_reason": (
                            f"Auto-extracted bilingual pair from {sid}/{ex_id} (review boundary & definition)."
                            if status == "collected"
                            else f"Needs verification: access_status={access_status}, kw_only={kw_only}."
                        ),
                    }
                )
                candidate_evidence.append(
                    {
                        "evidence_id": eid,
                        "term_id": tid,
                        "source_id": sid,
                        "work_id": wid,
                        "excerpt_id": ex_id,
                        "quote": quote,
                        "locator": locator,
                        "support_type": stype,
                        "concept_note": f"Auto-extracted verbatim bilingual excerpt from {sid}/{ex_id}.",
                    }
                )

            # 2. Extract English abbreviation patterns e.g. pore size distribution (PSD)
            for m in EN_ABBR_RE.finditer(quote):
                en = m.group(1).strip()
                abbr = m.group(2).strip()
                key = en.lower()
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                tid = f"T{term_seq:03d}"
                eid = f"E{ev_seq:03d}"
                term_seq += 1
                ev_seq += 1
                candidate_evidence.append(
                    {
                        "evidence_id": eid,
                        "term_id": tid,
                        "source_id": sid,
                        "work_id": wid,
                        "excerpt_id": ex_id,
                        "quote": quote,
                        "locator": locator,
                        "support_type": "definition" if is_def else "term_usage",
                        "concept_note": f"Auto-extracted EN+abbr ({abbr}) verbatim excerpt from {sid}/{ex_id}.",
                    }
                )
                candidates.append(
                    {
                        "term_id": tid,
                        "zh": "",
                        "en": en,
                        "subfield": default_subfield,
                        "definition": quote if is_def else "",
                        "usage_boundary": "",
                        "aliases": [abbr],
                        "evidence_ids": [eid],
                        "status": "pending",
                        "status_reason": "Auto-extracted English candidate; confirm Chinese counterpart & usage_boundary.",
                    }
                )

            # 3. Extract English colon definitions e.g. micropores: pores of ...
            for m in EN_COLON_DEF_RE.finditer(quote):
                en = m.group(1).strip()
                key = en.lower().rstrip("s")
                if key in seen_keys or en.lower() in seen_keys:
                    continue
                seen_keys.add(en.lower())
                tid = f"T{term_seq:03d}"
                eid = f"E{ev_seq:03d}"
                term_seq += 1
                ev_seq += 1
                sub_quote = normalize_text(m.group(0))
                candidate_evidence.append(
                    {
                        "evidence_id": eid,
                        "term_id": tid,
                        "source_id": sid,
                        "work_id": wid,
                        "excerpt_id": ex_id,
                        "quote": sub_quote,
                        "locator": locator,
                        "support_type": "definition",
                        "concept_note": f"Auto-extracted colon definition from {sid}/{ex_id}.",
                    }
                )
                candidates.append(
                    {
                        "term_id": tid,
                        "zh": "",
                        "en": en,
                        "subfield": default_subfield,
                        "definition": sub_quote,
                        "usage_boundary": "",
                        "aliases": [],
                        "evidence_ids": [eid],
                        "status": "pending",
                        "status_reason": "Auto-extracted English definition; pair with Chinese term if supported.",
                    }
                )

    return {
        "candidate_count": len(candidates),
        "candidates": candidates,
        "candidate_evidence": candidate_evidence,
    }


def precheck_maintain(
    terms: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
    sources: list[dict[str, Any]],
    change_requests: list[dict[str, Any]],
) -> dict[str, Any]:
    audit_part = precheck_audit(terms, evidence, sources)
    term_by_id = {str(t.get("term_id", "")): t for t in terms if t.get("term_id")}
    skeleton: list[dict[str, Any]] = []

    for idx, cr in enumerate(change_requests, 1):
        rid = str(cr.get("request_id") or cr.get("id") or f"CR-{idx:02d}")
        action = str(cr.get("action") or cr.get("type") or "revise")
        desc = str(cr.get("description") or cr.get("summary") or cr.get("detail") or "")
        # Try to detect referenced legacy term_ids in request text or explicit fields
        mentioned_ids = re.findall(r"\bT\d{3,}\b", desc)
        target_tid = str(cr.get("term_id") or (mentioned_ids[0] if mentioned_ids else f"TODO_TERM_{idx:02d}"))
        before_obj = term_by_id.get(target_tid)

        entry: dict[str, Any] = {
            "change_id": f"CHG-{idx:03d}",
            "request_id": rid,
            "term_id": target_tid,
            "action": action,
            "actor": "agent",
            "before": before_obj if action != "add" else None,
            "after": {"TODO": "fill verified after-state"},
            "reason": f"[{rid}] {desc}",
            "evidence_ids": [],
        }
        if action == "merge":
            merged_into = str(cr.get("merged_into") or (mentioned_ids[1] if len(mentioned_ids) > 1 else "TODO_TARGET_ID"))
            entry["merged_into"] = merged_into
        skeleton.append(entry)

    return {
        "legacy_term_ids": list(term_by_id.keys()),
        "audit_precheck": audit_part,
        "changes_skeleton": skeleton,
    }


def run_precheck(input_path: Path) -> dict[str, Any]:
    input_path = input_path.resolve()
    base_dir = input_path.parent
    cfg = load_json(input_path)
    mode = str(cfg.get("mode", "build"))

    src_path = resolve_rel(base_dir, cfg.get("source_index"))
    lib_path = resolve_rel(base_dir, cfg.get("existing_library"))
    ev_path = resolve_rel(base_dir, cfg.get("evidence_file"))
    cr_path = resolve_rel(base_dir, cfg.get("change_requests"))

    sources = extract_list(load_json(src_path), "sources") if (src_path and src_path.exists()) else []
    terms = extract_list(load_json(lib_path), "terms") if (lib_path and lib_path.exists()) else []
    evidence = extract_list(load_json(ev_path), "evidence") if (ev_path and ev_path.exists()) else []
    crs = (
        extract_list(load_json(cr_path), "change_requests", "requests", "items")
        if (cr_path and cr_path.exists())
        else []
    )

    result: dict[str, Any] = {
        "case_id": str(cfg.get("case_id", "UNKNOWN")),
        "mode": mode,
    }
    if mode == "audit":
        result["audit"] = precheck_audit(terms, evidence, sources)
    elif mode == "build":
        result["build"] = precheck_build(cfg, sources)
    elif mode == "maintain":
        result["maintain"] = precheck_maintain(terms, evidence, sources, crs)
    else:
        result["build"] = precheck_build(cfg, sources)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Step 1.5 deterministic pre-audit & verbatim candidate extractor for W01."
    )
    parser.add_argument("--input", required=True, help="Path to case input.json")
    parser.add_argument("--out-json", default=None, help="Optional path to write precheck JSON")
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"ERROR: input.json not found: {input_path}", file=sys.stderr)
        return 1

    res = run_precheck(input_path)
    if args.out_json:
        out_p = Path(args.out_json)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(
            json.dumps(res, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )

    mode = res["mode"]
    if mode == "audit":
        d_count = res["audit"]["defect_count"]
        print(f"PRECHECK [audit] {res['case_id']}: detected {d_count} defect(s).")
        for idx, d in enumerate(res["audit"]["defects"], 1):
            print(f"  {idx}. [{d['category']}] term={d.get('term_id')} | {d['detail']}")
    elif mode == "build":
        c_count = res["build"]["candidate_count"]
        print(f"PRECHECK [build] {res['case_id']}: extracted {c_count} verbatim candidate(s).")
        for c in res["build"]["candidates"]:
            print(f"  - {c['term_id']}: {c['zh'] or '(zh TBD)'} / {c['en']} [{c['status']}] ev={c['evidence_ids']}")
    elif mode == "maintain":
        m = res["maintain"]
        print(
            f"PRECHECK [maintain] {res['case_id']}: {len(m['legacy_term_ids'])} legacy term_ids, "
            f"{m['audit_precheck']['defect_count']} legacy defect(s), "
            f"{len(m['changes_skeleton'])} change skeleton(s)."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
