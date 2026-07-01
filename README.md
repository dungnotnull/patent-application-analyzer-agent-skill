# Patent Application Analyzer — Skill #131

A Claude **skill** (markdown harness + supporting tooling) that analyzes patent applications for **novelty, non-obviousness, grantability, and claim scope** against USPTO / EPO / WIPO standards, grounded in named, citable frameworks (35 U.S.C. §101/§102/§103/§112, USPTO MPEP, EPC Art. 52–57, PCT, Graham/KSR, Alice/Mayo).

> ⚖️ **Disclaimer.** This skill produces **informational analysis, not legal advice** and not a legal opinion. No outcome (grant, validity, enforceability) is guaranteed. Consult a registered patent attorney/agent before filing.

## Layout
```
.
├── skills/                     # the Claude harness (consumed by Claude as a skill)
│   ├── main.md                 #   orchestrator + quality gates
│   ├── sub-intake.md
│   ├── sub-framework-selector.md
│   ├── sub-scoring-engine.md
│   ├── sub-improvement-roadmap.md
│   └── sub-compliance-check.md # BLOCKING compliance gate
├── tools/
│   ├── knowledge_updater.py     # self-improving crawl pipeline (crawl4ai)
│   ├── skill_validator.py      # CI lint for skill markdown files
│   └── config.yaml              # updater configuration (sources/queries/thresholds)
├── tests/                      # pytest suite (no network required)
│   ├── test_knowledge_updater.py
│   └── test_skill_validator.py
├── SECOND-KNOWLEDGE-BRAIN.md   # self-improving domain knowledge base
├── PROJECT-detail.md           # full technical spec
├── PROJECT-DEVELOPMENT-PHASE-TRACKING.md
├── CLAUDE.md
├── requirements.txt
└── LICENSE
```

## Harness flow
`intake → framework-selector → research (WebSearch/WebFetch or SECOND-KNOWLEDGE-BRAIN fallback) → scoring-engine → challenge (devil's advocate) → improvement-roadmap → [BLOCKING] compliance-check → synthesize`.

Every dimension score cites a source or named framework; the compliance gate is **blocking** (the deliverable is withheld until it passes and the disclaimer is attached).

## Quickstart (tooling)
```bash
# 1. Optional deps (the tools degrade gracefully without crawl4ai/pyyaml)
pip install -r requirements.txt

# 2. Lint the skill files (CI gate)
python tools/skill_validator.py

# 3. Validate the knowledge brain
python tools/knowledge_updater.py validate

# 4. Dry-run a crawl (prints what would be appended; no mutation)
python tools/knowledge_updater.py run --dry-run

# 5. Live crawl + append (graceful degradation if crawl4ai/network unavailable)
python tools/knowledge_updater.py run

# 6. Report (or remove) duplicate hash entries
python tools/knowledge_updater.py dedup            # report
python tools/knowledge_updater.py dedup --remove   # keep last occurrence

# 7. Run the test suite
python -m pytest tests/ -q
```

## Recommended schedule
Run `python tools/knowledge_updater.py run` weekly (cron / systemd timer) to keep `SECOND-KNOWLEDGE-BRAIN.md` fresh, then `validate` + `skill_validator.py` in CI.

## Degraded mode
When `WebSearch`/`WebFetch` are unavailable, the harness falls back to `SECOND-KNOWLEDGE-BRAIN.md`, flags every prior-art-touched dimension as low-certainty, and states that no live prior-art search was performed. The updater likewise exits 0 with a notice when `crawl4ai` or the network is unavailable, so a scheduled job keeps working off the existing brain.

## Cross-skill composition
This skill belongs to the `legal-compliance` cluster. Its sub-skills are reusable primitives (compliance gate, intake gating, framework selection, weighted scoring, effort/impact roadmap). See `CLAUDE.md` → "Cross-Skill Composition".

## License
MIT — see `LICENSE`.