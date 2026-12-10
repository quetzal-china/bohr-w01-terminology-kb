"""Symmetric checks for the supplemental offline comparison. Python stdlib only."""
import argparse
from collections import Counter
import json
from pathlib import Path

EXPECTED = ("terms.json", "pending.json", "sources.json", "evidence.json",
            "changes.json", "run-log.json", "summary.md")
TERM_FIELDS = ("term_id", "zh", "en", "subfield", "definition", "usage_boundary",
               "aliases", "evidence_ids", "status", "status_reason")
SUPPORT_TYPES = {"definition", "term_usage", "bilingual_mapping"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def duplicates(values):
    return sorted(key for key, count in Counter(values).items() if count > 1)


def normalize(text):
    return " ".join(text.split()) if isinstance(text, str) else ""


def score(original_sources, output):
    missing = [name for name in EXPECTED if not (output / name).is_file()]
    if missing:
        return {"missing_files": missing, "evaluated": False}

    terms = load(output / "terms.json")["terms"]
    pending = load(output / "pending.json")["terms"]
    evidence = load(output / "evidence.json")["evidence"]
    sources = load(output / "sources.json")["sources"]
    original_sources = {source["source_id"]: source for source in original_sources}
    excerpts = {(sid, entry["excerpt_id"]): entry for sid, source in original_sources.items()
                for entry in source.get("excerpts", [])}
    evidence_ids = {row["evidence_id"]: row for row in evidence}
    all_terms = {row["term_id"]: row for row in terms + pending}
    issues = []
    quote_match = 0
    for row in evidence:
        uid = row["evidence_id"]
        anchor = excerpts.get((row["source_id"], row["excerpt_id"]))
        quote = normalize(row.get("quote"))
        if anchor and quote and quote in normalize(anchor["quote"]):
            quote_match += 1
        else:
            issues.append(["quote_or_anchor", uid])
        if anchor and normalize(anchor["locator"]) != normalize(row.get("locator")):
            issues.append(["locator_not_exact", uid])
        if row["term_id"] not in all_terms:
            issues.append(["unknown_evidence_term", uid])
        if row.get("support_type") not in SUPPORT_TYPES:
            issues.append(["unknown_support_type", uid])

    for status, rows in [("collected", terms), ("pending", pending)]:
        for term in rows:
            tid = term["term_id"]
            for field in TERM_FIELDS:
                if field not in term:
                    issues.append(["missing_term_field", tid, field])
            if term.get("status") != status:
                issues.append(["status_mismatch", tid])
            if status == "collected" and not term.get("evidence_ids"):
                issues.append(["unsupported_collected_term", tid])
            for eid in term.get("evidence_ids", []):
                if evidence_ids.get(eid, {}).get("term_id") != tid:
                    issues.append(["broken_term_evidence_link", tid, eid])

    output_source_ids = {row["source_id"] for row in sources}
    for row in evidence:
        if row["source_id"] not in output_source_ids:
            issues.append(["source_missing_from_output", row["evidence_id"]])
    for row in sources:
        if row.get("read_scope") not in {"excerpt_only", "unread"}:
            issues.append(["unsubstantiated_scope", row["source_id"]])
    return dict(evaluated=True, missing_files=[], collected=len(terms), pending=len(pending),
                quote_matches=quote_match, evidence_count=len(evidence),
                duplicate_term_ids=duplicates(row["term_id"] for row in terms + pending),
                duplicate_evidence_ids=duplicates(row["evidence_id"] for row in evidence),
                duplicate_source_ids=duplicates(row["source_id"] for row in sources),
                changes_count=len(load(output / "changes.json")["changes"]),
                raw_exists=(output / "raw").is_dir(), issues=issues)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_index", type=Path)
    parser.add_argument("output_dirs", nargs="+", type=Path)
    args = parser.parse_args()
    originals = load(args.source_index)["sources"]
    results = {directory.name: score(originals, directory) for directory in args.output_dirs}
    print(json.dumps(results, ensure_ascii=False, indent=2))

