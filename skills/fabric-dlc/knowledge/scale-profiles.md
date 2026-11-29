# Scale profiles (L1 extension)

Pick one profile in phase 0 (`project.scale_profile`). The profile sets the default architecture, the level of ceremony in the process, and the depth of the outputs. Thresholds are guidance, not rules; the Solution Architect can move a project up or down with an ADR.

## Profiles

| | Small (S) | Medium (M) | Large (L) | Enterprise (E) |
|---|---|---|---|---|
| Typical data volume (total, raw) | under 100 GB | 100 GB to 10 TB | 10 TB to 100 TB | over 100 TB, or many domains |
| Daily increment | under 10 GB | 10 to 500 GB | 0.5 to 5 TB | over 5 TB |
| Sources | 1 to 5, mostly files and SaaS | 5 to 20, mixed | 20 to 60, mixed including on-prem | 60+, many domains and regions |
| Team | 1 to 3 engineers | 3 to 8 | 8 to 20 | 20+ across several teams |
| Use cases | 1 to 5 dashboards | 5 to 20 | 20 to 100 | 100+, several business units |
| Freshness | daily | hourly to daily | hourly to near real-time | mixed, per use case |
| Environments | dev and prod | dev, test, prod | dev, test, prod, plus DR or pre-prod | dev, test, pre-prod, prod, DR |
| Workspace strategy | single workspace per env, or one per env plus gold | per env per domain | per env per layer per domain | per env per domain per layer, with a platform workspace |
| Orchestration | hand-built pipelines acceptable | metadata-driven, control table | metadata-driven, mandatory | metadata-driven, plus a central framework repo |
| Code | notebooks in repo | notebooks plus shared library | shared library in a package, versioned | shared library, CI for every change, template repos |
| Architecture default | Lakehouse (one), Power BI import or Direct Lake | Lakehouse bronze and silver, Warehouse or Lakehouse gold | Lakehouse medallion, Direct Lake, Eventhouse if streaming | Multi-workspace medallion, central governance, Databricks or ADF where justified |
| Governance | light: RBAC, labels | standard: RBAC, RLS, labels, DQ alerts | full: OLS/RLS, lineage, audit, cost ownership | full plus data product catalogue, data contracts, formal change board |
| Approvals | 1 gate per phase, prod gate | standard gates | gates plus change advisory for prod | gates plus change advisory, CAB, security sign-off |
| DR | backup and re-run | documented re-run plus cross-region copy for critical gold | cross-region replication for critical data, tested quarterly | tested DR runbook per tier, RTO and RPO per use case |
| Documentation | short design doc, ADRs for key choices | full design set | full design set plus runbooks and data dictionary | full set, data catalogue, data contracts, operating model |
| Typical duration (POC to prod) | 4 to 8 weeks | 2 to 4 months | 4 to 9 months | 9+ months, in waves |

## How the profile changes the plugin's behaviour

- **Phase 2 design**: S uses one lakehouse and one workspace per env. M and above split workspaces. E adds a platform workspace for shared utilities and a data contract per published gold product.
- **Phase 3 plan**: S can have a single backlog of 20 to 40 stories. E needs epics per domain and release trains.
- **Phase 4 build**: S can skip the shared library. M and above must use one.
- **Phase 5 validate**: the reconciliation depth scales with volume. S can reconcile totals per day. L and E reconcile per partition and keep a checksum per load window.
- **Phase 6 deploy**: S can deploy with `fabric-cicd` from one pipeline. E needs a release calendar and change advisory approval.
- **Phase 7 operate**: monitoring scales from the run log table (all profiles) to a central observability dashboard and an on-call rota (L and E).

## Sizing rules of thumb

These are starting points to be replaced by measured data from the POC (Capacity Metrics app).

- Fabric capacity: size on measured CU-seconds per day for the heaviest hour, plus headroom for refresh and concurrent queries. Start at F8 or F16 for S, F32 to F64 for M, F128 and up for L, and only after measurement for E. `VERIFY` current SKU sizes and pricing.
- Spark: use small node sizes for S and M. Use autoscale for L and E ingestion, and pin sessions for the gold layer.
- Partitioning: partition only tables above roughly 1 TB, and only by a date or month column with a low number of distinct values.
- Files: target 128 MB to 1 GB files. For S, optimise weekly. For M and above, optimise daily on tables with frequent small writes.

## Choosing the profile

Answer these in phase 0 and let the Solution Architect confirm:
1. How much raw data at go-live, and how much per day, in year one and in year three?
2. How many engineers will work on the platform after go-live?
3. How many use cases and business units?
4. Which freshness is the strictest SLA?
5. Are there regulatory or DR obligations?

Take the largest profile that any two of these answers point to. Record it in an ADR. Revisit at the end of the POC.
