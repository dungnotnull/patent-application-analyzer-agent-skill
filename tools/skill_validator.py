#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""skill_validator.py — structural lint for the Patent Application Analyzer skill.

Validates that every skill markdown file has the required frontmatter and
sections so the harness stays consistent and opensource-ready. Designed to
run in CI (exits non-zero on any failure).

Usage::

    python tools/skill_validator.py            # validate the whole repo
    python tools/skill_validator.py --root .   # explicit repo root
    python tools/skill_validator.py --file skills/main.md
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent

# Required sections by file role. Keys are relative paths.
REQUIRED_SECTIONS: Dict[str, List[str]] = {
    "skills/main.md": [
        "## Role & Persona",
        "## Workflow (Harness Flow)",
        "## Sub-skills Available",
        "## Tools",
        "## Scoring Dimensions",
        "## Output Format",
        "## Quality Gates",
    ],
    "skills/sub-intake.md": ["## Role", "## Purpose", "## Inputs", "## Process", "## Output", "## Quality Gate"],
    "skills/sub-framework-selector.md": ["## Role", "## Purpose", "## Inputs", "## Process", "## Candidate Frameworks", "## Output", "## Quality Gate"],
    "skills/sub-scoring-engine.md": ["## Role", "## Purpose", "## Inputs", "## Process", "## Scoring Rubric", "## Output", "## Quality Gate"],
    "skills/sub-improvement-roadmap.md": ["## Role", "## Purpose", "## Inputs", "## Process", "## Roadmap Format", "## Output", "## Quality Gate"],
    "skills/sub-compliance-check.md": ["## Role", "## Purpose", "## Inputs", "## Process", "## Compliance Checklist", "## Output", "## Quality Gate"],
}

REQUIRED_FRONTMATTER_KEYS = {"name", "description"}


@dataclass
class Finding:
    file: str
    severity: str  # "error" | "warning"
    message: str


@dataclass
class Report:
    findings: List[Finding] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not any(f.severity == "error" for f in self.findings)

    def add(self, file: str, severity: str, message: str) -> None:
        self.findings.append(Finding(file, severity, message))

    def print(self) -> None:
        for f in self.findings:
            tag = "ERR " if f.severity == "error" else "WARN"
            print(f"{tag} {f.file}: {f.message}")
        print(f"\n{self.summary()}")

    def summary(self) -> str:
        errs = sum(1 for f in self.findings if f.severity == "error")
        warns = sum(1 for f in self.findings if f.severity == "warning")
        return f"{errs} error(s), {warns} warning(s) -> {'OK' if self.ok else 'FAIL'}"


def parse_frontmatter(text: str) -> Optional[Dict[str, str]]:
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    block = text[3:end].strip()
    fm: Dict[str, str] = {}
    for line in block.splitlines():
        if ":" not in line:
            continue
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip()
    return fm


def _relpath(path: Path) -> str:
    try:
        return path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return str(path)


def validate_file(path: Path, report: Report, root: Path = REPO_ROOT) -> None:
    try:
        rel = path.relative_to(root).as_posix()
    except ValueError:
        rel = str(path)
    if not path.exists():
        report.add(rel, "error", "missing required skill file")
        return
    text = path.read_text(encoding="utf-8")

    fm = parse_frontmatter(text)
    if fm is None:
        report.add(rel, "error", "missing or malformed YAML frontmatter")
    else:
        missing = REQUIRED_FRONTMATTER_KEYS - set(fm or {})
        if missing:
            report.add(rel, "error", f"frontmatter missing keys: {sorted(missing)}")
        if fm and ("â€™" in (fm.get("name", "") + fm.get("description", ""))):
            report.add(rel, "warning", "frontmatter contains mojibake (â€™) — re-encode as UTF-8")

    required = REQUIRED_SECTIONS.get(rel, [])
    for section in required:
        if section not in text:
            report.add(rel, "error", f"missing required section: {section}")

    # Encoding sanity: detect common mojibake bytes.
    mojibake_markers = ["â€", "Â§", "Â¢", "Ã©"]
    found = [m for m in mojibake_markers if m in text]
    if found:
        report.add(rel, "warning", f"possible mojibake markers present: {found}")

    # Sub-skills referenced from main.md must exist on disk.
    if rel == "skills/main.md":
        for name in (
            "sub-compliance-check",
            "sub-intake",
            "sub-framework-selector",
            "sub-scoring-engine",
            "sub-improvement-roadmap",
        ):
            if not (REPO_ROOT / "skills" / f"{name}.md").exists():
                report.add(rel, "error", f"references missing sub-skill: skills/{name}.md")


def collect_skill_files(root: Path) -> List[Path]:
    files = [root / "skills" / "main.md"]
    files += sorted((root / "skills").glob("sub-*.md"))
    return [f for f in files if f.exists()]


def run(root: Path, single_file: Optional[Path] = None) -> Report:
    report = Report()
    if single_file is not None:
        validate_file(single_file, report)
        return report
    for rel in REQUIRED_SECTIONS:
        validate_file(root / rel, report, root)
    # also surface any stray sub-* files not in the schema.
    known: Set[str] = set(REQUIRED_SECTIONS.keys())
    for f in collect_skill_files(root):
        rel = f.relative_to(root).as_posix()
        if rel not in known:
            report.add(rel, "warning", "skill file present but not in schema")
    return report


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Lint Patent Application Analyzer skill files.")
    p.add_argument("--root", type=Path, default=REPO_ROOT, help="repo root")
    p.add_argument("--file", type=Path, default=None, help="validate a single file")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    root = args.root.resolve()
    single = args.file.resolve() if args.file else None
    report = run(root, single)
    report.print()
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())