# Azure platform standards (L1 extension)

Covers the Azure services that sit next to Fabric in enterprise estates: Azure Data Factory (ADF), Azure Databricks, Key Vault, Entra ID, networking and monitoring. Validated on 2026-11-29 against Microsoft Learn. Anything marked `VERIFY` must be rechecked before it goes into a customer design, because this area changes often.

## 1. Choosing the orchestrator: Fabric pipelines or ADF

Validated facts from Microsoft Learn:
- Fabric Data Factory is described as the next generation of Azure Data Factory. Pipelines in Fabric work directly with lakehouses, warehouses and OneLake shortcuts.
- Fabric pipelines use Fabric capacity pricing (F SKU), so activity runs are billed to capacity. ADF is billed per activity run and per data movement (pay-as-you-go).
- Fabric has built-in deployment pipelines and Git integration. ADF uses ARM templates and repo integration.
- Fabric replaces ADF triggers with Fabric scheduling and event triggers, and replaces Synapse Link with mirroring.
- Fabric pipelines have a 99.9% SLA in line with ADF.
- Known gaps listed by Microsoft (as of the page checked): SSIS integration runtime and managed virtual networks / private endpoints were "to be determined" for Fabric. `VERIFY` before promising private networking in Fabric pipelines.
- Mapping Data Flows in ADF upgrade to Dataflow Gen2 with MDF transforms in Fabric. Check the supported connectors and limitations first.

Decision guide:

| Situation | Recommended orchestrator |
|---|---|
| Fabric-first estate, lakehouse/warehouse targets, no SSIS, no managed VNet need | Fabric pipelines |
| Existing mature ADF estate with many pipelines, linked services and VNet-managed IR | Keep ADF for ingestion; Fabric for Gold and reporting; reassess yearly. Record as ADR. |
| Needs SSIS packages | ADF (SSIS IR) until Fabric has a path. `VERIFY`. |
| Private networking required from the source to the compute | Check `VERIFY` status of managed VNet in Fabric pipelines; otherwise ADF with managed VNet, or a gateway pattern. |
| Databricks-centric transform, ADF for movement only | ADF for movement, Databricks Jobs for transforms, orchestration in ADF or Databricks Workflows. |

Migration (brownfield): use the upgrade planning guide for ADF to Fabric. Migrate pipelines in waves, starting with low-risk ingestion, and run both in parallel with reconciliation until the cut-over is approved.

## 2. Azure Databricks

### Where Databricks fits with Fabric

Validated facts:
- Unity Catalog tables can be read from Fabric in three ways: publishing a Unity Catalog catalog to Fabric (Public Preview), a Fabric "Mirrored Azure Databricks catalog" item (listed as generally available in the Databricks-Fabric integration page), and OneLake catalog federation in the other direction (Databricks querying OneLake data). `VERIFY` each option's status when you design.
- The mirrored item does not copy data. Fabric reads with short-lived credentials from Unity Catalog, refreshed about hourly.
- Mirrored tables are read-only in Fabric. Writes go through Databricks.
- Tables must be Delta Lake (or Delta with Iceberg reads enabled).

Important security point from Microsoft's own documentation: Fabric engines authorise with the identity of the person who configured the connection, and Unity Catalog governance policies (row filters, column masks) are not applied to Fabric users. Controls must therefore be applied again in OneLake security (data access roles on the shortcuts), and tested. Put this in the security design as a risk and an ADR.

Design rules:
- One source of truth per table. Either Databricks owns the table and Fabric reads it through a mirror, or Fabric owns it and Databricks reads it through shortcuts. Do not maintain both as writers.
- Use Unity Catalog for governance of Databricks data and OneLake security for Fabric consumers. Keep the two access models mapped to the same Entra groups (the Microsoft tutorial uses automatic identity management to sync Entra groups).
- Keep Delta table properties consistent across both engines. Test the Power BI Direct Lake path with the Databricks-owned tables before go-live.

### Compute and code

- Use job clusters or serverless compute for scheduled jobs. Use all-purpose clusters for development only.
- Use Databricks Asset Bundles (DAB) for jobs and pipelines as code, with separate targets for dev, test and prod.
- Use Unity Catalog volumes or external locations for file landing. Store the external location and storage credential as Unity Catalog objects, not as secrets in notebooks.
- Use Databricks secret scopes backed by Key Vault where a secret is needed. `VERIFY` current recommendation for Azure Key Vault-backed scopes versus Unity Catalog service credentials.
- Use Git folders (Repos) to link notebooks to the repo. Notebook source as `.ipynb` or `.py` follows the policy in `azure-devops-standards.md` section 7.

## 3. Identity and secrets (Azure-wide)

- Managed identities first. Workspace identities in Fabric, managed identities for Databricks access connectors and ADF, and service principals only where no managed option exists.
- Key Vault is the only secret store. Use RBAC on Key Vault, not access policies, where the vault supports it. `VERIFY` the current default for new vaults in your tenant.
- Enable soft delete and purge protection on production vaults.
- Use Key Vault references in ADF linked services and Fabric connections where the connector supports it.
- Privileged access: Entra PIM for admin roles. Break-glass accounts are documented and monitored.

## 4. Networking

- Private endpoints for Key Vault, storage, Databricks workspace (secure cluster connectivity), and SQL sources where the policy requires it.
- Fabric: `VERIFY` which items support private links and which need the tenant setting. Record the network path per source in the security design.
- On-premises sources: on-premises data gateway for Fabric, self-hosted integration runtime for ADF. Gateway hosts run on dedicated, patched VMs. Two gateway nodes for production.

## 5. Monitoring and alerting

- Azure Monitor and Log Analytics for infrastructure, pipeline and Databricks job telemetry. Diagnostic settings on Key Vault, storage, Databricks and ADF.
- Fabric: Monitoring hub, the run log table described in `fabric-standards.md`, and Activator rules. `VERIFY` which Fabric items emit to Azure Monitor directly.
- Alert routing: P1 to on-call (phone or Teams), P2 and P3 to a Teams channel or ticket. Each alert links to a runbook.
- Azure DevOps dashboards for pipeline health. Azure Cost Management budgets per environment.

## 6. Cost

- Fabric capacity is the main cost; ADF and Databricks charge per use. Model all three in the cost review, and compare them with the sizing from Capacity Metrics.
- Databricks: auto-termination on every cluster, cluster policies per team, job clusters for production, spot instances only where the job tolerates interruption.
- ADF: avoid expensive Copy activity patterns (many tiny copies), use the Copy job or a metadata-driven loop with batching.
- Tag every resource with `project`, `environment`, `owner`, `cost_center`.

## 7. Watchlist: items to re-verify each quarter

| Item | Why it changes | Check |
|---|---|---|
| Fabric pipelines managed VNet / private endpoint support | Listed as "to be determined" when checked | Learn: compare Data Factory docs |
| Databricks to Fabric publish (Public Preview) | Preview to GA | Databricks release notes |
| OneLake security (data access roles) | Preview at check time | Learn: OneLake security |
| Notebook Git format (`.py` vs `.ipynb`) | Format and runtime options | Learn: notebook source control |
| ADF SSIS and managed VNet in Fabric | Roadmap | Learn: compare pages |
| `fabric-cicd` and Fabric CLI | Fast-moving open-source tooling | PyPI and GitHub release notes |
| Databricks Runtime and Fabric Spark runtime versions | Lifecycle and end-of-support | Release notes |
