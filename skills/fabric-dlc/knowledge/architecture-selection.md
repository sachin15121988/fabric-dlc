# Architecture selection (L1 extension)

How the Solution Architect chooses the architecture in phase 2. The method is the same for every project. Only the inputs change.

## Method

1. **Collect the drivers.** From the YAML and the phase 1 requirements, list the drivers: volume, freshness, sources and their connectivity, team skills, existing platforms (brownfield), compliance, cost ceiling, time to POC, and consumers.
2. **Set the scale profile** (`scale-profiles.md`).
3. **Generate options.** For each layer decision (ingestion, storage, transform, serving, orchestration, governance), list two or three realistic options. Do not list options the platform cannot support.
4. **Score.** Score each option 1 to 5 against each driver. Use weights from the drivers (the customer's top three priorities get weight 3). Multiply and sum. The score is a guide, not a decision.
5. **Check the hard constraints** before the score counts: compliance, data residency, required SSIS or private networking, required skills the customer already has. A failed constraint removes the option, whatever its score.
6. **Recommend** the top option, name the runner-up, and write an ADR with the trade-offs, including what would change the decision.
7. **Validate** the recommendation in the POC. Each ADR lists the assumption it depends on, and phase 5 tests it.

## Decision matrix (default criteria)

| Decision | Options | Main drivers |
|---|---|---|
| Storage and table format | OneLake Delta in Lakehouse; Warehouse tables; Databricks Unity Catalog Delta (mirrored or federated) | Team skills, Spark vs T-SQL, existing Databricks, governance model |
| Gold serving | Direct Lake semantic model; Import semantic model; DirectQuery; Warehouse SQL endpoint | Volume, refresh budget, query latency, capacity size |
| Orchestration | Fabric pipelines; ADF; Databricks Workflows | Existing estate, networking needs, SSIS, cost model |
| Transform engine | Fabric Spark notebooks; Databricks; T-SQL in Warehouse; Dataflow Gen2 | Skills, volume, existing investment, low-code need |
| Streaming | Eventstream to Eventhouse; Eventstream to Lakehouse; Databricks Structured Streaming | Latency, query style (KQL vs Spark), existing platform |
| Ingestion of operational DBs | Mirroring; Copy activity; CDC via native tools | Source support for mirroring, delete handling, cost |
| Governance | OneLake security; Unity Catalog; both with one identity source | Where data is written, where it is read |
| Environments and CI/CD | Fabric deployment pipelines; `fabric-cicd` with Azure DevOps | Existing Azure DevOps use, approval model |

## Starter scoring example (for illustration)

Customer: medium, 2 TB, Fabric-first, team strong in SQL, one Databricks workspace already used by a data science team.

| Option (gold storage) | Volume fit (w2) | Skills fit (w3) | Existing estate (w2) | Governance (w1) | Weighted total | Hard constraint | Result |
|---|---|---|---|---|---|---|---|
| Lakehouse gold + Direct Lake | 5 | 3 | 4 | 4 | 34 | none | Recommended |
| Warehouse gold + Direct Lake | 4 | 5 | 4 | 4 | 38 | none | Strong runner-up, higher if T-SQL skill is decisive |
| Databricks Delta gold via mirror | 4 | 2 | 5 | 2 | 27 | Read-only in Fabric; governance gap noted | Only if Databricks owns gold |

Read the table as a recommendation for discussion: the Warehouse option wins on skills, so the ADR must state that the decision depends on the team's skills, and the plugin asks the user to confirm the skill assumption.

## Reference diagrams (Mermaid)

Use Mermaid in the markdown design docs. It renders in GitHub and in Azure DevOps wikis and repos.

### Target medallion on Fabric

```mermaid
flowchart LR
  subgraph Sources
    S1[(SAP)]
    S2[(SQL Server via gateway)]
    S3[SaaS API]
    S4[SFTP files]
  end
  subgraph Fabric capacity
    subgraph Bronze
      B[(lh_bronze)]
    end
    subgraph Silver
      SL[(lh_silver)]
    end
    subgraph Gold
      G[(lh_gold or wh_gold)]
    end
    SM[Direct Lake semantic model]
  end
  S1 & S2 & S3 & S4 --> B --> SL --> G --> SM
  Ctl[(ops control and run log)] -. parameters and status .- B & SL & G
  SM --> PBI[Power BI reports]
```

### Brownfield as-is to target (strangler)

```mermaid
flowchart LR
  subgraph AsIs[Existing]
    ADF1[ADF pipelines] --> DB1[(Databricks Delta)]
    DB1 --> PBI1[Legacy reports]
  end
  subgraph Target[New Fabric platform]
    FP[Fabric pipelines] --> LB[(lh_bronze)] --> LS[(lh_silver)] --> LG[(gold)] --> SM2[Direct Lake]
  end
  DB1 -. shortcut or mirror, read-only .-> LB
  PBI1 -. retire after parallel run .- SM2
```

## Anti-patterns the plugin should flag

- Two engines writing the same table.
- Gold reports reading bronze directly.
- A single workspace for dev and prod.
- Environment IDs hard-coded in notebooks.
- Pipelines that contain business logic in expressions.
- Using Databricks mirror as if Unity Catalog policies protect Fabric readers (they do not; see `azure-platform-standards.md`).
- Choosing a Warehouse and Spark notebooks for the same layer without a reason.
- Full reloads of large tables on every run.
