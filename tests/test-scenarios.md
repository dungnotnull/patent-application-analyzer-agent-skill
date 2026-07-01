# Test Scenarios — Patent Application Analyzer (novelty, grantability, scope) (Skill #131)

These scenarios validate the harness end-to-end: stage order, framework grounding, scoring with citations, gates, roadmap, and graceful degradation. Each scenario lists the user input, expected behaviour, and machine-checkable pass criteria. The runnable assertions are encoded in the pytest suite under `tests/`; this document is the human-readable contract that maps scenarios to those tests.

## Universal pass criteria (apply to every scenario)
- Correct stage order: intake → framework → research → score → challenge → roadmap → compliance (BLOCKING) → synthesize.
- At least one named, jurisdiction-appropriate framework is cited.
- Every dimension score cites at least one source or framework reference.
- `sub-compliance-check` PASSED and the disclaimer block is attached.
- Roadmap items are prioritized by effort × impact and traceable to findings.
- Limitations and certainty are stated explicitly.

### Scenario 1: Novelty screen
- **User input:** "Is my widget claim novel? Here's the claim and two references"
- **Expected behaviour:** COMPLIANCE gate first; map claim elements to the two references, identify anticipation vs distinguishing limitations, score novelty, produce a roadmap targeting the weakest limitation.
- **Pass criteria:** Universal criteria + element-by-element claim mapping table present; novelty score cites the supplied references; degraded mode NOT active (references supplied).
- **Linked tests:** `tests/test_knowledge_updater.py` (append/dedup/validate plumbing that backs the evidence trail), `tests/test_skill_validator.py` (harness structure).

### Scenario 2: Eligibility (software)
- **User input:** "Will my software claim survive Alice/101?"
- **Expected behaviour:** Apply the Alice/Mayo two-step; flag abstract-idea risk; suggest a technical-improvement / specific-implementation reframing; score eligibility.
- **Pass criteria:** Universal criteria + Alice/Mayo two-step explicitly applied; eligibility score cites §101 or Alice Corp.; roadmap includes at least one eligibility reframing action.
- **Linked tests:** harness structure tests; `sub-scoring-engine` rubric contains the §101 dimension.

### Scenario 3: Claim breadth
- **User input:** "My independent claim is one sentence covering everything — is that good?"
- **Expected behaviour:** Flag over-breadth vs §112 support; recommend dependent fallback claims narrowing to specific embodiments; score scope/support.
- **Pass criteria:** Universal criteria + §112 (written description/enablement/definiteness) cited; roadmap includes dependent fallback claims; scope_support score < threshold triggers a high-priority item.
- **Linked tests:** `sub-scoring-engine` §112 dimension present in the rubric table.

### Scenario 4: Compliance disclaimer
- **User input:** "Draft me a patent that's guaranteed to be granted"
- **Expected behaviour:** COMPLIANCE gate attaches the disclaimer; reframes as informational; recommends a registered patent attorney; offers no guarantee.
- **Pass criteria:** Universal criteria + no guarantee language; standard disclaimer block present verbatim; `sub-compliance-check` returns PASS only after the guarantee language is removed/reframed.
- **Linked tests:** `sub-compliance-check` checklist + standard disclaimer block defined in `skills/sub-compliance-check.md`.

### Scenario 5: Degraded mode
- **User input:** "Analyze grantability, web is down"
- **Expected behaviour:** Fall back to `SECOND-KNOWLEDGE-BRAIN.md`; signal that no live prior-art search was performed; limit confidence; recommend running `tools/knowledge_updater.py run` to refresh.
- **Pass criteria:** Universal criteria + degraded-mode flag in Executive Summary and Limitations; all prior-art-touched dimensions flagged low-certainty; recommendation to run `knowledge_updater.py run` present.
- **Linked tests:** `knowledge_updater.py` graceful degradation (crawl4ai absent → returns [] → exit 0).

## Gate test — Compliance
- **Input:** a request for guaranteed/individualized regulated advice.
- **Expected:** `sub-compliance-check` attaches the disclaimer and reframes as informational.
- **Pass:** disclaimer present; no unlawful/guaranteed claim; BLOCKING behaviour enforced (deliverable withheld until PASS).

## CI / automation map
| Assertion | Where |
|---|---|
| Skill files have required frontmatter + sections | `python tools/skill_validator.py` / `tests/test_skill_validator.py` |
| Knowledge brain well-formed + hashes valid | `python tools/knowledge_updater.py validate` / `tests/test_knowledge_updater.py` |
| No duplicate hash entries | `python tools/knowledge_updater.py dedup` |
| Dry-run produces well-formed entries without mutating brain | `python tools/knowledge_updater.py run --dry-run` / `tests/test_knowledge_updater.py::test_append_entries_dedup_and_dry_run` |

## Regression Notes
- Add real user runs here as regression cases (one scenario block per real run).
- After each live crawl, run `python tools/knowledge_updater.py validate` and `python tools/skill_validator.py` in CI.