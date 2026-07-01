# CLAUDE.md — Patent Application Analyzer (novelty, grantability, scope) (Skill #131)

**Slug:** `patent-application-analyzer`  •  **Cluster:** `legal-compliance`  •  **Source idea:** 131  •  **Phase:** Built (v1, production-grade)

## Tagline
Analyzes patent applications for novelty, non-obviousness, grantability, and claim scope against USPTO/EPO/WIPO standards.

## Problem This Skill Solves
Inventors file claims that are too broad, anticipated by prior art, or fail subject-matter eligibility, wasting fees and losing priority. This skill provides a structured patentability screen grounded in patent-office practice.

## Harness Flow Summary
1. **Intake** (`sub-intake`) — gather structured inputs, scope, goals.
2. **Framework selection** (`sub-framework-selector`) — choose named world-renowned framework(s).
3. **Research** (WebSearch/WebFetch + SECOND-KNOWLEDGE-BRAIN) — gather highest-tier evidence.
4. **Scoring** (`sub-scoring-engine`) — multi-dimensional weighted scores with citations.
5. **Challenge** — devil's-advocate review of assumptions and weak evidence.
6. **Roadmap** (`sub-improvement-roadmap`) — prioritized effort/impact recommendations.
7. **Compliance check** (`sub-compliance-check`) — MANDATORY BLOCKING gate before final output.
8. **Synthesize** — assemble the professional deliverable; pass Quality Gates.

## Gates
- **Compliance gate (BLOCKING):** `sub-compliance-check` MUST run before the final deliverable, attaching required disclaimers. A failing gate withholds the deliverable until revised and re-passed.

## Sub-skills
- `skills/sub-compliance-check.md` — Compliance Check: Verify outputs against applicable regulations/standards and attach the required informational/non-advice disclaimers before final delivery. **BLOCKING gate.**
- `skills/sub-intake.md` — Intake & Context Gathering: Collect the structured inputs, scope, and goals needed to run the analysis; ask clarifying questions when key facts are missing.
- `skills/sub-framework-selector.md` — Evaluation Framework Selector: Pick the most appropriate named world-renowned framework(s) for the case and justify the choice.
- `skills/sub-scoring-engine.md` — Scoring Engine: Apply the multi-dimensional rubric to produce weighted scores with evidence citations for each dimension.
- `skills/sub-improvement-roadmap.md` — Improvement Roadmap: Generate a prioritized, effort/impact-ranked set of recommendations traceable to the scored findings.

## Tools Required
- `WebSearch`, `WebFetch` — live evidence and standards updates
- `Read`, `Write` — load knowledge base, emit deliverables
- `Bash` — run `tools/knowledge_updater.py` (`run`, `run --dry-run`, `dedup`, `validate`) and `tools/skill_validator.py` (CI lint)
- Skill tool — invoke sub-skills in sequence

## Knowledge Sources
- ArXiv: n/a (domain relies on standards bodies and practitioner literature).
- Authoritative domain sources:
  - https://www.uspto.gov
  - https://www.epo.org
  - https://www.wipo.int
  - https://patents.google.com
- Crawl queries: patent eligibility 101 Alice update; inventive step problem solution approach EPO; claim construction written description case law; AI invention patentability guidance

## Supporting Tools
- `tools/knowledge_updater.py` — self-improving crawl pipeline (crawl4ai + dedup + validate) that grows `SECOND-KNOWLEDGE-BRAIN.md`. Config: `tools/config.yaml`. Recommended: weekly cron/systemd timer.
- `tools/skill_validator.py` — CI lint that checks every skill markdown file has the required frontmatter and sections; exit non-zero on failure.
- `tools/config.yaml` — editable source/query/relevance configuration for the updater.
- `tests/` — pytest suite (25 tests) covering the updater and the validator; runnable via `python -m pytest tests/`.

## Cross-Skill Composition (Phase 5 — `legal-compliance` cluster)
This skill is designed to be composed with sibling skills in the **legal-compliance** cluster. Its sub-skills are intentionally generic and reusable; sibling skills may import them by reference, keeping the frontmatter `name` stable:

| Sub-skill | Reusable as | What to swap when reusing |
|---|---|---|
| `sub-compliance-check` | non-advice / regulatory compliance gate for any regulated-domain skill | the compliance checklist items + disclaimer block text |
| `sub-intake` | structured-intake pattern with required-field gating | the required-field table |
| `sub-framework-selector` | framework-selection pattern | the Candidate Frameworks table |
| `sub-scoring-engine` | weighted-rubric scoring pattern | the Scoring Rubric table + weights |
| `sub-improvement-roadmap` | effort/impact prioritization pattern | nothing (domain-agnostic) |

Suggested sibling skills that can reuse this cluster's primitives: `contract-compliance-analyzer`, `regulatory-impact-assessor`, `trademark-application-analyzer`, `data-privacy-compliance-auditor`. When adding a sibling skill, add its frontmatter `name` to `tools/skill_validator.py::REQUIRED_SECTIONS` so CI keeps the cluster consistent.

## Active Development Tasks
- [x] Scaffold full deliverable set
- [x] Define 5 sub-skills
- [x] Expand SECOND-KNOWLEDGE-BRAIN with landmark-authority seed
- [x] Production-grade `tools/knowledge_updater.py` (CLI: run / dedup / validate / dry-run)
- [x] CI lint `tools/skill_validator.py` + runnable pytest suite
- [ ] Add regression cases from real user runs (continuous)
- [ ] First scheduled live crawl (run `python tools/knowledge_updater.py run` weekly)

## Related Root Docs
- `PROJECT-detail.md` — full technical spec
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` — phase roadmap
- `SECOND-KNOWLEDGE-BRAIN.md` — self-improving knowledge base
- `README.md` — quickstart for contributors / CI