# -*- coding: utf-8 -*-
"""Unit tests for tools/skill_validator.py."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOL = REPO_ROOT / "tools" / "skill_validator.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("skill_validator", TOOL)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["skill_validator"] = mod
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def sv():
    return _load_module()


def test_repo_skills_validate_clean(sv):
    report = sv.run(REPO_ROOT)
    errs = [f for f in report.findings if f.severity == "error"]
    assert not errs, "repo skill files have validation errors: " + str(errs)
    assert report.ok


def test_frontmatter_parsed(sv):
    text = "---\nname: x\ndescription: y\n---\nbody"
    fm = sv.parse_frontmatter(text)
    assert fm == {"name": "x", "description": "y"}


def test_frontmatter_missing_returns_none(sv):
    assert sv.parse_frontmatter("no fm here") is None


def test_missing_section_is_error(sv, tmp_path):
    # A known-schema file (skills/sub-intake.md) under a temp root, minus sections.
    p = tmp_path / "skills" / "sub-intake.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("---\nname: x\ndescription: y\n---\nonly body\n", encoding="utf-8")
    report = sv.Report()
    sv.validate_file(p, report, root=tmp_path)
    assert any(f.severity == "error" and "missing required section" in f.message for f in report.findings)


def test_mojibake_is_warning(sv, tmp_path):
    p = tmp_path / "m.md"
    p.write_text("---\nname: x\ndescription: y\n---\n## Role\n## Purpose\n## Inputs\n## Process\n## Output\n## Quality Gate\nword Ã© here\n", encoding="utf-8")
    report = sv.Report()
    sv.validate_file(p, report)
    assert any(f.severity == "warning" for f in report.findings)


def test_cli_exit_code(sv):
    rc = sv.main([])
    assert rc == 0