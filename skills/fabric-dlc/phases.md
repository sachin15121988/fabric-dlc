# Phase briefs

Load only the section for the current phase. Each section lists entry criteria, work, outputs and the gate. Output paths are relative to the customer repo.

---

## Phase 0: define

**Entry:** a customer or project has started. No YAML exists yet, or the YAML is partly filled.

**Work**
1. Copy `templates/project-definition.yaml` from the plugin into the customer repo as `project-definition.yaml`.
2. Interview the user section by section. Ask only for what is missing and blocks the next phase. Group questions, at most 5 per round.
   - Project and use cases first. These drive everything else.
   - Sources next. For each source, confirm the type, connectivity, auth, volume, change detection, PII and freshness.
   - Platform, security and observability last.
3. Fill `UNKNOWN` where the answer is not known. Add each unknown that blocks a decision to `open_questions`.
4. Check internal consistency: every source referenced in a use case exists, each use case has at least one acceptance check, each source has a change-detection method, each PII column is listed under a source.
5. **Constitution.** Run `/dlc-constitution`. It asks about the source control platform (Azure DevOps, GitHub or both, and the primary of record if both), notebook format, orchestrator, commit and client-approval policy, and pilot and production lifecycle. Save `project-constitution.yaml` as draft, then validate it with `scripts/validate_constitution.py`. Record an ADR.
6. Create `.fabric-dlc/state.json` with `definition_hash` and the constitution hash.

**Outputs:** `project-definition.yaml`, `project-constitution.yaml`, `.fabric-dlc/state.json`, `docs/discovery/open-questions.md` (a table of ID, question, owner, blocks, due), the constitution ADR.

**Gate:** user approves the definition and the constitution (two approvals, recorded separately). Show a summary table of sources, use cases, constitution choices and open questions first. Phase 1 does not start until both are approved.

---

## Phase 1: discover

**Entry:** phase 0 approved.

**Work**
0. Determine mode (greenfield, brownfield or hybrid) and scale profile (`project.mode`, `project.scale_profile`). If the mode is brownfield or hybrid, run the assessment in `knowledge/brownfield-assessment.md` first (`/dlc-assess`). Record the mode in an ADR.
1. For each source, write a source profile: system, object list, expected key, change column, estimated volume, load window, known limits (API rate limits, extractor restrictions, file naming, time zone).
2. Use the source's pattern from `source-patterns.md` to pick the ingestion candidate. Note any reason it might not work for this customer.
3. Write requirements per use case as numbered items (REQ-uc1-01 and so on). Each one must be testable. Turn the use case's `acceptance` list into test-ready checks with an ID (ACC-uc1-01).
4. If sample metadata is provided (schema only, or masked sample if the setting allows), run a data-quality profile: null rates, key uniqueness, date ranges, outliers, duplicate keys, encoding issues. Report the results. Do not quote raw values.
5. Identify conflicts: two sources that define the same business entity, metric definitions that differ across sources, late or out-of-order data.

**Outputs:** `docs/discovery/source-profiles/<source_id>.md`, `docs/discovery/requirements.md`, `docs/discovery/dq-profile.md` (if data available), `docs/discovery/conflicts.md`.

**Gate:** user confirms requirements and the list of conflicts with a decision for each.

---

## Phase 2: design

**Entry:** phase 1 approved.

**Work**
1. **Platform topology.** Choose workspace strategy, capacity SKU (justify against volume and concurrency, mark sizing as to-be-validated in phase 5), item types per layer, environment set. Record each choice as an ADR. Use `fabric-standards.md` section 1 as the default. Score the options with `knowledge/architecture-selection.md`, apply `knowledge/scale-profiles.md`, and draw the target and any as-is to target view with the Mermaid templates in `architecture-selection.md`. For orchestration choose Fabric pipelines or ADF using `azure-platform-standards.md` section 1. Record the notebook format decision (`azure-devops-standards.md` section 7).
2. **Ingestion design.** One row per source in a table: pattern, frequency, landing location, watermark or CDC column, delete handling, retry, alert on failure. Use `source-patterns.md`.
3. **Medallion design.**
   - Bronze: raw schema, metadata columns, retention, file or table layout.
   - Silver: business keys, dedupe rule, SCD type per entity, conformance rules, DQ rules with failure policy (quarantine tables).
   - Gold: star schema, grain statement for each fact, conformed dimensions, measures list with definitions.
4. **Orchestration design.** Metadata control table schema, dependency graph between pipelines, schedule, reprocessing strategy (partition overwrite or merge replay), idempotency rule.
5. **Semantic model.** Direct Lake by default. Tables, relationships, RLS roles from the YAML. Note any unsupported feature in the chosen mode as `VERIFY`.
6. **Security design.** Workspace role mapping, RLS and OLS, sensitivity labels, network path per source, secret storage.
7. **Observability design.** Run log schema, metrics, alert rules with severity matching the YAML, dashboard list, runbook list.
8. **Traceability matrix.** Requirement to design element to test (ACC IDs).

**Outputs:** `docs/design/architecture.md`, `docs/design/ingestion.md`, `docs/design/medallion.md`, `docs/design/model.md`, `docs/design/orchestration.md`, `docs/design/security.md`, `docs/design/observability.md`, `docs/design/traceability.md`, and ADRs in `docs/decisions/`.

**Gate:** user approves design. Highlight every ADR that departs from the defaults, and every `VERIFY` item.

**Reviewer check before the gate:** standards compliance (`fabric-standards.md`), every requirement mapped, every source has an ingestion path and an alert, no PII in gold without a labelled reason, no hard-coded environment values.

---

## Phase 3: plan

**Entry:** phase 2 approved.

**Work**
1. Break the design into epics (one per layer or source group), then stories. Each story has: ID, description, artifact paths it creates, requirement IDs, acceptance IDs, dependencies, estimate range.
2. Set the POC scope if `delivery_stage` is POC: the smallest set of use cases and sources that proves the riskiest assumptions. Name the assumptions explicitly.
3. Propose sprints or phases with a goal for each. Add a risk register (top 5, with mitigation).
4. Identify the first spike or proof: for example, a 1-hour test of the SAP extractor, or a load test on the capacity.

**Outputs:** `backlog/epics.md`, `backlog/stories.csv` (ID, title, epic, artifact, requirements, acceptance, depends_on, estimate), `backlog/sprint-plan.md`, `backlog/risks.md`.

**Azure DevOps sync (after the gate only):** run `/dlc-backlog-sync` to create or update Epics, Features, Stories and Tasks in Azure Boards. It does a dry run first and shows the diff. Each item carries its story ID so re-runs do not duplicate.

**Gate:** user approves scope and plan.

---

## Phase 4: build

**Entry:** phase 3 approved. Build one story at a time, in dependency order.

**Work, per story**
1. Confirm the design section the story implements is approved.
2. Generate the artifact in the path the story names. Follow these rules:
   - Notebooks: follow the `.ipynb` policy in `azure-devops-standards.md` section 7 (outputs stripped before commit). Parameterised (no hard-coded paths or IDs), idempotent writes (MERGE or partition overwrite), logging to the run log table, DQ checks through the shared utility, no `print` as the only log.
   - Pipelines: call notebooks and stored procedures with parameters from the control table. Set retries from the YAML. Write run start and end to the run log.
   - SQL: explicit column lists, no `SELECT *` in gold, schema-qualified names.
   - Config: Variable Libraries for environment values.
   - Every file has a header with the story ID, requirement IDs and ADR numbers.
3. Generate unit or DQ tests for the artifact in `tests/`.
4. Run the Reviewer on the artifact. Fix findings or record them as accepted risk.
5. Update `state.json` `artifacts`.

**Outputs:** files under `src/fabric/`, tests under `tests/`, a build log in `docs/build/<story-id>.md`.

**Gate:** user approves each batch of stories (suggest one epic at a time). In `execute` mode, the AI may deploy the batch to a dev workspace after the Reviewer passes, but only if dev is configured.

---

## Phase 5: validate

**Entry:** a build batch is approved and deployed to test or dev.

**Work**
1. **Reconciliation.** Source to bronze row counts and checksums per load window. Bronze to silver counts with the expected reject count. Silver to gold totals per key measure. Tolerance from the acceptance criteria.
2. **Data quality.** Run every DQ rule. Report pass or fail counts, quarantine volumes and sample reasons (masked).
3. **Acceptance.** Run each ACC ID check. Record pass, fail or not testable, with evidence.
4. **Performance.** Measure refresh time, query time on the largest expected view, pipeline duration per source and total load window. Compare with budgets from the YAML. Record capacity utilisation from the Capacity Metrics app if available, and use it to confirm or revise the SKU in an ADR.
5. **Failure drills.** Re-run a failed load, replay a day, simulate a schema change, and confirm the alert fires.
6. **Customer review.** Produce a short acceptance pack: what was tested, what passed, what failed, what changed in the design.

**Outputs:** `tests/reports/<date>-reconciliation.md`, `tests/reports/<date>-acceptance.md`, `tests/reports/<date>-performance.md`, `docs/validation/poc-summary.md`.

**Gate:** customer sign-off recorded in `state.json`. If any ACC check fails, return to phase 2 or 4 with the failure as the input.

---

## Phase 5b: pilot

**Entry:** phase 5 accepted, and the constitution sets `lifecycle.pilot_required: true`. Skip only with an ADR that names the reason.

**Work**
1. Put the pilot on production-like data in a pilot workspace (the test environment, or a pilot slice of prod if the constitution allows). Use the pilot users from the constitution.
2. Give pilot users a short guide: what the data is, what it is not, how to report a problem.
3. Track the success criteria from the constitution every working day. Record each issue with severity and owner.
4. Hold a review at the midpoint and at the end. Decide: go, go with changes, or no-go.

**Outputs:** `docs/pilot/pilot-plan.md`, `docs/pilot/pilot-log.csv`, `docs/pilot/pilot-report.md` (criteria met or missed, issues, decision).

**Gate:** pilot go or no-go, approved by the business owner.

---

## Phase 6a: production readiness

**Entry:** pilot go.

**Work**
1. Run the production readiness checklist in `knowledge/industry-references.md`. Mark each item done, not applicable (with reason), or open.
2. Confirm the change record and CAB approval where the scale profile requires it.
3. Confirm the rollback plan by a test in test, not on paper.
4. Confirm the support model, the escalation path and the handover date.

**Outputs:** `docs/deployment/readiness-checklist.md`, the change record, the rollback note.

**Gate:** G7 (production readiness). Production deployment is a separate gate after this one.

---

## Phase 7a: hypercare and handover

**Entry:** production deployed.

**Work**
1. Hypercare for the weeks set in the constitution: daily triage, extra monitoring, faster response targets.
2. Hand over to the operations team: runbooks walkthrough, access transferred, alert ownership transferred, knowledge transfer session recorded in `docs/handover/`.
3. At the end of hypercare, close the hypercare log and move any open items to the backlog.
4. Retire legacy assets according to the constitution's decommission policy, after the parallel run is reconciled. Each retirement is a gate (G8).

**Outputs:** `docs/handover/handover-pack.md`, `ops/hypercare-log.csv`, retirement records.

**Gate:** handover accepted by the operations owner.

---

## Phase 6: deploy

**Entry:** phase 5 accepted.

**Work**
1. Set up source control per `azure-devops-standards.md` (Azure DevOps repo, branch policies, pipelines, environments with approvals). Folder layout from `ARCHITECTURE.md` section 6, branch strategy from the YAML. Connect each Fabric workspace to Git.
2. Set up deployment: Fabric deployment pipelines (or the chosen method) across dev, test and prod. Environment values live in Variable Libraries, not in code.
3. Set up identities and secrets: workspace identities, Key Vault references, connection owners, and a documented break-glass procedure.
4. Promote to test, then prod. Each promotion is a gate. Production promotion shows a diff of changed items and a rollback plan.
5. Write runbooks: daily operations, failed-load recovery, reprocessing a date range, adding a source, rotating credentials.

**Outputs:** `src/fabric/` committed, `docs/runbooks/*.md`, `docs/deployment/environments.md`, `docs/deployment/release-<version>.md`.

**Gate:** each promotion approved. Production always requires a gate, regardless of autonomy.

---

## Phase 7: operate

**Entry:** production live.

**Work**
1. Confirm monitoring is live: run log populated, freshness dashboard, alert rules tested in phase 5 still firing, Capacity Metrics app reviewed weekly.
2. Track SLA attainment per use case from the run log: freshness lag, failure count, DQ failure rate.
3. Incident handling: record each incident in `ops/incidents/<date>-<slug>.md` with timeline, root cause, fix, prevention (ADR or backlog item).
4. Cost review monthly: capacity utilisation, idle time, dev capacity pause schedule, storage growth, small-file and vacuum status on large tables.
5. Improvement backlog: schema drift handling, new sources, performance tuning. Feed lessons into the L1 and L2 knowledge files through a reviewed change.

**Outputs:** `ops/sla-report-<month>.md`, `ops/cost-review-<month>.md`, incident notes, updated backlog.

**Gate:** monthly review with the customer or with the team lead.
