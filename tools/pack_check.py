#!/usr/bin/env python3
"""Packaging & compliance checker for W01 skill directory (stdlib only)."""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent / "skill"
ALLOWED_EXTENSIONS = {
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".csv",
    ".tex",
    ".py",
    ".sh",
    ".js",
    ".html",
    ".css",
    ".svg",
}
REQUIRED_FILES = (
    "SKILL.md",
    "SUBMISSION.md",
    "GITHUB_URL.txt",
    "references/AUDIT_AND_SCHEMA_RULES.md",
    "scripts/inspect_terminology.py",
    "scripts/precheck_candidates.py",
    "scripts/build_outputs.py",
    "scripts/verify_terminology.py",
    "scripts/write_result.py",
)
SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"(?i)(api_key|secret_key|password|access_token)\s*[:=]\s*['\"][^'\"]{6,}['\"]"),
)


def check_frontmatter(skill_md: Path) -> list[str]:
    errs: list[str] = []
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) >= 220:
        errs.append(f"SKILL.md has {len(lines)} lines (must be < 220)")
    if not lines or lines[0].strip() != "---":
        errs.append("SKILL.md missing opening YAML frontmatter '---'")
        return errs
    try:
        end_idx = lines.index("---", 1)
    except ValueError:
        errs.append("SKILL.md missing closing YAML frontmatter '---'")
        return errs
    fm_block = "\n".join(lines[1:end_idx])
    if not re.search(r"^name:\s*\S+", fm_block, re.MULTILINE):
        errs.append("SKILL.md frontmatter missing 'name'")
    if not re.search(r"^description:\s*\S+", fm_block, re.MULTILINE):
        errs.append("SKILL.md frontmatter missing 'description'")
    return errs


def check_python_stdlib_only(py_path: Path) -> list[str]:
    errs: list[str] = []
    tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
    stdlib_names = set(sys.stdlib_module_names)
    local_names = {p.stem for p in py_path.parent.glob("*.py")}
    allowed_names = stdlib_names | local_names
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top == "cv2" or top not in allowed_names:
                    errs.append(f"{py_path.name}: disallowed non-stdlib import {alias.name!r}")
        elif isinstance(node, ast.ImportFrom) and node.module:
            top = node.module.split(".")[0]
            if top == "cv2" or top not in allowed_names:
                errs.append(f"{py_path.name}: disallowed non-stdlib import from {node.module!r}")
    return errs


def run_check(skill_dir: Path = SKILL_DIR) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not skill_dir.exists() or not skill_dir.is_dir():
        return False, [f"skill directory not found: {skill_dir}"]

    # 1. Required files
    for rel in REQUIRED_FILES:
        if not (skill_dir / rel).is_file():
            errors.append(f"Missing required file: skill/{rel}")

    # 2. Walk entire skill/ tree: forbid __pycache__, .pyc, binary files, secrets
    for path in skill_dir.rglob("*"):
        if path.name == "__pycache__" or "__pycache__" in path.parts:
            errors.append(f"Forbidden __pycache__ inside skill/: {path}")
            continue
        if path.is_dir():
            continue
        if path.suffix == ".pyc":
            errors.append(f"Forbidden .pyc file inside skill/: {path}")
            continue
        if path.name != "LICENSE" and path.suffix.lower() not in ALLOWED_EXTENSIONS:
            errors.append(f"Disallowed file type inside skill/: {path}")
            continue
        try:
            raw = path.read_bytes()
            if b"\x00" in raw:
                errors.append(f"Binary NUL byte detected in skill/: {path}")
                continue
            text = raw.decode("utf-8")
        except Exception as exc:
            errors.append(f"Non-UTF-8 file inside skill/: {path} ({exc})")
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"Potential secret/credential pattern in {path}")
        if path.suffix == ".py":
            errors.extend(check_python_stdlib_only(path))

    # 3. SKILL.md frontmatter & line count
    skill_md = skill_dir / "SKILL.md"
    if skill_md.is_file():
        errors.extend(check_frontmatter(skill_md))

    # 4. SUBMISSION.md required sections
    sub_md = skill_dir / "SUBMISSION.md"
    if sub_md.is_file():
        sub_text = sub_md.read_text(encoding="utf-8")
        for heading in ("好任务", "好作品", "好效果"):
            if heading not in sub_text:
                errors.append(f"SUBMISSION.md missing required section: {heading}")

    # 5. GITHUB_URL.txt format
    gh_file = skill_dir / "GITHUB_URL.txt"
    if gh_file.is_file():
        first_line = gh_file.read_text(encoding="utf-8").splitlines()[0].strip() if gh_file.read_text(encoding="utf-8").splitlines() else ""
        if not first_line.startswith("https://github.com/"):
            errors.append(f"GITHUB_URL.txt first line must be a valid GitHub URL, got: {first_line!r}")

    return len(errors) == 0, errors


def main() -> int:
    ok, errors = run_check(SKILL_DIR)
    if ok:
        file_count = sum(1 for p in SKILL_DIR.rglob("*") if p.is_file())
        skill_lines = len((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8").splitlines())
        print(f"PACK_CHECK PASS: {file_count} text files in skill/, SKILL.md={skill_lines} lines, stdlib-only, 0 issues.")
        return 0
    print(f"PACK_CHECK FAIL ({len(errors)} issue(s)):", file=sys.stderr)
    for idx, err in enumerate(errors, 1):
        print(f"  {idx}. {err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
