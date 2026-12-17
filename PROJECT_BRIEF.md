# Amnesic On-Call Engineer — Project Brief

## Executive summary

Amnesic On-Call Engineer is an incident triage agent that turns incident alerts, conversations, deployment records, logs, and post-mortems into a durable, evolving operational knowledge base. Its intended distinction is temporal and cross-incident reasoning: it should retrieve relevant past incidents, track the evidence and validity of fixes, and draft current service runbooks. Hindsight is the proposed memory component; its exact API, data model, and deployment mode must be confirmed before implementation. Recommendations remain explainable and human-reviewable, especially where evidence is incomplete.

## 1. Problem understanding

Production incidents demand fast decisions under uncertainty. At night, an on-call engineer may have little context, fragmented alerts, unfamiliar services, and pressure to restore service without making the impact worse. Relevant facts are spread across chat, deployment history, logs, dashboards, tickets, and post-mortems. Handoffs and staff turnover further weaken continuity.

Traditional retrieval-augmented generation (RAG) and ordinary vector search can find text that resembles a query, but similarity alone does not establish when a claim was true, whether a workaround was later superseded, or how events from separate incidents relate. A retrieved fix may be unsafe after architecture or configuration changes. Conversely, a Redis latency event months earlier may be causally relevant despite having different wording. The product therefore needs temporal context, provenance, confidence, contradiction handling, and links between incidents—not just semantic retrieval.

The system must not present correlation as proven causation. It should distinguish source evidence, inferred relationships, and fixes verified by an operator or reliable outcome.

## 2. Proposed solution and core capabilities

The Autonomous Incident Triage Agent uses Hindsight as its proposed memory layer, subject to confirming the actual capabilities and integration contract. The product organizes work around three capabilities:

| Capability | Intended behavior | Output |
|---|---|---|
| **RETAIN** | Ingest Slack incident alerts/conversations, deployment logs, post-mortems, and historical incident records. Normalize and preserve useful context with timestamps, service identifiers, source links, and provenance. | Searchable, attributable incident knowledge |
| **OBSERVATIONS** | Identify recurring causes; connect events over time; relate deployments, failures, and performance changes; revise beliefs when evidence conflicts; track whether fixes are temporary, superseded, or verified. | Evidence-backed observations and candidate correlations |
| **PAGES** | Generate and update a living troubleshooting guide for each microservice as new incidents and verified fixes arrive. Include symptoms, root causes, investigation steps, and resolution procedures. | Versioned, reviewable service runbooks |

“Living” means proposed updates are traceable and reviewable. Automatic publication or execution of remediation is outside the assumed initial scope.

## 3. Complete system architecture

```mermaid
flowchart LR
  S[Slack / alert sources] --> I[Connectors and ingestion API]
  D[Deployment records and logs] --> I
  P[Post-mortems / incident history] --> I
  I --> N[Normalize, redact, deduplicate, timestamp]
  N --> Q[Incident processing and event extraction]
  Q --> M[Hindsight memory integration]
  Q --> DB[(Operational store / source index)]
  M <--> A[AI triage and reasoning agent]
  DB <--> A
  A <--> C[Correlation and evidence assessment]
  C --> R[Runbook draft and versioning]
  A --> API[Backend APIs]
  C --> API
  R --> API
  API <--> UI[Incident dashboard]
  UI --> H[Human review / feedback]
  H --> A
```

### Components and information flow

1. **Data ingestion:** Slack events and authorized exports, alert payloads, deployment metadata, logs, post-mortems, and manually entered incident records enter through connectors or a documented upload/API path.
2. **Incident processing:** Validate schemas; normalize service names and timestamps; deduplicate; redact secrets and personal data; extract entities, symptoms, changes, and candidate outcomes. Preserve links to originals.
3. **Hindsight memory integration:** Store and retrieve incident context through the supported Hindsight interface. Keep source provenance and any product-level status metadata needed for audit. Do not assume undocumented memory features.
4. **AI agent and reasoning:** For an active incident, assemble current evidence and retrieved history, produce a structured hypothesis set, identify missing evidence, and suggest safe investigation steps. Cite source records and label uncertainty.
5. **Correlation engine:** Compare incident events, service/dependency relationships, deployment timing, symptoms, and observed outcomes. Emit candidate links with supporting and contradicting evidence; require human validation for “verified” labels.
6. **Runbook generation:** Create a proposed, versioned service page from validated evidence and reviewed content. Updates identify what changed and why; operators can accept, edit, or reject.
7. **Backend APIs and dashboard:** Serve incidents, timelines, evidence, service relationships, recommendations, and runbook versions to the UI. Record user feedback and decisions.

## 4. Core features

| Priority | Features |
|---|---|
| **Must-have** | Ingest demo incidents and deployment events; normalize service/time/source; incident feed and detail view; historical retrieval with source references; structured hypotheses with evidence vs inference labels; temporal event timeline; fix status (candidate, workaround, verified, superseded/unknown); draft and version a service runbook; human review; seeded realistic demo dataset. |
| **Advanced** | Slack integration beyond replay/import; richer log parsing; service dependency graph; contradiction and stale-knowledge alerts; confidence calibration; feedback capture; searchable post-mortems; authentication/roles; streaming incident updates. |
| **Future** | Multiple monitoring/ticketing integrations; automated runbook freshness checks; controlled remediation suggestions with approval gates; evaluation across a larger labeled corpus; multi-team tenancy, retention policies, and production-grade reliability. |

## 5. Technology stack recommendation

Select technologies around a fast, inspectable hackathon prototype and the confirmed Hindsight interface; these are recommendations, not assumptions about existing repository choices.

| Area | Recommendation | Rationale |
|---|---|---|
| Frontend | React + TypeScript, with a restrained component library and timeline/graph visualization | Fast dashboard iteration; typed incident and evidence views. |
| Backend | Python + FastAPI | Strong ecosystem for event processing and AI orchestration; straightforward typed HTTP APIs. |
| AI agent | Provider-neutral orchestration in Python with structured JSON outputs and explicit evidence citations | Keeps model choice replaceable and enables validation of generated claims. Avoid autonomous tool execution in the initial demo. |
| Hindsight integration | Use the official Hindsight SDK/API and documented memory operations after verifying available version and deployment options | Avoid fabricating capabilities; isolate behind an adapter to make integration testable and replaceable. |
| Database/persistent memory | Hindsight for the memory role as supported; PostgreSQL for application records, runbook versions, review decisions, and source metadata. Optional pgvector only if an explicit semantic index is needed and compatible. | Separate durable product records from memory behavior; relational auditability. Avoid duplicating vector search without a clear need. |
| Log processing | JSON/structured log parsing first; Python parsers for sample formats; queue only if ingestion volume requires it | Makes demo deterministic and avoids premature streaming infrastructure. |
| API communication | REST/JSON, OpenAPI; webhook ingestion where source supports it; Server-Sent Events or WebSockets only if live updates are needed | Easy to inspect and integrate; streaming is optional. |
| Deployment | Docker Compose for local demo; deploy frontend/backend/database to a simple managed environment if required by event rules | Reproducible setup with low operational overhead. Secrets via environment/configuration, never committed. |

## 6. Main user journey

**Example:** Payment service errors rise immediately after deployment `pay-2026.12.17.4`; Redis latency also increases.

1. The alert and Slack conversation arrive with timestamps, service, severity, and links. Deployment metadata and relevant log excerpts are ingested and attached to the incident timeline.
2. The agent retrieves prior payment incidents and Redis latency incidents through the Hindsight integration, along with their source references and outcomes.
3. It observes that earlier incidents involved elevated Redis latency and payment timeouts. Timing and shared dependency make a relationship plausible, but do not prove that this deployment caused the latency.
4. It ranks candidate explanations: deployment-induced connection-pool behavior, an independent Redis capacity issue, or another dependency failure. It requests checks that can discriminate among them.
5. For each historical fix, it checks recorded date, service/configuration context, later outcomes, and whether a subsequent incident contradicted it. An old cache restart workaround is labeled **temporary/unverified** if evidence supports only short-lived recovery; a connection-pool change is **verified** only if a recorded review or successful follow-up supports that label.
6. The panel recommends checking deployment diff, Redis latency/connection metrics, and error timing. Each claim links to the alert, deployment, logs, or prior incident and is labeled evidence, inference, or verified outcome.
7. After operator confirmation and outcome capture, the system proposes a runbook update with symptoms, diagnostic steps, confirmed cause, and resolution. The update is versioned and reviewable.

| Information type | Example | Presentation |
|---|---|---|
| Evidence | Error rate rose at 02:14; deployment completed at 02:12 | Source-linked fact |
| Inferred correlation | Similar Redis latency preceded timeouts in two earlier incidents | Candidate relationship with confidence and counter-evidence |
| Verified fix | Operator-reviewed pool limit change followed by sustained recovery | Verified only with recorded evidence/outcome and reviewer attribution |

## 7. User interface plan

The dashboard should prioritize the active incident and make the reasoning auditable:

- **Incident overview:** severity, affected services, status, owner, and key metrics.
- **Live incident feed:** new alerts and updates, with filters by service and severity.
- **AI investigation panel:** ranked hypotheses, next checks, uncertainty, and links to evidence.
- **Historical observations:** recurring patterns and prior incidents, with dates and status of fixes.
- **Service health and relationships:** affected service/dependencies and candidate links, clearly marked as inferred.
- **Living runbooks:** current page, proposed changes, review status, and version history.
- **Incident timeline:** alerts, deploys, logs, observations, and operator actions on a shared timeline.
- **Root cause explanation:** evidence supporting and contradicting each hypothesis; distinguish confirmed root cause from suspected cause.

## 8. Hackathon differentiation

| Alternative | Typical limitation | Proposed distinction |
|---|---|---|
| Traditional RAG chatbot | Similarity retrieval may ignore chronology, validity, and contradictions | Track incident history and fix status; show provenance and temporal context. |
| Basic log monitoring | Detects thresholds/patterns but does not preserve operator learning across incidents | Relate active signals to post-mortems, deployments, and historical observations. |
| Static runbooks | Become stale and depend on manual maintenance | Draft traceable updates when new evidence and reviewed fixes appear. |
| Ordinary AI troubleshooting assistant | May offer generic advice or unsupported causal claims | Anchor recommendations in retrieved evidence, label inference, and capture feedback. |

The differentiation depends on demonstrating these behaviors with a controlled dataset; it is not a claim that Hindsight alone guarantees them.

## 9. Evaluation and testing

Use a labeled scenario set with expected source records, temporal ordering, fix status, and acceptable conclusions. Score retrieval precision/recall; temporal ordering accuracy; stale-fix identification; cross-incident link precision; belief update correctness after contradictory evidence; runbook coverage and traceability; and recommendation citation coverage. Track latency and ingestion failures for reliability. Human reviewers should judge whether explanations distinguish fact, inference, and confirmation.

**Demo scenario:** Seed two historical Redis-latency incidents: one resolved temporarily by restarting workers and one later traced to connection-pool exhaustion with a reviewed lasting fix. Add a later configuration change that makes the old workaround unsafe or ineffective. Trigger a payment outage after a deployment alongside elevated Redis latency. The demo should retrieve both incidents, show that the deployment-to-latency link is a hypothesis, flag the restart as temporary/stale based on recorded evidence, recommend discriminating checks, and draft a sourced runbook update after an operator confirms the outcome. Include a counterexample incident to ensure the agent does not claim every payment failure is Redis-related.

## 10. Final deliverables

- Repository: `PROJECT_BRIEF.md`, README, setup instructions, architecture diagram, environment example without secrets, and license/attribution as required.
- Application: frontend dashboard, backend/API, ingestion adapters, Hindsight adapter, persistence schema, and runbook version workflow.
- Demo data: synthetic or authorized redacted incidents, deployment events, logs, post-mortems, expected outcomes, and source provenance.
- Documentation: data flow, API contract, memory integration notes, assumptions, limitations, privacy/redaction approach, and operator guide.
- Demo materials: scripted scenario, seed/reset procedure, screenshots or short recording, and a concise presentation with measured evaluation results.
- Submission hygiene: reproducible launch instructions, dependency/configuration documentation, no committed credentials, and clear distinction between implemented and planned features.

## Assumptions and unresolved technical questions

The supplied request describes the official problem and solution, but no separate official statement file was present in the project root during preparation. This brief therefore follows the supplied description and treats details not stated there as assumptions.

- Which Hindsight product/version/API is intended, and what are its supported ingest, retrieval, update, and deployment interfaces?
- Does Hindsight itself preserve source metadata, timestamps, and contradictory beliefs in the required way, or must the application layer do so?
- Which Slack, alerting, deployment, and log sources are in scope for the hackathon, and can they be replayed from fixtures?
- What model/provider, credentials, rate limits, and data handling rules are available?
- What qualifies as a verified fix, and who can approve one or publish a runbook change?
- What are the expected privacy, retention, and secret-redaction requirements?
- Is a hosted demo mandatory, or is a reproducible local demo sufficient?

## Recommended phased implementation roadmap

1. **Confirm interfaces and scope:** inspect official materials; validate Hindsight API and source inputs; agree on evidence/fix status schema.
2. **Build the deterministic vertical slice:** load curated incident/deployment fixtures, persist records, retrieve history, and render a sourced incident timeline.
3. **Add reasoning and correlations:** produce structured hypotheses, temporal links, contradiction handling, and explicit uncertainty on the seeded scenario.
4. **Add runbook lifecycle:** generate proposed pages, review/edit/accept updates, and retain version history and provenance.
5. **Polish and evaluate:** execute the demo scenarios, measure the criteria above, address failures, document setup, and prepare presentation materials.
