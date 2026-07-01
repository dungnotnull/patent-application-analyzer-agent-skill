# SECOND-KNOWLEDGE-BRAIN.md — Patent Application Analyzer (novelty, grantability, scope) (Skill #131)

> Self-improving domain knowledge base. Grown by `tools/knowledge_updater.py` (weekly cron recommended). Newest evidence is preferred per the evidence hierarchy below.

## Evidence Hierarchy (highest → lowest)
1. Statute / treaty text (35 U.S.C., EPC, PCT) — primary legal authority.
2. Office examination guidelines (USPTO MPEP, EPO Guidelines).
3. Binding appellate case law (CAFC, Enlarged Board of Appeal).
4. Office prosecution examples / published examination guidance.
5. Peer-reviewed practitioner literature / treatises (Chisum, European Patent Law).
6. Reputable secondary commentary (law-firm alerts, IP blogs).
7. General blogs / vendor content — leads only, never sole support.

## Core Concepts & Frameworks
- **35 U.S.C. §101/§102/§103/§112** — Eligibility, novelty, non-obviousness, written description/enablement.
- **USPTO MPEP** — Manual of Patent Examining Procedure — examiner reasoning standard.
- **EPC Art. 52-57 & problem-solution approach** — European patentability and inventive-step methodology.
- **PCT & IPC/CPC classification** — International filing route and prior-art classification.
- **Graham factors / KSR** — Obviousness fact inquiry (scope/content, differences, level of ordinary skill, motivation to combine).
- **Alice/Mayo two-step inquiry** — Eligibility: (1) is the claim directed to an ineligible concept (abstract idea, law of nature, natural phenomenon)? (2) if so, do the additional elements supply an inventive concept?

## Key Authorities (seed — to be enriched by crawls)
| Title | Authors | Year | Venue | DOI/Link | Relevance |
|---|---|---|---|---|---|
| Alice Corp. v. CLS Bank Int'l | Sup. Ct. | 2014 | 573 U.S. 208 | https://www.supremecourt.gov/opinions/13pipu98.pdf | §101 abstract-idea two-step test |
| KSR Int'l Co. v. Teleflex Inc. | Sup. Ct. | 2007 | 550 U.S. 398 | https://www.supremecourt.gov/opinions/06pdf/04-1350.pdf | §103 obviousness, flexible motivation analysis |
| Graham v. John Deere Co. | Sup. Ct. | 1966 | 383 U.S. 1 | https://www.supremecourt.gov/opinions/1965-1969 | §103 Graham factual inquiries |
| EPO Guidelines G-VII / G-VIII | EPO | current | EPO Guidelines | https://www.epo.org/applying/legal/guidelines | inventive-step problem-solution; added subject matter |
| USPTO 2019 Revised Patent Subject Matter Eligibility Guidance | USPTO | 2019 | 84 Fed. Reg. 50 | https://www.uspto.gov/sites/default/files/documents/2019_smes_guidance.pdf | §101 Alice/Mayo two-step application |

## State-of-the-Art Methods & Tools
- Apply the frameworks above as the scoring backbone.
- Prefer primary standards documents and appellate case law over secondary blogs.
- Combine quantitative scoring with a qualitative challenge stage.
- For prior-art search, combine CPC/classification search with keyword/semantic search; never rely on a single hit.

## Authoritative Data Sources
- https://www.uspto.gov
- https://www.epo.org
- https://www.wipo.int
- https://patents.google.com
- (No ArXiv categories — domain relies on standards bodies and practitioner literature.)

## Analytical Frameworks (Scoring Backbone)
| Framework / Standard | Role in this skill |
|---|---|
| 35 U.S.C. §101/§102/§103/§112 | Eligibility, novelty, non-obviousness, written description/enablement. |
| USPTO MPEP | Manual of Patent Examining Procedure — examiner reasoning standard. |
| EPC Art. 52-57 & problem-solution approach | European patentability and inventive-step methodology. |
| PCT & IPC/CPC classification | International filing route and prior-art classification. |
| Graham factors / KSR | Obviousness analysis framework. |
| Alice/Mayo two-step inquiry | Subject-matter eligibility screen. |

## Self-Update Protocol (crawl4ai config)
- **Sources:** the authoritative URLs above + the queries below.
- **Search queries:**
  - `patent eligibility 101 Alice update`
  - `inventive step problem solution approach EPO`
  - `claim construction written description case law`
  - `AI invention patentability guidance`
- **Frequency:** weekly.
- **Append format:** dated section with Title, Authors, Year, Venue, DOI/URL, key finding, relevance note; trailing `<!--hash:<16-hex>-->` for dedup.
- **Dedup:** skip entries whose URL/DOI hash already exists in the brain.

## Knowledge Update Log
- 2026-06-18 — Knowledge base seeded at skill creation (frameworks + sources + landmark authorities). First live crawl pending scheduled run.