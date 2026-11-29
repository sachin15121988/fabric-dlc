# AI-DLC governance: approvals, rules, traceability, security (L1 extension)

This file is the rulebook the Reviewer enforces. It answers five questions a customer or an auditor will ask: who approves what, which rules the AI must follow, how each requirement is traced to code and deployment, how data and secrets are protected, and how the AI's own behaviour is controlled.

## 1. Human approval matrix

Every gate is recorded in `.fabric-dlc/state.json` and, where Azure DevOps is used, as an approval on the related work item or PR.

| Gate | Decision | Approver (default) | Evidence |
|---|---|---|---|
| G0 Definition approved | YAML complete for phase 1 | Project lead (you), plus customer business owner | YAML hash, open question list |
| G1 Requirements approved | Requirements, conflicts resolved | Business owner, data owner per source | `requirements.md`, conflict decisions |
| G1b Mode and scale confirmed | Greenfield or brownfield; scale profile | Project lead | ADR |
| G2 Design approved | Architecture, ADRs, security design | Solution architect, security reviewer for restricted data | ADRs, traceability matrix |
| G3 Plan approved | Backlog, scope, sprint plan | Project lead, customer sponsor | `backlog/`, ADO work items |
| G4 Code merged | PR approved, pipeline green | Two reviewers (one senior) | PR, validation pipeline result |
| G5 Acceptance | ACC checks pass, customer sign-off | Customer business owner | acceptance pack |
| G6 Promote to test | Deployment and smoke test pass | Release manager | environment approval in Azure DevOps |
| G7 Promote to prod | Change record, rollback plan, diff | Release manager and change board | environment approval and CAB record |
| G8 Destructive or schema change | Drop, rename, schema change, retention change | Data owner plus project lead | ADR, backup confirmation |
| G9 Capacity or cost change | SKU change, new capacity | Platform owner and finance contact | cost note |

Rules:
- The AI never approves its own gate. It can only mark `in_review`.
- A person who authored an artifact cannot be the only reviewer of it.
- An approval is valid only for the artifact version it names. If the artifact changes, the approval is stale and the state file marks it so.
- Approvals in Azure DevOps (environments and PR votes) are the source of truth for code. The state file mirrors them.

## 2. Autonomy levels

From `ai_settings.autonomy` in the YAML:

| Level | AI may | AI may not |
|---|---|---|
| suggest | propose in chat | write files, touch any system |
| draft | write files in the repo, create local tests, create backlog files, run local lint and unit tests | call Fabric or Azure DevOps APIs, create work items, commit |
| execute | also create work items in a dev project, open draft PRs, run the dev pipeline, deploy to dev | merge PRs, deploy to test or prod, delete anything, change permissions or capacity |

Under every level: no production action, no deletion, no permission change without a gate in the approval matrix.

## 3. The rule set (enforced by the Reviewer)

Each rule has an ID. Artifacts that break a rule are rejected, or the break is recorded as an accepted risk with an ADR.

### Platform and design rules
- **R-PLAT-01** Medallion layers are separate; gold reads only silver; silver reads only bronze.
- **R-PLAT-02** One writer per table. Two engines never write the same table.
- **R-PLAT-03** Environment values come from Variable Libraries or pipeline variables, never from code.
- **R-PLAT-04** Every production item has a named owner in its header and in the YAML.
- **R-PLAT-05** Capacity and workspace names follow the naming pattern in the YAML.

### Data rules
- **R-DATA-01** Bronze keeps the source data as delivered, with metadata columns.
- **R-DATA-02** Every silver table has a documented business key and a DQ rule set.
- **R-DATA-03** Load operations are idempotent. Re-running a window does not duplicate rows.
- **R-DATA-04** PII columns are listed in the YAML and masked or access-controlled in gold.
- **R-DATA-05** Reconciliation tests exist for each gold fact.

### Code rules
- **R-CODE-01** No secrets, tokens, connection strings or keys in any file, notebook output or log. Secret scan runs in CI.
- **R-CODE-02** Notebooks are parameterised and contain no outputs with data when committed.
- **R-CODE-03** Every artifact header lists story ID, requirement IDs and ADR IDs.
- **R-CODE-04** No `SELECT *` in gold SQL. No unparameterised dynamic SQL built from user input.
- **R-CODE-05** Every new Python utility has unit tests.

### Operations rules
- **R-OPS-01** Every pipeline writes start and end to the run log table.
- **R-OPS-02** Every P1 and P2 alert links to a runbook.
- **R-OPS-03** Production deployments come from the approved branch and pipeline only (branch control check).
- **R-OPS-04** Rollback notes exist for every release.

### Security and governance rules
- **R-SEC-01** Access is granted to Entra groups, not individuals.
- **R-SEC-02** Restricted data is never exported to dev or test without a masking step approved by the data owner.
- **R-SEC-03** Unity Catalog or source-side policies are re-applied in OneLake security when Fabric reads Databricks data (see `azure-platform-standards.md`).
- **R-SEC-04** Network exposure matches the YAML `security.network` setting.

### AI-specific rules
- **R-AI-01** The AI states its sources for every platform fact (Learn link or `VERIFY`).
- **R-AI-02** The AI never sends raw data or secret values in a prompt. The setting `ai_settings.data_in_prompts` is enforced.
- **R-AI-03** Generated code is reviewed by the Reviewer role and by a human before merge.
- **R-AI-04** Every AI-generated artifact is marked in its header as `generated: true` with the plugin version and the date.
- **R-AI-05** The AI records the assumptions it made in `docs/decisions/` or the story, so a human can challenge them.

## 4. Traceability model

```
Business goal
  └─ Use case (uc1)                     YAML use_cases
       └─ Requirement (REQ-uc1-01)      docs/discovery/requirements.md
            ├─ Acceptance check (ACC-uc1-01)   tests/acceptance
            ├─ Design element            docs/design/*, ADR NNNN
            └─ Story (ADO work item)     backlog/stories.csv, AB#id
                 └─ Artifact            src/fabric/... header
                      └─ Commit / PR    AB#id in message
                           └─ Pipeline run   Azure DevOps build ID
                                └─ Deployment   environment record, release note
```

The Reviewer can answer "which requirement does this notebook serve, and which test proves it?" from this chain alone. `docs/design/traceability.md` holds the full matrix and is regenerated when requirements change.

## 5. Security of the AI workflow

- Prompts and generated files may contain schema, names and business rules. They must not contain customer data values, credentials, or personal data. Use masked samples only where the YAML allows it.
- Tool access is scoped by role. The Discovery role has read-only access to the repo and the metadata. The Build role has write access to the repo branch only, not to any environment. The DataOps role has the deployment identity only through the pipeline, never on a developer machine.
- Every AI-driven change to a shared environment goes through a pipeline, not a direct API call from a laptop.
- Keep the plugin version and the model version in the state file. A model change is a change of the AI tooling, and it is recorded and re-evaluated against the eval set in phase 5.

## 6. Evals for the AI itself

Measure the plugin on its own output, not only on the data platform:
- **Standards pass rate**: share of generated artifacts that pass the Reviewer on the first run.
- **Rework rate**: share of artifacts changed by a human before merge, and why.
- **Requirement coverage**: share of requirements with a design element, a story and an acceptance test.
- **Hallucination check**: share of Fabric or Azure facts with a Learn link, and share of `VERIFY` items resolved before the gate.

Store results in `.fabric-dlc/metrics.jsonl` (see `productivity-metrics.md`).

## 7. Responsible use

- The customer is told in the kickoff which parts are AI-generated and which parts a person checked.
- No customer data is used to train any model by the plugin. Confirm with the model provider's terms for the customer's tenant before use.
- Outputs that affect people (for example, a customer scoring model) need a fairness and transparency review, recorded in the design docs.
