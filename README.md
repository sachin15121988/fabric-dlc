# fabric-dlc

An AI-assisted data engineering lifecycle for Microsoft Fabric projects. Fill in one YAML file per customer, then move the project through gated phases: define, discover, design, plan, build, validate, deploy, operate. The plugin writes the design docs, ADRs, backlog, notebooks, pipelines, SQL, tests and runbooks. You approve each gate.

## What is in this folder

| Path | Purpose |
|---|---|
| `docs/ARCHITECTURE.md` | Layers, lifecycle, agent roles, AI principles, repo layout, open design questions |
| `templates/project-definition.yaml` | The one file you fill in per project |
| `skills/fabric-dlc/SKILL.md` | Orchestrator: rules, gates, status logic |
| `skills/fabric-dlc/phases.md` | Entry criteria, work, outputs and gate for each phase |
| `skills/fabric-dlc/knowledge/fabric-standards.md` | Your platform defaults (L1). Tune these to your practice. |
| `skills/fabric-dlc/knowledge/source-patterns.md` | Ingestion pattern per source type (L2). Add to it as you meet new sources. |
| `commands/` | Slash commands: `/dlc-define`, `/dlc-phase`, `/dlc-status` |

## How to use it on a new project

1. Install or open this folder as a Claude Code plugin (or copy `skills/` and `commands/` into the customer repo's `.claude/` folder).
2. In the customer repo, run `/dlc-define`. The plugin copies the template and interviews you for the missing fields.
3. Approve the definition. Then run `/dlc-status` at any time.
4. Run `/dlc-phase discover`, then `design`, approving each gate.
5. Run `/dlc-phase plan`, then `/dlc-phase build <story-id>` for each story.
6. Run `/dlc-phase validate` against the dev or test workspace, then `deploy` and `operate`.

## Tuning it to your practice

The first version of the standards is a sensible default, not your method. To tune it:

1. After each project, note what you changed from the default and why.
2. Move each repeated change into `fabric-standards.md` or `source-patterns.md` through a reviewed edit.
3. Record the change in the plugin's version history and bump `plugin.json`.

## What's new in 0.2.0 (planned)

- Greenfield and brownfield modes with a brownfield assessment (`knowledge/brownfield-assessment.md`, `/dlc-assess`).
- Scale profiles S, M, L and E (`knowledge/scale-profiles.md`).
- Architecture selection with scoring and Mermaid diagrams (`knowledge/architecture-selection.md`).
- Azure DevOps standards: repos, branch policies, Boards sync (`/dlc-backlog-sync`), pipelines, environments with approvals, `fabric-cicd` (`knowledge/azure-devops-standards.md`).
- Azure platform standards for ADF, Databricks, Key Vault, networking and monitoring (`knowledge/azure-platform-standards.md`).
- AI-DLC governance: approval matrix, rule set, traceability chain, AI security (`knowledge/ai-dlc-governance.md`).
- Productivity and ROI measurement (`knowledge/productivity-metrics.md`, `/dlc-metrics`).
- Plugin publishing and personal marketplace guide (`docs/PUBLISHING.md`).

## Status

Version 0.1.0. The method and knowledge are written. Not yet done:

- End-to-end run on a real project. The first run will show which phase briefs need tightening.
- Templates for generated artifacts (notebook, pipeline, DQ rule, runbook). Add them under `skills/fabric-dlc/templates/` once the first build phase is done.
- Verification of every `VERIFY` item against Microsoft Learn.
- A small validator for `project-definition.yaml` (schema check, required fields for each delivery stage).

## Open questions

See `docs/ARCHITECTURE.md` section 7. Each has a default in use until you decide otherwise.
