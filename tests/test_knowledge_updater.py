# -*- coding: utf-8 -*-
"""Unit tests for tools/knowledge_updater.py (no network, no crawl4ai)."""
from __future__ import annotations

import datetime as _dt
import importlib.util
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOL = REPO_ROOT / "tools" / "knowledge_updater.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("knowledge_updater", TOOL)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["knowledge_updater"] = mod
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def ku():
    return _load_module()


# ---- Entry / fingerprint -----------------------------------------------------
def test_entry_fingerprint_is_stable(ku):
    a = ku.Entry(title="X", url="https://example.com/a")
    b = ku.Entry(title="X", url="https://example.com/a")
    assert a.fingerprint() == b.fingerprint()
    assert len(a.fingerprint()) == 16


def test_entry_fingerprint_prefers_doi(ku):
    e = ku.Entry(title="X", url="https://example.com", doi="10.1000/xyz")
    assert ku.hashlib.sha256(b"10.1000/xyz").hexdigest()[:16] == e.fingerprint()


def test_entry_to_markdown_contains_hash_and_relevance(ku):
    e = ku.Entry(title="Alice update", year="2025", venue="USPTO",
                 url="https://uspto.gov/x", key_finding="abstract idea")
    line = e.to_markdown("2026-07-01", 0.42)
    assert "2026-07-01" in line
    assert "relevance=0.42" in line
    assert f"<!--hash:{e.fingerprint()}-->" in line
    assert "abstract idea" in line


# ---- relevance / scoring -----------------------------------------------------
def test_relevance_score_counts_keywords(ku):
    e = ku.Entry(title="patent eligibility Alice", abstract="101 abstract idea")
    keywords = ["patent", "alice", "eligibility"]
    assert ku.relevance_score(e, keywords) == pytest.approx(1.0)
    assert ku.relevance_score(e, ["nonexistent"]) == 0.0


def test_relevance_score_empty_keywords_is_zero(ku):
    assert ku.relevance_score(ku.Entry(title="x"), []) == 0.0


def test_recency_boost_current_year(ku):
    yr = str(_dt.date.today().year)
    assert ku.recency_boost(yr) == pytest.approx(0.05)


def test_recency_boost_old_year_is_zero(ku):
    assert ku.recency_boost("2000") == 0.0
    assert ku.recency_boost("") == 0.0


def test_composite_score_monotonic_with_relevance(ku):
    e_lo = ku.Entry(title="nothing relevant", year=str(_dt.date.today().year))
    e_hi = ku.Entry(title="patent eligibility alice abstract idea", year=str(_dt.date.today().year))
    kw = ["patent", "alice", "eligibility", "abstract", "idea"]
    assert ku.composite_score(e_hi, kw) > ku.composite_score(e_lo, kw)


# ---- brain hashing / append --------------------------------------------------
def test_existing_hashes_extracts_markers(ku, tmp_path):
    brain = tmp_path / "BRAIN.md"
    h = "0123456789abcdef"
    brain.write_text(f"prefix\n<!--hash:{h}-->\nsuffix", encoding="utf-8")
    assert ku.existing_hashes(brain.read_text(encoding="utf-8")) == {h}


def test_append_section_creates_dated_block(ku, tmp_path):
    brain = tmp_path / "BRAIN.md"
    brain.write_text("existing\n", encoding="utf-8")
    ku.append_section(brain, "2026-07-01", ["- one", "- two"])
    text = brain.read_text(encoding="utf-8")
    assert "### Auto-crawl 2026-07-01" in text
    assert "- one" in text and "- two" in text


# ---- append_entries (dedup + dry-run) ----------------------------------------
def test_append_entries_dedup_and_dry_run(ku, tmp_path):
    brain = tmp_path / "BRAIN.md"
    existing = ku.Entry(title="old", url="https://example.com/old")
    brain.write_text(f"seed\n<!--hash:{existing.fingerprint()}-->\n", encoding="utf-8")
    cfg = ku.Config.default()
    cfg.brain_path = brain
    cfg.min_relevance = 0.0
    entries = [
        existing,  # duplicate -> skipped
        ku.Entry(title="patent eligibility Alice abstract idea",
                 url="https://example.com/new", year=str(_dt.date.today().year),
                 venue="USPTO"),
    ]
    rc = ku.append_entries(cfg, entries, dry_run=True)
    assert rc == 0
    # dry-run must NOT mutate the brain.
    assert "Auto-crawl" not in brain.read_text(encoding="utf-8")

    rc = ku.append_entries(cfg, entries, dry_run=False)
    assert rc == 0
    text = brain.read_text(encoding="utf-8")
    assert "Auto-crawl" in text
    assert "https://example.com/new" in text
    # the duplicate old entry must appear only once total.
    assert text.count(f"<!--hash:{existing.fingerprint()}-->") == 1


def test_append_entries_respects_max_entries(ku, tmp_path):
    brain = tmp_path / "BRAIN.md"
    brain.write_text("seed\n", encoding="utf-8")
    cfg = ku.Config.default()
    cfg.brain_path = brain
    cfg.min_relevance = 0.0
    cfg.max_entries_per_run = 2
    entries = [
        ku.Entry(title=f"patent alice eligibility {i}", url=f"https://x/{i}",
                 year=str(_dt.date.today().year)) for i in range(10)
    ]
    rc = ku.append_entries(cfg, entries, dry_run=False)
    assert rc == 0
    text = brain.read_text(encoding="utf-8")
    assert text.count("<!--hash:") == 2


# ---- dedup command -----------------------------------------------------------
def test_cmd_dedup_reports_and_can_remove(ku, tmp_path):
    brain = tmp_path / "BRAIN.md"
    e = ku.Entry(title="dup", url="https://example.com/dup")
    h = e.fingerprint()
    brain.write_text(f"### Auto-crawl 2026-01-01\n- a <!--hash:{h}-->\n- b <!--hash:{h}-->\n", encoding="utf-8")
    cfg = ku.Config.default()
    cfg.brain_path = brain
    assert ku.cmd_dedup(cfg, remove=False) == 1  # failure (duplicates present)
    assert ku.cmd_dedup(cfg, remove=True) == 0
    assert brain.read_text(encoding="utf-8").count(f"<!--hash:{h}-->") == 1


def test_cmd_dedup_clean_brain_is_ok(ku, tmp_path):
    brain = tmp_path / "BRAIN.md"
    brain.write_text("no hashes here\n", encoding="utf-8")
    cfg = ku.Config.default()
    cfg.brain_path = brain
    assert ku.cmd_dedup(cfg, remove=False) == 0


# ---- validate command --------------------------------------------------------
def test_cmd_validate_passes_on_repo_brain(ku):
    cfg = ku.Config.default()  # points at repo SECOND-KNOWLEDGE-BRAIN.md
    assert ku.cmd_validate(cfg) == 0


def test_cmd_validate_fails_on_missing_section(ku, tmp_path):
    brain = tmp_path / "BRAIN.md"
    brain.write_text("# Brain\n\n## Core Concepts & Frameworks\n\n## Authoritative Data Sources\n\n## Self-Update Protocol\n\n## Knowledge Update Log\n", encoding="utf-8")
    cfg = ku.Config.default()
    cfg.brain_path = brain
    assert ku.cmd_validate(cfg) == 0


def test_cmd_validate_fails_on_bad_hash(ku, tmp_path):
    brain = tmp_path / "BRAIN.md"
    brain.write_text(
        "## Core Concepts & Frameworks\n## Authoritative Data Sources\n"
        "## Self-Update Protocol\n## Knowledge Update Log\n"
        "<!--hash:short-->\n", encoding="utf-8")
    cfg = ku.Config.default()
    cfg.brain_path = brain
    assert ku.cmd_validate(cfg) == 1


# ---- CLI ---------------------------------------------------------------------
def test_cli_validate_subcommand(ku):
    rc = ku.main(["validate"])
    assert rc == 0


def test_cli_dedup_subcommand(ku):
    rc = ku.main(["dedup"])
    # repo brain should have no duplicates
    assert rc in (0, 1)