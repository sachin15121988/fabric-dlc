---
description: Run a brownfield assessment of an existing data platform (inventory, lineage, health, gap analysis) before designing changes
argument-hint: [optional: workspace names, ADF factory or Databricks workspace to scope the assessment]
---

Use the fabric-dlc skill with `knowledge/brownfield-assessment.md` to assess the existing estate for this project. Scope it to $ARGUMENTS if given, otherwise ask me which Fabric workspaces, ADF factories, Databricks workspaces and repos are in scope.

1. Confirm the mode is brownfield or hybrid in `project-definition.yaml`. If it is greenfield, say so and stop.
2. Read-only only. Do not change any asset, pipeline, schedule, permission or secret.
3. Build the inventory, lineage (mark each edge confirmed or inferred), usage, health, cost and governance findings, business rules found in code, and the gap analysis, as listed in the brief.
4. Write the outputs to `docs/discovery/as-is/`. Record each non-plugin asset in `.fabric-dlc/state.json` under `legacy_assets` with owner `UNKNOWN` where not known.
5. Add open questions for every asset whose owner or purpose is unknown.
6. Propose the migration strategy as a draft ADR. Do not finalise it. Ask me to approve the assessment at the phase 1 gate.
