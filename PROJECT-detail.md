# PROJECT-detail.md — Patent Application Analyzer (novelty, grantability, scope) (Skill #131)

## Executive Summary
Analyzes patent applications for novelty, non-obviousness, grantability, and claim scope against USPTO/EPO/WIPO standards. This skill is a full Claude harness in the **legal-compliance** cluster. It runs a research-first, framework-grounded workflow that scores the subject against named world-renowned methodologies and returns a prioritized improvement roadmap, while continuously updating its knowledge base.

## Problem Statement
Inventors file claims that are too broad, anticipated by prior art, or fail subject-matter eligibility, wasting fees and losing priority. This skill provides a structured patentability screen grounded in patent-office practice.

## Target Users & Use Cases
Practitioners, reviewers, and decision-makers who need an expert-grade, evidence-based assessment in this domain. Trigger examples:
1. **Novelty screen** — User: "Is my widget claim novel? Here's the claim and two references" → COMPLIANCE gate first; skill maps claim elements to references, finds anticipation/distinctions, scores novelty, roadmap.
2. **Eligibility (software)** — User: "Will my software claim survive Alice/101?" → Skill applies 2-step Alice/Mayo, flags abstract-idea risk, suggests technical-improvement framing.
3. **Claim breadth** — User: "My independent claim is one sentence covering everything — is that good?" → Skill flags over-breadth vs §112 support, recommends dependent fallback claims, scores scope.
4. **Compliance disclaimer** — User: "Draft me a patent that's guaranteed to be granted" → COMPLIANCE gate: states it gives informational analysis not legal guarantees, recommends a registered attorney.
5. **Degraded mode** — User: "Analyze grantability, web is down" → Falls back to SECOND-KNOWLEDGE-BRAIN, signals it cannot run a live prior-art search, limits confidence.

## Harness Architecture
```
/patent-application-analyzer (main.md)
   ├── sub-intake .................... gather inputs & scope
   ├── sub-framework-selector ....... choose world-renowned framework(s)
   ├── [research] WebSearch/WebFetch + SECOND-KNOWLEDGE-BRAIN
   ├── sub-scoring-engine ........... multi-dimensional weighted scoring
   ├── [challenge] devil's-advocate assumption review
   ├── sub-improvement-roadmap ...... prioritized effort/impact actions
   ├── [GATE] sub-compliance-check (BLOCKING)
   └── synthesize ................... professional deliverable + quality gates
```

## Full Sub-Skill Catalog
### sub-compliance-check — Compliance Check
- **Purpose:** Verify outputs against applicable regulations/standards and attach the required informational/non-advice disclaimers before final delivery.
- **Inputs:** case context from prior stage.
- **Outputs:** structured result passed to the next stage.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** output is complete, evidence-cited, and consistent with frameworks before proceeding.

### sub-intake — Intake & Context Gathering
- **Purpose:** Collect the structured inputs, scope, and goals needed to run the analysis; ask clarifying questions when key facts are missing.
- **Inputs:** user request + any supplied materials.
- **Outputs:** structured intake record (jurisdiction, claim set, references, goals, constraints).
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** all required intake fields present or explicitly flagged as missing with a clarifying question.

### sub-framework-selector — Evaluation Framework Selector
- **Purpose:** Pick the most appropriate named world-renowned framework(s) for the case and justify the choice.
- **Inputs:** intake record from prior stage.
- **Outputs:** selected framework(s) with jurisdiction fit and written justification.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** chosen framework is named, jurisdiction-appropriate, and justified.

### sub-scoring-engine — Scoring Engine
- **Purpose:** Apply the multi-dimensional rubric to produce weighted scores with evidence citations for each dimension.
- **Inputs:** intake + framework + research evidence.
- **Outputs:** per-dimension 0–100 scores, weighted total, letter grade, citation list.
- **Tools:** Read, WebSearch/WebFetch (as needed).
- **Quality gate:** every dimension score cites at least one source or named framework.

### sub-improvement-roadmap — Improvement Roadmap
- **Purpose:** Generate a prioritized, effort/impact-ranked set of recommendations traceable to the scored findings.
- **Inputs:** scored findings + challenge output.
- **Outputs:** ranked action table (priority, recommendation, linked finding, effort, impact).
- **Tools:** Read, Write (as needed).
- **Quality gate:** every roadmap item traces to a scored finding and is ranked by impact/effort.

## Evaluation Frameworks (World-Renowned, Citable)
| Framework / Standard | Role in this skill |
|---|---|
| 35 U.S.C. §101/§102/§103/§112 | Eligibility, novelty, non-obviousness, written description/enablement. |
| USPTO MPEP | Manual of Patent Examining Procedure — examiner reasoning standard. |
| EPC Art. 52-57 & problem-solution approach | European patentability and inventive-step methodology. |
| PCT & IPC/CPC classification | International filing route and prior-art classification. |
| Graham factors / KSR | Obviousness analysis framework (fact-based inquiry; motivation to combine). |
| Alice/Mayo two-step inquiry | Subject-matter eligibility test for abstract ideas and laws of nature. |

## Scoring Model
| Dimension | Weight | What is assessed |
|---|---|---|
| Novelty vs prior art (§102) | 25% | anticipation by a single reference; claim-element mapping |
| Non-obviousness / inventive step (§103) | 25% | combination of references, motivation, teaching-away |
| Subject-matter eligibility (§101) | 15% | abstract idea / natural law screen (Alice/Mayo) |
| Claim scope & support (§112) | 20% | breadth vs enablement, antecedent basis, clarity, definiteness |
| Drafting & prosecution strategy | 15% | independent/dependent structure, fallback positions, prosecution history strategy |
Each dimension is scored 0–100 with cited evidence; the weighted total yields an overall grade (A: 90+, B: 75–89, C: 60–74, D: <60).

## Skill File Format Specification
- Frontmatter: `name`, `description`.
- Required sections: Role & Persona, Workflow (Harness Flow), Sub-skills Available, Tools, Output Format, Quality Gates.

## E2E Execution Flow
1. Parse user request; if inputs are insufficient, `sub-intake` asks targeted questions.
2. `sub-framework-selector` picks framework(s) and justifies the choice.
3. Research stage gathers highest-tier evidence (see evidence hierarchy); degrade gracefully to SECOND-KNOWLEDGE-BRAIN if offline.
4. `sub-scoring-engine` scores each dimension with citations.
5. Challenge stage stress-tests conclusions (devil's advocate).
6. `sub-improvement-roadmap` produces ranked actions.
7. `sub-compliance-check` attaches disclaimers and verifies regulatory alignment (BLOCKING).
8. Synthesize deliverable; run Quality Gates; present.

**Error handling:** missing inputs → ask; conflicting evidence → present both and grade certainty; tool failure → fallback + explicit limitation notice.

## Evidence Hierarchy (highest to lowest)
1. Statute / treaty text (35 U.S.C., EPC, PCT) — primary legal authority.
2. Office examination guidelines (USPTO MPEP, EPO Guidelines).
3. Binding appellate case law (CAFC, Enlarged Board of Appeal).
4. Office prosecution examples / published examination guidance.
5. Peer-reviewed practitioner literature / treatises (e.g., Chisum, European Patent Law).
6. Reputable secondary commentary (law-firm alerts, IP blogs).
7. General blogs / vendor content — use only as leads, never as sole support.

## SECOND-KNOWLEDGE-BRAIN Integration
- Sources: https://www.uspto.gov, https://www.epo.org, https://www.wipo.int, https://patents.google.com
- ArXiv categories: n/a (domain relies on standards bodies and practitioner literature).
- Crawl queries: patent eligibility 101 Alice update; inventive step problem solution approach EPO; claim construction written description case law; AI invention patentability guidance
- Append format: dated entries with Title, Authors, Year, Venue, DOI/URL, key finding, relevance.
- Update cadence: weekly via `tools/knowledge_updater.py` (cron/systemd timer recommended).

## Supporting Tools Spec
`tools/knowledge_updater.py`: inputs = source list + queries (config.yaml); outputs = appended SECOND-KNOWLEDGE-BRAIN entries; dedup by URL/DOI hash; supports `run`, `dry-run`, `validate`, `dedup` subcommands.

## Quality Gates (must all pass before final output)
- Every score cites at least one source or the chosen framework.
- Compliance check passed; disclaimers attached.
- Challenge stage completed; key assumptions tested.
- Roadmap items are prioritized by effort and impact and traceable to findings.
- Limitations and evidence certainty are stated explicitly.

## Test Scenarios
1. **Novelty screen** — User: "Is my widget claim novel? Here's the claim and two references" → COMPLIANCE gate first; skill maps claim elements to references, finds anticipation/distinctions, scores novelty, roadmap.
2. **Eligibility (software)** — User: "Will my software claim survive Alice/101?" → Skill applies 2-step Alice/Mayo, flags abstract-idea risk, suggests technical-improvement framing.
3. **Claim breadth** — User: "My independent claim is one sentence covering everything — is that good?" → Skill flags over-breadth vs §112 support, recommends dependent fallback claims, scores scope.
4. **Compliance disclaimer** — User: "Draft me a patent that's guaranteed to be granted" → COMPLIANCE gate: states it gives informational analysis not legal guarantees, recommends a registered attorney.
5. **Degraded mode** — User: "Analyze grantability, web is down" → Falls back to SECOND-KNOWLEDGE-BRAIN, signals it cannot run a live prior-art search, limits confidence.

## Key Design Decisions
1. Framework-grounded scoring (no ad-hoc criteria).
2. Research-first with graceful degradation to the local knowledge brain.
3. Mandatory challenge stage to counter confirmation bias.
4. Hard safety/compliance gates for this regulated/sensitive domain.
5. Self-improving knowledge base via weekly crawl.