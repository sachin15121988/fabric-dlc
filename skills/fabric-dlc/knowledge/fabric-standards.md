# Fabric platform standards (L1)

These are the default decisions. A project can override any of them, but the override must be an ADR. Items marked `VERIFY` must be checked against current Microsoft Learn before you state them to a customer, because Fabric features, limits and SKUs change.

## 1. Capacity and workspaces

- **Workspace per environment per domain** is the default (`{project}-{env}` or `{domain}-{env}`). Split further by layer (`-bronze`, `-gold`) only when teams, security boundaries or deployment cadence differ. More workspaces mean more governance, but fewer shared-access mistakes.
- **Capacity:** size from measured CU use, not from list price. Run the POC on a representative load, read the Capacity Metrics app (smoothing and throttling views), and size for peak plus headroom. Do not run dev, test and prod on the same small SKU at the same time.
- **Dev capacity:** pause outside working hours, or use a smaller SKU. Record the schedule in an ADR.
- **Billing:** reserved capacity for steady production workloads, pay-as-you-go during POC. `VERIFY` current reservation terms.
- **Region:** place capacity in the customer's residency region (YAML `regions`). Check that every item type used is available in that region (`VERIFY`).
- **Workspace identity:** use it for connections to sources and to Key Vault, instead of user accounts.

## 2. Item choice per layer

| Situation | Default |
|---|---|
| Bronze and silver, Spark-heavy transforms, files, streaming micro-batch | Lakehouse |
| Gold for a T-SQL-first team, many T-SQL stored procedures, heavy DML | Warehouse |
| Gold for a Spark or Python team, or to share with Spark consumers | Lakehouse |
| Real-time or log or telemetry data, KQL-based analysis | Eventhouse |
| Ingestion of supported operational databases with near-real-time replication | Mirroring (check supported sources, `VERIFY`) |
| Low-code ingestion, few transforms, business users own it | Dataflow Gen2 (note the cost and performance trade-off in an ADR) |

Record the mixed decision in an ADR when layers use different items. Cross-item queries use shortcuts or the SQL endpoint, not copies, unless there is a reason to copy.

## 3. Medallion rules

**Bronze**
- Store the raw data as delivered, with metadata columns `_ingest_ts`, `_source_id`, `_batch_id`, `_file_name` (where a file).
- Keep history. Do not overwrite bronze except to replay a window, and log the replay.
- Keep the source schema. Detect drift by comparing with the stored schema and raise a P3 alert on change.

**Silver**
- One row per business key at the grain of the entity. Deduplicate by business key and latest change timestamp, or by the change sequence where the source has one.
- Cast types explicitly. Standardise codes and time zones (store UTC, convert at gold or in the semantic layer).
- SCD2 for dimensions that need history, using `valid_from`, `valid_to`, `is_current`. Use MERGE, and make it idempotent on rerun.
- Data quality rules run here. Failing rows go to a quarantine table with the rule ID and batch ID. Do not drop them silently.

**Gold**
- Star schema. Fact tables declare their grain in the first line of the model doc.
- Surrogate keys on dimensions. Date dimension from a generated calendar.
- Measures defined once, in the semantic model, not repeated in SQL views.
- No PII in gold unless the use case requires it and the column is labelled and access-controlled (OLS or RLS).

## 4. Delta table and performance defaults

- Use Delta for every table in Lakehouses and Warehouses.
- **File sizing:** aim for files of roughly 128 MB to 1 GB. Compact small files with OPTIMIZE on a schedule for tables with frequent small writes. `VERIFY` current guidance on V-Order and Fabric Spark optimisation defaults for the runtime in use.
- **Clustering vs partitioning:** partition only on low-cardinality columns with a large table (typically a date or a month). For other query patterns, use liquid clustering or Z-order where the runtime supports it (`VERIFY`).
- **VACUUM:** keep the default retention unless a compliance rule says otherwise. Record any change in an ADR, because it affects time travel and recovery.
- **Power BI:** Direct Lake on gold tables. Keep the column count and table size within the Direct Lake limits in force for the SKU (`VERIFY`). Avoid fallback to DirectQuery by checking the query plan in the POC.
- **Spark:** size the session per layer. Bronze ingestion is I/O bound, silver is shuffle bound, gold is join bound. Record the chosen pool and session config in the notebook header.

## 5. Ingestion rules

- Prefer the native connector and the Copy activity for bulk loads. Use parallel copy and partitioned reads for large initial loads.
- Incremental load by watermark where the source has a reliable, indexed, monotonically increasing column. Store the high watermark in the control table only after the batch commits.
- Use CDC or log-based replication where the source supports it and deletes matter. If the source has no delete signal, compare keys periodically (snapshot compare) and record the cost.
- Files: land in a landing area, move to processed after a successful load, quarantine on failure. Keep file names as the idempotency key.
- Streaming: Eventstream to Eventhouse for KQL analysis, or to a Lakehouse table for medallion use. Record the retention decision.
- Never run a full reload of a large table in production without a gate.

## 6. Orchestration rules

- Pipelines orchestrate. Notebooks and SQL do the work. Keep logic out of pipeline expressions beyond simple parameter passing.
- **Metadata-driven** by default: a control table lists sources, objects, load type, watermark column, target and schedule. One generic pipeline reads it. New sources are rows, not new pipelines.
- Every activity has a retry policy from the YAML. Failures after retries fire an alert.
- Writes are idempotent: MERGE on business key, or overwrite on partition. Replaying a window must not duplicate data.
- Dependencies: bronze before silver, silver before gold, per source group. Do not let gold refresh when a silver dependency failed. Record the rule.
- Use environment parameters from Variable Libraries. No hard-coded workspace or item IDs.

## 7. Monitoring and alerting

- **Run log table** (`ops.pipeline_run_log`): run ID, pipeline, source ID, layer, start, end, status, rows read, rows written, rows rejected, watermark before and after, error message (sanitised), trigger type.
- **DQ log table** (`ops.dq_result`): run ID, rule ID, layer, table, pass or fail, failing row count, threshold, timestamp.
- **Freshness check:** for each use case, compare the latest successful gold load with the freshness SLA. Alert on breach.
- **Reconciliation:** daily row count and total checks for key measures, source to gold. Alert when outside tolerance.
- **Alerting:** Fabric Monitoring hub for run status, Activator rules on the run log for breach conditions, delivery to Teams (default) or email. Severity follows the YAML matrix. Test every alert in phase 5 with a forced failure.
- **Capacity:** weekly review of the Capacity Metrics app. Alert on sustained throttling.
- `VERIFY` current Activator and Monitoring hub capabilities for your tenant.

## 8. Security

- Workspace roles assigned to Entra groups, never to individual users, except for break-glass.
- Least privilege: contributors can build, viewers can read the semantic model, nobody gets admin by default.
- Secrets in Key Vault. Connections use workspace identity or managed identity where supported. Service principals only with a documented rotation process.
- RLS and OLS defined in the semantic model or the SQL endpoint, and tested with each role (test as the role, not as an admin).
- Sensitivity labels on lakehouses, warehouses and semantic models. Labels are inherited where supported; check.
- Network: private endpoints or managed VNet where the YAML requires them. `VERIFY` which items support each network option.
- Audit: keep the Fabric audit log for the retention period the customer requires.

## 9. Source control and deployment

- Git integration for each workspace, with Azure DevOps as the source-control provider (validated on Learn). Items are stored as folders named `<name>.<Type>`. Notebooks are stored as `<name>.Notebook/notebook-content.py` (PySpark) plus `.platform`. Full Azure DevOps rules are in `azure-devops-standards.md`.
- Trunk-based development with short-lived feature branches and a protected main branch, unless the YAML states otherwise.
- Deployment pipelines (dev to test to prod) or a CI/CD tool that calls the Fabric REST API. Use parameters or Variable Libraries for each stage.
- Every release has a version tag, a changelog entry and a rollback note.
- Do not edit items directly in prod. All changes come through Git and a promotion.

## 10. Code standards

- PySpark: type hints where practical, functions over long notebooks, shared utilities for logging, DQ and config, no hard-coded paths, `spark.conf` settings declared at the top.
- SQL: lowercase keywords or a single style in the project, CTEs over nested subqueries, explicit column lists, schema-qualified names, comments on non-obvious logic.
- Naming: `bronze.<source>_<object>`, `silver.<entity>`, `gold.fact_<process>`, `gold.dim_<entity>`. Columns in snake_case.
- Tests: every silver transform has at least one row-level DQ test and one reconciliation test. Every gold fact has a grain test (no duplicate grain keys) and a total reconciliation test.
- Every notebook and pipeline has a header with purpose, owner, inputs, outputs, requirement IDs, ADR IDs and last-changed date.

## 11. Cost controls

- Track CU use per workload type (ingestion, transform, refresh, query) in the Capacity Metrics app. Attribute cost to use cases where possible.
- Stop unused or duplicate items. Remove intermediate tables that have no consumer.
- Watch storage growth and retention. Set a review for tables above an agreed size.
- Schedule heavy jobs outside peak business hours, and do not run concurrent heavy jobs on small SKUs.

## 12. Azure DevOps and Azure alignment

- Source control, backlog, pipelines and approvals: `azure-devops-standards.md`. Azure DevOps is the default provider for Git integration and CI/CD in this practice.
- Notebook authoring policy (`.ipynb` vs Fabric-native format): `azure-devops-standards.md` section 7. Decide it once in phase 2 as an ADR.
- ADF, Databricks, Key Vault, networking and monitoring: `azure-platform-standards.md`. Check the orchestrator choice (Fabric pipelines vs ADF) there.
- Scale and sizing by data volume: `scale-profiles.md`.
- Brownfield (existing estate): `brownfield-assessment.md`.
- Rules, approvals and traceability: `ai-dlc-governance.md`. Productivity measures: `productivity-metrics.md`.
