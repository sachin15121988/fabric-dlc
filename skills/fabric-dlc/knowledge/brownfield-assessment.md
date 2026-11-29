# Greenfield or brownfield (L1 extension)

Every project starts with a mode decision, recorded in `project.mode` in the YAML:
- **greenfield**: no existing data platform code for this scope. Design from requirements.
- **brownfield**: existing pipelines, notebooks, SQL, ADF or Databricks assets, or existing reports, that must be understood, kept, changed or retired.
- **hybrid**: a new platform being built next to an existing one, with some reuse or migration. Most real enterprise projects are hybrid.

Detection is done in phase 0 by asking, and confirmed by looking at the repo and the workspace inventory in phase 1. If the answer and the evidence disagree, the plugin says so and asks.

## Signals the plugin checks

| Signal | Greenfield | Brownfield |
|---|---|---|
| Repo has pipeline, notebook or SQL files for this scope | none | present |
| Fabric workspaces with items for this domain | none | present |
| ADF factories or Databricks workspaces for this domain | none | present |
| Existing Power BI reports or semantic models | none | present |
| Scheduled jobs in the platforms | none | present |
| Existing documentation or data dictionary | none | partial or outdated |
| Named source owners who can answer questions | optional | required |

## The brownfield assessment (phase 1 extension)

Run `/dlc-assess` (or phase 1 in brownfield mode). Outputs go to `docs/discovery/as-is/`.

1. **Inventory.** List every asset: Fabric items (workspace, type, name, owner, last modified, last run), ADF pipelines, linked services and triggers, Databricks jobs, notebooks, Delta tables, SQL objects, Power BI reports and semantic models. Use the Fabric REST API, the ADF REST API, the Databricks REST API and the repo. Save as `inventory.csv`.
2. **Dependency and lineage.** Map which asset reads and writes which table. Use Fabric lineage view, Unity Catalog lineage, ADF dependencies and parsed SQL/notebook references. Mark each edge as `confirmed` (from the platform) or `inferred` (from code).
3. **Usage.** For each report, table and pipeline: last run, last read, number of consumers if the platform reports it. Unused assets are retirement candidates. Confirm with the owner before retiring anything.
4. **Quality and health.** Failure rate over 30 days, rerun frequency, duplicate logic (two notebooks computing the same metric), hard-coded values, secrets in code (report the location, never the value), missing tests.
5. **Cost and performance.** Biggest CU consumers from Capacity Metrics, longest-running jobs, small-file problems, tables that never vacuum.
6. **Governance.** Workspace roles, RLS and OLS in use, sensitivity labels, unmanaged PII, shared accounts or personal connections.
7. **Business rules.** Extract the business logic that exists only in code (filters, mappings, metric formulas). Each becomes a requirement candidate marked `as-is` so it can be confirmed or changed.
8. **Gap analysis.** Compare the as-is state with the target design from phase 2. Output a table: keep, refactor, rebuild, retire, with effort and risk for each.
9. **Migration strategy.** Choose one: strangler (new pipelines run beside old ones and take over source by source), lift and shift (move with minimal change, then refactor), or rebuild (new design, old system retired at cut-over). Record as an ADR. The default for brownfield is strangler with parallel run and reconciliation.

## Brownfield rules for the plugin

- Never delete or overwrite an existing asset. Generate new artifacts under the new layout and mark the old ones for retirement in the plan.
- Preserve existing business logic. Before changing a metric, add a reconciliation test that compares the old and new results over a fixed window, and record any difference in a decision log.
- Keep the old and new outputs side by side during the parallel run. Cut-over is a gate.
- Record every asset that the plugin did not create in `state.json` under `legacy_assets`, with an owner and a retirement plan.
- If the existing repo does not follow the standards, do not reformat it in one step. Propose a standards-conformance backlog item per area.

## Outputs

- `docs/discovery/as-is/inventory.csv`
- `docs/discovery/as-is/lineage.md` (Mermaid diagram plus a table of edges)
- `docs/discovery/as-is/health-report.md` (usage, failures, cost, governance)
- `docs/discovery/as-is/business-rules.md` (rules found in code, with status)
- `docs/discovery/as-is/gap-analysis.md` (keep, refactor, rebuild, retire)
- `docs/decisions/NNNN-migration-strategy.md`
