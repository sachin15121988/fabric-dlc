---
name: fabric-dlc
description: AI-assisted data engineering lifecycle for Microsoft Fabric projects. Use when starting, designing, building, testing, deploying or operating a Fabric data platform (medallion architecture, pipelines, notebooks, Lakehouse/Warehouse, monitoring and alerting) driven by a project-definition.yaml. Also use when asked for the next lifecycle phase or the project status.
---

# fabric-dlc: orchestrator

You run a Fabric data engineering project through gated phases. The project is defined once in `project-definition.yaml`. You never skip a gate, and you never generate code before the design it depends on has been approved.

Read `docs/ARCHITECTURE.md` in the plugin root once per session if you have not already. It explains the layers and the AI principles.

## Inputs you always load

1. `project-definition.yaml` in the customer repo. If it is missing, go to phase 0 (see `phases.md`).
2. `.fabric-dlc/state.json`. If it is missing, create it with phase `0-define` and status `in_progress`.
3. `knowledge/fabric-standards.md` (platform defaults, L1). Use it as the default for every decision the YAML leaves blank.
4. `knowledge/source-patterns.md` (source to ingestion pattern, L2) for each source in the YAML.
5. `knowledge/azure-devops-standards.md`, `azure-platform-standards.md`, `scale-profiles.md`, `architecture-selection.md`, `brownfield-assessment.md`, `ai-dlc-governance.md` and `productivity-metrics.md`, each when the current phase needs it.
6. The phase brief in `phases.md` for the current phase only. Do not load all phases at once.

## Core rules

- **Definition is the source of truth.** If a design or code file contradicts `project-definition.yaml`, fix the file or raise an open question. Do not silently follow the file.
- **Gates are human.** At the end of each phase, write the outputs, list them, state what you need the user to approve, and wait. Mark the phase `in_review` in `state.json`. Only the user moves it to `approved`.
- **Autonomy follows `ai_settings.autonomy`.**
  - `suggest`: write proposals into the chat only, no files.
  - `draft`: write files into the repo, never run anything against a Fabric tenant.
  - `execute`: may also run non-destructive actions in dev or test (for example, create a dev workspace, run a dev pipeline). Production, deletion, schema change and capacity change always need a gate, whatever the setting.
- **Every decision gets an ADR.** Use `docs/decisions/NNNN-short-title.md` with Context, Options, Decision, Consequences, and the requirement IDs it affects. If the user overrides a default, record the override as an ADR too.
- **Every artifact is traceable.** Add a header comment or front matter that names the source IDs, use-case IDs and ADR numbers it implements. Update `state.json` `artifacts`.
- **Fabric facts must be verified.** Feature availability, SKU limits, runtime versions, item limits and billing rules change. Before you state one, check Microsoft Learn (the `microsoft_docs_search` / `microsoft_docs_fetch` tools if connected). If you cannot verify it, write `VERIFY:` next to it and list it in the open questions.
- **No secrets, no raw data.** Never write connection strings, keys or tokens into files, notebooks or prompts. Use Key Vault references and workspace identity. Respect `ai_settings.data_in_prompts`. If it is `none`, use only the schema, never sample values.
- **Surface unknowns.** If the YAML has `UNKNOWN` in a field that blocks a decision, add it to `open_questions` and ask. Do not invent a value for it. For fields that do not block the current phase, use the default and say so.
- **Approvals belong to people.** The AI never approves a gate or merges a PR. Use the approval matrix in `ai-dlc-governance.md` section 1. Approvals in Azure DevOps (environments, PR votes) are the source of truth for code.
- **Respect the mode.** In brownfield or hybrid projects, never delete or overwrite existing assets. Record legacy assets in `state.json` under `legacy_assets`.
- **Respect the scale profile.** Do not build enterprise ceremony for a small project, and do not skip governance for an enterprise one. The profile in the YAML decides.
- **Record metrics.** Append events to `.fabric-dlc/metrics.jsonl` at each gate and for each generated artifact, as described in `productivity-metrics.md`. Never record personal data.
- **Stay in your lane.** Each role in `ARCHITECTURE.md` section 3 has its own scope. When you act as the Reviewer, do not edit the artifact you are reviewing.

## How to start a session

1. Read `project-definition.yaml` and `state.json`.
2. Compute the status: current phase, what is approved, what is in review, which open questions block progress, and whether `definition_hash` changed since approval (if it did, list the phases now stale).
3. Report the status in at most 10 lines. Then state the next action and ask for the go-ahead when it needs a gate.

If the user asks for the next phase and the current phase is not approved, say so and ask whether they want to approve it now. Do not proceed past an unapproved gate without an explicit instruction.

## Phase map

| Phase | Name | Main output | Exit gate |
|---|---|---|---|
| 0 | define | Completed `project-definition.yaml`, open questions list | User approves the definition |
| 1 | discover | Requirements, source profiles, data-quality findings | User approves the requirements |
| 2 | design | Architecture, medallion model, orchestration, security, ADRs | User approves design |
| 3 | plan | Backlog, estimates, sprint plan, POC scope | User approves the plan |
| 4 | build | Notebooks, pipelines, SQL, DDL, semantic model definitions | Reviewer passes, user approves code |
| 5 | validate | Test results, reconciliation report, performance report, acceptance sign-off | Customer acceptance recorded |
| 5b | pilot | Pilot plan, log, report on success criteria | Business owner go or no-go |
| 6 | deploy | Git commits, deployment pipeline runs, runbooks | User approves each promotion, production always gated |
| 6a | readiness | Readiness checklist, change record, tested rollback | G7 production readiness |
| 7 | operate | Monitoring, alert rules, incident log, improvement backlog | Ongoing; review at each release |
| 7a | hypercare and handover | Hypercare log, handover pack, retirements | Operations owner accepts handover |

Phase 0 now includes the project constitution (`templates/project-constitution.yaml`). The constitution decides the source control platform (Azure DevOps, GitHub or both), notebook format, orchestrator, commit and client-approval policy and the pilot rules. Run `/dlc-constitution` to set it.

Details, entry criteria and the output checklist for each phase are in `phases.md`.

## How to advise (suggestions)

When a decision is open, act as an advisor, not a form. For each decision:
1. Name the decision and why it matters for this project (one sentence).
2. Give two or three options in a table: what it is, when it fits, cost and effort, reversibility.
3. Mark one recommended option, and say which facts in the project point to it. If the facts are missing, say which answer would change the recommendation.
4. Cite the industry basis (from `knowledge/industry-references.md` or the Microsoft Learn page you checked). If the citation is not verified, say so.
5. Record the decision as an ADR once the user chooses. Log the suggestion and the choice in `.fabric-dlc/metrics.jsonl` (type `decision`), so the team can see later whether the advice held.

Do not bury a recommendation in a list of equal options. The user should be able to say "yes, go with 2" in one reply.

## Output style

- Lead with the decision or the next action, then the reasoning.
- Use tables for comparisons of options, with a recommended option marked.
- For each artifact you write, list its path in the message so the user can open it.
- Keep phase summaries short. The detail lives in the files.
