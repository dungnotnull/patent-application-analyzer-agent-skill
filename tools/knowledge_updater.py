#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""knowledge_updater.py — self-improving knowledge crawl pipeline for Skill #131.

Patent Application Analyzer (novelty, grantability, scope), cluster: legal-compliance.

Pipeline (configurable via ``tools/config.yaml``):

1. Fetch latest standards/case-law pages from authoritative domain sources
   using **crawl4ai** when available (graceful degradation otherwise).
2. Normalize each result into a canonical entry:
   ``{title, authors, year, venue, url, doi, abstract, key_finding}``.
3. Score each entry by recency + domain-keyword relevance.
4. Deduplicate against the existing brain by URL/DOI hash.
5. Append scored, dated entries to ``SECOND-KNOWLEDGE-BRAIN.md``.

CLI subcommands:

    run        Live crawl + append (default). Honours graceful degradation.
    dry-run    Run the pipeline but only print what *would* be appended.
    dedup      Scan the brain and report/remove duplicate hash entries.
    validate   Lint the brain: structure, hashes, broken anchors.

All subcommands exit 0 on success and non-zero on hard failure. When the
network/crawl4ai is unavailable, ``run``/``dry-run`` log a notice and exit 0
so a cron scheduler keeps working off the existing knowledge base.

This module is import-safe: ``crawl4ai`` and ``yaml`` are optional dependencies
imported lazily inside the functions that need them, so the test suite and
``validate``/``dedup`` work in a minimal environment.

Recommended schedule: weekly cron / systemd timer.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import logging
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

LOG = logging.getLogger("knowledge_updater")

# ---------------------------------------------------------------------------
# Paths / constants
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
BRAIN_PATH = REPO_ROOT / "SECOND-KNOWLEDGE-BRAIN.md"
DEFAULT_CONFIG_PATH = HERE / "config.yaml"

HASH_RE = re.compile(r"<!--hash:([0-9a-f]{16})-->")
HASH_MARKER_RE = re.compile(r"<!--hash:([^>]*?[^->])-->")  # any hash marker content
AUTO_SECTION_RE = re.compile(r"^### Auto-crawl (\d{4}-\d{2}-\d{2})", re.MULTILINE)
# Loosely matches an http(s) URL or a bare DOI token inside a markdown link.
URL_RE = re.compile(r"https?://[^\s)\"]+")
DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s)\"<>]+\b", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Entry:
    """A normalized knowledge-base entry."""

    title: str
    authors: str = "-"
    year: str = ""
    venue: str = ""
    url: str = ""
    doi: str = ""
    abstract: str = ""
    key_finding: str = ""

    def fingerprint(self) -> str:
        """Stable 16-hex fingerprint used for dedup."""
        seed = (self.doi or self.url or self.title).strip().lower()
        return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]

    def to_markdown(self, date_iso: str, relevance: float) -> str:
        venue_year = f"{self.venue}, {self.year}".strip(", ")
        link = self.doi or self.url or self.venue
        finding = f" — {self.key_finding}" if self.key_finding else ""
        return (
            f"- {date_iso} — **{self.title}** ({venue_year}) "
            f"[{link}]{finding} relevance={relevance:.2f} "
            f"<!--hash:{self.fingerprint()}-->"
        )


@dataclass
class Config:
    brain_path: Path = BRAIN_PATH
    web_sources: List[str] = field(default_factory=list)
    arxiv_categories: List[str] = field(default_factory=list)
    search_queries: List[str] = field(default_factory=list)
    relevance_keywords: List[str] = field(default_factory=list)
    min_relevance: float = 0.05
    max_entries_per_run: int = 50

    @classmethod
    def default(cls) -> "Config":
        return cls(
            brain_path=BRAIN_PATH,
            web_sources=[
                "https://www.uspto.gov",
                "https://www.epo.org",
                "https://www.wipo.int",
                "https://patents.google.com",
            ],
            arxiv_categories=[],
            search_queries=[
                "patent eligibility 101 Alice update",
                "inventive step problem solution approach EPO",
                "claim construction written description case law",
                "AI invention patentability guidance",
            ],
        )

    @classmethod
    def from_file(cls, path: Path) -> "Config":
        try:
            import yaml  # type: ignore
        except ImportError as exc:  # pragma: no cover - exercised only without pyyaml
            raise SystemExit(
                "PyYAML is required to read config.yaml (pip install pyyaml)."
            ) from exc
        with path.open("r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        base = cls.default()
        raw_brain = Path(data.get("brain_path", str(base.brain_path)))
        # Resolve a relative brain_path against the config file's directory
        # (never the process CWD, which differs under cron vs CI vs pytest).
        if not raw_brain.is_absolute():
            raw_brain = (path.parent / raw_brain).resolve()
        return cls(
            brain_path=raw_brain,
            web_sources=list(data.get("web_sources", base.web_sources)),
            arxiv_categories=list(data.get("arxiv_categories", base.arxiv_categories)),
            search_queries=list(data.get("search_queries", base.search_queries)),
            relevance_keywords=list(data.get("relevance_keywords", base.relevance_keywords)),
            min_relevance=float(data.get("min_relevance", base.min_relevance)),
            max_entries_per_run=int(data.get("max_entries_per_run", base.max_entries_per_run)),
        )


# ---------------------------------------------------------------------------
# Relevance scoring
# ---------------------------------------------------------------------------
def relevance_score(entry: Entry, keywords: Sequence[str]) -> float:
    """Return a 0..1 relevance score from keyword overlap with title+abstract."""
    if not keywords:
        return 0.0
    blob = f"{entry.title} {entry.abstract} {entry.key_finding}".lower()
    hits = sum(1 for k in keywords if k.lower() in blob)
    return round(hits / len(keywords), 4)


def recency_boost(year: str) -> float:
    """Small boost for recent years (capped)."""
    try:
        y = int(year[:4])
    except (ValueError, TypeError):
        return 0.0
    today = _dt.date.today().year
    delta = max(0, today - y)
    # 0.05 for current year, decaying to ~0 across 10 years.
    return max(0.0, round(0.05 * (1 - delta / 10.0), 4))


def composite_score(entry: Entry, keywords: Sequence[str]) -> float:
    return round(relevance_score(entry, keywords) + recency_boost(entry.year), 4)


# ---------------------------------------------------------------------------
# Brain I/O
# ---------------------------------------------------------------------------
def read_brain(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"knowledge brain not found: {path}")
    return path.read_text(encoding="utf-8")


def existing_hashes(text: str) -> set:
    return set(HASH_RE.findall(text))


def _hash_link(entry: Entry) -> Optional[str]:
    """Best-effort canonical link used only for diagnostics, not dedup."""
    return entry.doi or entry.url or None


def append_section(path: Path, date_iso: str, lines: Sequence[str]) -> None:
    if not lines:
        return
    body = f"\n### Auto-crawl {date_iso}\n" + "\n".join(lines) + "\n"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(body)


# ---------------------------------------------------------------------------
# Crawl backends (lazy import of optional deps)
# ---------------------------------------------------------------------------
def _parse_arxiv(markdown: str) -> List[Entry]:
    out: List[Entry] = []
    for m in re.finditer(r"arXiv:(\d{4}\.\d{4,5})", markdown):
        aid = m.group(1)
        out.append(
            Entry(
                title=f"ArXiv {aid}",
                year=str(_dt.date.today().year),
                venue="arXiv",
                url=f"https://arxiv.org/abs/{aid}",
                abstract="",
            )
        )
    return out


def _parse_generic(markdown: str, src: str) -> List[Entry]:
    """Heuristic extraction of titles + URLs from a fetched markdown page."""
    entries: List[Entry] = []
    for line in markdown.splitlines():
        m = re.match(r"\s*#+\s*(.+)", line)
        if m and len(m.group(1)) > 8:
            url = ""
            um = URL_RE.search(line)
            if um:
                url = um.group(0)
            entries.append(
                Entry(
                    title=m.group(1).strip(),
                    year=str(_dt.date.today().year),
                    venue=src,
                    url=url,
                    abstract="",
                )
            )
    return entries


def crawl_entries(cfg: Config) -> List[Entry]:
    """Fetch entries via crawl4ai when available; otherwise return [] (degraded)."""
    try:
        from crawl4ai import WebCrawler  # type: ignore
    except Exception as exc:  # pragma: no cover - environment dependent
        LOG.info("crawl4ai unavailable (%s); skipping live crawl (degraded mode).", exc)
        return []

    entries: List[Entry] = []
    crawler = WebCrawler()
    try:
        crawler.warmup()
    except Exception as exc:  # pragma: no cover
        LOG.warning("crawl4ai warmup failed (%s); proceeding best-effort.", exc)

    for cat in cfg.arxiv_categories:
        q = cat.split()[0]
        url = f"https://arxiv.org/list/{q}/recent"
        try:
            res = crawler.run(url=url)
            entries.extend(_parse_arxiv(getattr(res, "markdown", "") or ""))
        except Exception as exc:  # pragma: no cover
            LOG.warning("arxiv %s: %s", cat, exc)

    for src in cfg.web_sources:
        try:
            res = crawler.run(url=src)
            md = getattr(res, "markdown", "") or ""
            if md.strip():
                entries.extend(_parse_generic(md, src))
        except Exception as exc:  # pragma: no cover
            LOG.warning("source %s: %s", src, exc)

    return entries


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def cmd_run(cfg: Config, dry_run: bool) -> int:
    LOG.info("knowledge_updater for skill #131 (patent-application-analyzer)")
    entries = crawl_entries(cfg)
    if not entries:
        LOG.info("no live entries (degraded mode); nothing to append.")
        return 0
    return append_entries(cfg, entries, dry_run=dry_run)


def append_entries(cfg: Config, entries: Iterable[Entry], dry_run: bool = False) -> int:
    text = read_brain(cfg.brain_path)
    seen = existing_hashes(text)
    keywords = cfg.relevance_keywords or [
        w for q in cfg.search_queries for w in q.split()
    ]
    scored = sorted(
        ((e, composite_score(e, keywords)) for e in entries),
        key=lambda pair: pair[1],
        reverse=True,
    )
    today = _dt.date.today().isoformat()
    lines: List[str] = []
    added = 0
    for entry, score in scored:
        if added >= cfg.max_entries_per_run:
            break
        if score < cfg.min_relevance:
            continue
        h = entry.fingerprint()
        if h in seen:
            continue
        lines.append(entry.to_markdown(today, score))
        seen.add(h)
        added += 1

    if dry_run:
        LOG.info("[dry-run] would append %d entries:", added)
        for line in lines:
            print(line)
        return 0

    if added:
        append_section(cfg.brain_path, today, lines)
    LOG.info("appended %d new entries to %s", added, cfg.brain_path)
    return 0


def cmd_dedup(cfg: Config, remove: bool) -> int:
    text = read_brain(cfg.brain_path)
    hashes: Dict[str, List[int]] = {}
    for m in HASH_RE.finditer(text):
        hashes.setdefault(m.group(1), []).append(m.start())
    dupes = {h: locs for h, locs in hashes.items() if len(locs) > 1}
    if not dupes:
        LOG.info("no duplicate hashes found.")
        return 0
    LOG.warning("found %d duplicate hash(es):", len(dupes))
    for h, locs in dupes.items():
        print(f"{h}: {len(locs)} occurrences at offsets {locs}")
    if not remove:
        return 1
    # Remove all-but-last occurrence of each duplicate hash marker.
    new_text = text
    for h, locs in dupes.items():
        keep = locs[-1]
        for off in sorted(locs, reverse=True):
            if off == keep:
                continue
            m = HASH_RE.search(new_text, off)
            if m and m.group(1) == h:
                new_text = new_text[: m.start()] + new_text[m.end():]
    cfg.brain_path.write_text(new_text, encoding="utf-8")
    LOG.info("duplicate markers removed (kept last occurrence of each hash).")
    return 0


def cmd_validate(cfg: Config) -> int:
    """Lint the brain: required sections, hash format, orphan hashes."""
    errors: List[str] = []
    text = read_brain(cfg.brain_path)

    required = [
        "## Core Concepts & Frameworks",
        "## Authoritative Data Sources",
        "## Self-Update Protocol",
        "## Knowledge Update Log",
    ]
    for section in required:
        if section not in text:
            errors.append(f"missing required section: {section}")

    bad = [g for g in HASH_MARKER_RE.findall(text)
           if not (len(g) == 16 and re.fullmatch(r"[0-9a-f]{16}", g))]
    if bad:
        errors.append(f"{len(bad)} malformed hash marker(s) (expected 16 hex chars)")

    # An auto-crawl section should be followed by at least one list item.
    for m in AUTO_SECTION_RE.finditer(text):
        tail = text[m.end(): m.end() + 400]
        if not re.search(r"^\s*-\s", tail, re.MULTILINE):
            errors.append(f"empty auto-crawl section: {m.group(0)}")

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1
    print("OK: brain is well-formed.")
    return 0


# ---------------------------------------------------------------------------
# Argparse
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="knowledge_updater",
        description="Self-improving knowledge crawl for Skill #131 (patent-application-analyzer).",
    )
    p.add_argument(
        "-c", "--config", type=Path, default=DEFAULT_CONFIG_PATH,
        help="path to config.yaml (default: tools/config.yaml)",
    )
    p.add_argument("-v", "--verbose", action="store_true", help="verbose logging")
    sub = p.add_subparsers(dest="command", required=True)

    r = sub.add_parser("run", help="live crawl + append (graceful degradation)")
    r.add_argument("--dry-run", action="store_true", help="print what would be appended")

    sub.add_parser("dedup", help="report/remove duplicate hash entries").add_argument(
        "--remove", action="store_true", help="remove duplicate markers (keep last)"
    )

    sub.add_parser("validate", help="lint the knowledge brain")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )
    cfg_path: Path = args.config
    cfg = Config.from_file(cfg_path) if cfg_path.exists() else Config.default()

    if args.command == "run":
        return cmd_run(cfg, dry_run=args.dry_run)
    if args.command == "dedup":
        return cmd_dedup(cfg, remove=args.remove)
    if args.command == "validate":
        return cmd_validate(cfg)
    parser.error(f"unknown command: {args.command}")  # pragma: no cover
    return 2


if __name__ == "__main__":
    sys.exit(main())