# fabric-dlc: Architecture

An AI-assisted Data Lifecycle (DLC) plugin for Microsoft Fabric projects. You describe a customer project once in a single file (`project-definition.yaml`). The plugin then drives the project through gated phases, from discovery to operations, and generates the design docs, backlog and code, with you approving each gate.

## 1. Layers

The plugin is built in the layers you described. Each layer depends only on the ones above it.

| Layer | What it holds | Changes when |
|---|---|---|
| L0 Plugin core | Phases, agent roles, gates, state machine (`skills/fabric-dlc/`) | Rarely. Improve the method itself. |
| L1 Platform profile | Your Fabric standards: workspace/naming conventions, medallion rules, DQ, security, CI/CD defaults (`skills/fabric-dlc/knowledge/fabric-standards.md`) | Per your practice. Tune it once, reuse everywhere. |
| L2 Source & pattern catalogue | Ingestion pattern per source type: SQL, Oracle, SAP, REST, SFTP, files, events, mirroring (`skills/fabric-dlc/knowledge/source-patterns.md`) | When you meet a new source. |
| L3 Project definition | One YAML per customer: sources, use cases, SLAs, environments, AI autonomy (`templates/project-definition.yaml` is the blank copy) | Per project. This is the only file you must fill in to start. |
| L4 Generated project | Design docs, ADRs, backlog, notebooks, pipelines, SQL, tests, alerts, runbooks, in the customer repo | Continuously during the engagement. |

Principle: the method (L0) and your standards (L1, L2) are written once. A new project only needs L3 filled in.

## 2. The lifecycle

```
 0 DEFINE ──► 1 DISCOVER ──► 2 DESIGN ──► 3 PLAN ──► 4 BUILD ──► 5 VALIDATE ──► 6 DEPLOY ──► 7 OPERATE
   (YAML)     (source &       (medallion,    (backlog,   (notebooks,   (POC/UAT:        (Git,        (monitor,
              use-case        model, orch,   sprints,    pipelines,     DQ, recon,       deploy       alert,
              profiling)      security)      estimates)  SQL, DDL)      perf, evals)     pipelines)   improve)
                 ▲               ▲               ▲            ▲              ▲               ▲            ▲
                 └────────── GATE (human approval) between every phase ───────────────────────┘
```

Each phase has:
- **Entry criteria**: what must already exist.
- **Work**: what the AI agents produce.
- **Outputs**: files written into the project repo, with a decision log entry.
- **Exit gate**: a human sign-off, recorded in `.fabric-dlc/state.json`.

The phase details are in `skills/fabric-dlc/phases.md`.

Phases 1 and 2 can be repeated during a POC: a customer's answer in validation sends you back to design, and the state machine allows it.

## 3. Agent roles

The plugin runs as one orchestrator with specialist roles. Each role has a short brief in `phases.md`, a fixed set of inputs and outputs, and a constrained tool scope.

| Role | Responsibility | Typical phases |
|---|---|---|
| Discovery Analyst | Turns the source list and use cases into profiled, testable requirements. Flags unknowns. | 1 |
| Solution Architect | Chooses items (Lakehouse vs Warehouse, Eventhouse, Mirroring), workspace topology, capacity, orchestration. Writes ADRs. | 2 |
| Data Modeler | Medallion layers, keys, SCD types, star schema, semantic model design (Direct Lake). | 2, 3 |
| Ingestion Engineer | Pipelines, Copy activity, watermarks, CDC, mirroring, streaming. | 3, 4 |
| Transformation Engineer | PySpark notebooks, Spark SQL, T-SQL, MERGE logic, DQ rules. | 4 |
| Test Engineer | Reconciliation, DQ tests, performance tests, eval set for the customer's acceptance criteria. | 5 |
| DataOps Engineer | CI/CD, Git, deployment pipelines, Variable Libraries, alerting, runbooks. | 6, 7 |
| Reviewer | Independent check of every generated artifact against the standards and the ADRs. Cannot edit, only report. | all gates |

## 4. AI principles built into the method

These come from current practice in agentic engineering. Each one maps to a concrete mechanism.

1. **Spec first, code second.** Nothing is generated before the phase's design artifact exists and is approved. The YAML and the ADRs are the source of truth. Code is derived output and is regenerated when the spec changes.
2. **Human gates at decision points, not at every keystroke.** `ai_settings.autonomy` in the YAML sets how far the AI goes without asking: `suggest` (AI proposes, you do everything), `draft` (AI writes files, you approve each gate), `execute` (AI runs the non-destructive actions too, such as deploying to dev). Production deployment and any destructive action always require a gate.
3. **Traceability.** Every design choice is an ADR (`docs/decisions/NNNN-title.md`) with context, options considered, decision and consequences. Every generated artifact lists the ADR and requirement IDs it implements.
4. **Grounded, not remembered.** Standards come from the L1 and L2 files and, for Fabric product facts, from Microsoft Learn. Product behaviour changes often, so the plugin must check Learn before stating limits, SKUs or feature availability, and must mark anything it could not verify as `VERIFY`.
5. **Independent review.** The Reviewer role cannot write what it reviews. It checks standards, security, cost and the requirement trace.
6. **Evals before acceptance.** Each use case in the YAML has acceptance criteria written as checks (row counts, reconciliation tolerance, freshness, query time budget). Test Engineer turns these into runnable tests. A POC is accepted when the checks pass, not when the demo looks right.
7. **Privacy by default.** The YAML declares PII and classification per source. The plugin never puts raw customer data, secrets or connection strings into prompts or generated docs. Samples used for schema inference are masked, and the plugin says which ones it used.
8. **Least privilege for agents.** Generated code uses managed identities and Key Vault references. No secrets are written into notebooks, pipelines or Git.
9. **Reproducibility.** Every phase is re-runnable from the YAML and the state file. Changing one source updates only the artifacts it touches (the plugin tracks which artifact depends on which source ID).
10. **Learning loop.** At each engagement end, lessons go into the L1/L2 knowledge files through a reviewed change, so the next project starts better.

## 5. State and traceability

`.fabric-dlc/state.json` in the customer repo:

```json
{
  "plugin_version": "0.1.0",
  "project_id": "cust-acme-sales",
  "definition_hash": "sha256:...",
  "autonomy": "draft",
  "current_phase": "2-design",
  "phases": {
    "0-define":   {"status": "approved", "gate_by": "Sachin", "gate_at": "2026-11-29"},
    "1-discover": {"status": "approved"},
    "2-design":   {"status": "in_review"}
  },
  "artifacts": {
    "docs/design/medallion.md": {"from": ["sources.sap_orders", "uc.uc1"], "adrs": ["0003"]}
  },
  "open_questions": ["Q-004 SAP extractor licence?"]
}
```

`definition_hash` tells the plugin when the YAML changed since a phase was approved, so it can flag stale phases. The `artifacts` map gives the dependency graph for partial regeneration.

## 6. Repository layout produced in a customer project

```
<customer-repo>/
  project-definition.yaml
  .fabric-dlc/state.json
  docs/
    discovery/         requirements, source profiles, open questions
    design/            architecture, medallion, model, orchestration, security
    decisions/         ADRs
    runbooks/          operations, incident, reprocessing
  backlog/             epics, stories, estimate, sprint plan (markdown or CSV)
  src/fabric/
    workspaces/        workspace and capacity definitions (infra as code where possible)
    variable-libraries/
    lakehouses/ warehouses/ eventhouses/
    notebooks/         bronze/ silver/ gold/ utilities/
    pipelines/         orchestration and ingestion
    sql/               DDL, DML, views, stored procedures
    semantic-models/   Direct Lake model definitions
  tests/               dq/, reconciliation/, performance/, acceptance/
  ops/                 alerts, dashboards, SLA definitions
```

## 7. Open design questions

These are decisions I could not settle for you. Each has a default that the plugin will use until you say otherwise.

1. Default item strategy: Lakehouse everywhere, or Warehouse for the gold layer when the customer's team is T-SQL-first? *Default: Lakehouse for bronze and silver, Warehouse or Lakehouse for gold by team skill, recorded as an ADR.*
2. Code format: notebooks (`.py` source via Git integration) or Spark Job Definitions for production jobs? *Default: notebooks for development, Spark Job Definitions only where the customer asks for a packaged job.*
3. Metadata-driven framework: build a control-table framework once (recommended), or hand-write each pipeline? *Default: metadata-driven, with config in a control table and Variable Libraries for environment values.*
4. Alerting channel: Activator to Teams, Logic Apps, or Azure Monitor? *Default: Activator plus a run-log table, with Teams as the channel.*
5. Autonomy default: `draft`. Change to `execute` once you trust a project's workspace setup.
