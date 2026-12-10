#!/usr/bin/env python3
"""Step 3: Materialize standard W01 UTF-8 deliverables and raw/ snapshots.

Zero external dependencies (Python standard library only).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path.write_text(text, encoding="utf-8")


def resolve_rel(base_dir: Path, rel_path: str | None) -> Path | None:
    if not rel_path:
        return None
    p = Path(rel_path)
    return p if p.is_absolute() else (base_dir / p).resolve()


def extract_sources(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("sources"), list):
        return data["sources"]
    return []


def build_summary_md(
    cfg: dict[str, Any],
    terms: list[dict[str, Any]],
    pending: list[dict[str, Any]],
    sources: list[dict[str, Any]],
    evidence: list[dict[str, Any]],
    changes: list[dict[str, Any]],
    run_log: dict[str, Any],
    extra_notes: list[str],
) -> str:
    unique_works = {str(s.get("work_id") or s.get("source_id")) for s in sources}
    lines: list[str] = [
        f"# Terminology Run Summary — {cfg.get('case_id', 'UNKNOWN')} ({cfg.get('mode', 'build')})",
        "",
        "## Overview",
        f"- **Case**: {cfg.get('case_id', '')} — {cfg.get('title', '')}",
        f"- **Mode**: `{cfg.get('mode', '')}`",
        f"- **Domain / Subfield**: {cfg.get('domain', '')} / {cfg.get('subfield', '')}",
        f"- **Scope**: {', '.join(cfg.get('scope', []))}",
        f"- **Target Term Count**: {cfg.get('target_term_count', 'N/A')} (scope control, never padded)",
        f"- **Network Policy**: `{cfg.get('network_policy', 'offline_materials_only')}` (network_used=`{run_log.get('network_used', False)}`)",
        "",
        "## Counts",
        f"- Collected terms (`terms.json`): **{len(terms)}**",
        f"- Pending terms (`pending.json`): **{len(pending)}**",
        f"- Sources (`sources.json`): **{len(sources)}** entries (**{len(unique_works)}** unique `work_id`)",
        f"- Evidence records (`evidence.json`): **{len(evidence)}**",
        f"- Change records (`changes.json`): **{len(changes)}**",
        "",
        "## Collected Terms",
    ]
    if terms:
        lines.append("| term_id | zh | en | subfield | evidence_ids |")
        lines.append("|---|---|---|---|---|")
        for t in terms:
            eids = ", ".join(t.get("evidence_ids", []))
            lines.append(
                f"| `{t.get('term_id', '')}` | {t.get('zh', '')} | {t.get('en', '')} | {t.get('subfield', '')} | {eids} |"
            )
    else:
        lines.append("- None.")

    lines.extend(["", "## Pending Terms"])
    if pending:
        for p in pending:
            lines.append(
                f"- `{p.get('term_id', '')}` **{p.get('zh', '')}** / *{p.get('en', '')}*: {p.get('status_reason', '')}"
            )
    else:
        lines.append("- None (`pending.json` retained as valid empty array).")

    lines.extend(["", "## Key Changes & Provenance"])
    if changes:
        for ch in changes:
            target = f" -> `{ch['merged_into']}`" if ch.get("merged_into") else ""
            lines.append(
                f"- `{ch.get('change_id', '')}` [{ch.get('action', '')}] `{ch.get('term_id', '')}`{target}: {ch.get('reason', '')}"
            )
    else:
        lines.append("- None (`changes.json` retained as valid empty array).")

    lines.extend(["", "## Limitations & Unfinished Items"])
    limitations = run_log.get("limitations") or []
    if limitations:
        for lim in limitations:
            lines.append(f"- {lim}")
    else:
        lines.append("- Offline finite excerpts only; full papers are not distributed.")

    if extra_notes:
        lines.extend(["", "## Additional Notes"])
        for note in extra_notes:
            lines.append(f"- {note}")

    return "\n".join(lines) + "\n"


def _is_safe_relative_output(base_dir: Path, rel_path: str | None) -> Path | None:
    """Resolve a safe relative output_directory inside base_dir (no '..' escape, not materials/)."""
    if not rel_path or not isinstance(rel_path, str):
        return None
    p = Path(rel_path)
    if p.is_absolute() or ".." in p.parts:
        return None
    resolved = (base_dir / p).resolve()
    materials_dir = (base_dir / "materials").resolve()
    if resolved == materials_dir or materials_dir in resolved.parents:
        return None
    if base_dir.resolve() not in resolved.parents and resolved != base_dir.resolve():
        return None
    return resolved


def _write_deliverable_bundle(
    target_dir: Path,
    draft: dict[str, Any],
    terms_payload: dict[str, Any],
    pending_payload: dict[str, Any],
    sources_payload: dict[str, Any],
    evidence_payload: dict[str, Any],
    changes_payload: dict[str, Any],
    run_log_payload: dict[str, Any],
    summary_md: str,
) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = target_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    # Save automatic raw snapshots
    write_json(raw_dir / "draft.raw.json", draft)
    write_json(raw_dir / "terms.raw.json", terms_payload)
    write_json(raw_dir / "pending.raw.json", pending_payload)
    write_json(raw_dir / "evidence.raw.json", evidence_payload)
    write_json(raw_dir / "changes.raw.json", changes_payload)

    # Write final 7 deliverables
    write_json(target_dir / "terms.json", terms_payload)
    write_json(target_dir / "pending.json", pending_payload)
    write_json(target_dir / "sources.json", sources_payload)
    write_json(target_dir / "evidence.json", evidence_payload)
    write_json(target_dir / "changes.json", changes_payload)
    write_json(target_dir / "run-log.json", run_log_payload)
    (target_dir / "summary.md").write_text(summary_md, encoding="utf-8")


def materialize_outputs(
    input_path: Path,
    draft_path: Path,
    output_dir: Path | None = None,
    mirror_dir: Path | None = None,
    enable_auto_mirror: bool = True,
    verification_passed: bool = False,
) -> Path:
    input_path = input_path.resolve()
    base_dir = input_path.parent
    cfg = load_json(input_path)
    draft = load_json(draft_path.resolve())

    declared_out = _is_safe_relative_output(base_dir, cfg.get("output_directory"))
    if output_dir is None:
        out_rel = cfg.get("output_directory") or f"outputs/{cfg.get('case_id', 'case')}"
        out_dir = resolve_rel(base_dir, str(out_rel))
        assert out_dir is not None
    else:
        out_dir = output_dir.resolve()

    # Safety guard: never write directly into input materials directory
    materials_dir = (base_dir / "materials").resolve()
    if out_dir == materials_dir or materials_dir in out_dir.parents:
        raise ValueError(f"Refusing to overwrite input materials directory: {out_dir}")

    # Resolve sources (record provenance if draft overrides input source_index)
    sources_overridden = "sources" in draft and isinstance(draft["sources"], list)
    if sources_overridden:
        sources = draft["sources"]
    else:
        src_path = resolve_rel(base_dir, cfg.get("source_index"))
        sources = extract_sources(load_json(src_path)) if (src_path and src_path.exists()) else []

    lib_version = str(draft.get("library_version") or "1.0.0")
    terms = list(draft.get("terms") or [])
    pending = list(draft.get("pending") or [])
    evidence = list(draft.get("evidence") or [])
    changes = list(draft.get("changes") or [])

    terms_payload = {
        "library_version": lib_version,
        "case_id": cfg.get("case_id", ""),
        "domain": cfg.get("domain", ""),
        "subfield": cfg.get("subfield", ""),
        "terms": terms,
    }
    pending_payload = {
        "library_version": lib_version,
        "case_id": cfg.get("case_id", ""),
        "terms": pending,
    }
    sources_payload = {"sources": sources}
    evidence_payload = {"evidence": evidence}
    changes_payload = {"changes": changes}

    # Determine optional dual-path mirror target
    mirror_target: Path | None = None
    if mirror_dir is not None:
        cand = mirror_dir.resolve()
        if cand != out_dir and cand != materials_dir and materials_dir not in cand.parents:
            mirror_target = cand
    elif enable_auto_mirror and declared_out is not None and declared_out != out_dir:
        mirror_target = declared_out

    # Build run-log.json
    draft_log = draft.get("run_log") if isinstance(draft.get("run_log"), dict) else {}
    network_policy = str(cfg.get("network_policy", "offline_materials_only"))
    network_used = draft_log.get("network_used")
    reported_tools = draft_log.get("tools")
    actual_tools = list(reported_tools) if isinstance(reported_tools, list) else []
    if "build_outputs.py" not in actual_tools:
        actual_tools.append("build_outputs.py")
    if verification_passed and "verify_terminology.py" not in actual_tools:
        actual_tools.append("verify_terminology.py")
    now_iso = utc_now_iso()
    unique_works = {str(s.get("work_id") or s.get("source_id")) for s in sources}

    run_log_payload = {
        "case_id": cfg.get("case_id", ""),
        "mode": cfg.get("mode", "build"),
        "domain": cfg.get("domain", ""),
        "subfield": cfg.get("subfield", ""),
        "model": str(draft_log.get("model") or "recorded-at-runtime"),
        "tools": actual_tools,
        "draft_tools_reported": isinstance(reported_tools, list),
        "network_policy": network_policy,
        "network_used": network_used,
        "started_at": str(draft_log.get("started_at") or now_iso),
        "finished_at": str(draft_log.get("finished_at") or now_iso),
        "input_files": {
            "input": str(input_path),
            "source_index": cfg.get("source_index"),
            "existing_library": cfg.get("existing_library"),
            "evidence_file": cfg.get("evidence_file"),
            "change_requests": cfg.get("change_requests"),
        },
        "output_directory": str(out_dir),
        "mirror_directory": str(mirror_target) if mirror_target else None,
        "mirror_status": "pending" if mirror_target else "not_needed",
        "output_files": [
            "terms.json",
            "pending.json",
            "sources.json",
            "evidence.json",
            "changes.json",
            "run-log.json",
            "summary.md",
        ],
        "raw_snapshot_dir": "raw",
        "sources_overridden_from_draft": sources_overridden,
        "human_revisions": list(draft_log.get("human_revisions") or []),
        "counts": {
            "collected_terms": len(terms),
            "pending_terms": len(pending),
            "source_entries": len(sources),
            "unique_work_ids": len(unique_works),
            "evidence_records": len(evidence),
            "change_records": len(changes),
        },
        "limitations": list(
            draft_log.get("limitations")
            or [
                "Offline finite excerpts only; full copyrighted papers are not distributed.",
                "Status 'collected' reflects organizer curation, not third-party peer review.",
            ]
        ),
    }

    extra_notes = [str(n) for n in (draft.get("summary_notes") or [])]
    summary_md = build_summary_md(
        cfg, terms, pending, sources, evidence, changes, run_log_payload, extra_notes
    )

    # Attempt dual-path mirror first so run-log records exact mirror_status
    if mirror_target is not None:
        try:
            run_log_payload["mirror_status"] = "synced"
            _write_deliverable_bundle(
                mirror_target,
                draft,
                terms_payload,
                pending_payload,
                sources_payload,
                evidence_payload,
                changes_payload,
                run_log_payload,
                summary_md,
            )
        except OSError:
            run_log_payload["mirror_status"] = "skipped_readonly"

    _write_deliverable_bundle(
        out_dir,
        draft,
        terms_payload,
        pending_payload,
        sources_payload,
        evidence_payload,
        changes_payload,
        run_log_payload,
        summary_md,
    )

    return out_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write standard W01 UTF-8 deliverable files and raw/ snapshots."
    )
    parser.add_argument("--input", required=True, help="Path to case input.json")
    parser.add_argument("--draft", required=True, help="Path to candidate draft.json")
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Primary output directory (defaults to input.json output_directory)",
    )
    parser.add_argument(
        "--mirror-dir",
        default=None,
        help="Optional explicit mirror output directory for dual-path alignment",
    )
    parser.add_argument(
        "--no-mirror",
        action="store_true",
        help="Disable automatic mirroring to input.json output_directory",
    )
    parser.add_argument(
        "--result-path",
        type=Path,
        help="If supplied, verify outputs and emit result.json at this path",
    )
    parser.add_argument("--case-json", type=Path, default=Path("/input/case.json"))
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    draft_path = Path(args.draft)
    if args.result_path is not None:
        from verify_terminology import main as verify
        from write_result import main as write_result

        # A rejected draft must leave previously verified outputs and mirrors intact.
        with TemporaryDirectory(prefix="w01-verify-") as staging:
            staged = materialize_outputs(input_path, draft_path, Path(staging), enable_auto_mirror=False)
            if verify(["--input", args.input, "--output-dir", str(staged)]) != 0:
                return 1

    out_dir = materialize_outputs(
        input_path,
        draft_path,
        Path(args.output_dir) if args.output_dir else None,
        Path(args.mirror_dir) if args.mirror_dir else None,
        enable_auto_mirror=not args.no_mirror,
        verification_passed=args.result_path is not None,
    )
    print(f"OK: materialized 7 deliverables + raw/ snapshots into {out_dir}")
    if args.result_path is not None:
        common_args = ["--input", args.input, "--output-dir", str(out_dir)]
        return write_result(
            [*common_args, "--case-json", str(args.case_json), "--result-path", str(args.result_path)]
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
