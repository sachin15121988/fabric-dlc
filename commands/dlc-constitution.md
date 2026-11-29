---
description: Define or review the project constitution (source control platform, notebook format, orchestrator, commit policy, pilot and production lifecycle). Run after /dlc-define.
argument-hint: [optional: "review" to check an existing constitution]
---

Use the fabric-dlc skill to define or review `project-constitution.yaml` for this project, using `templates/project-constitution.yaml` as the blank form. Mode: $ARGUMENTS (default: define).

Ask the questions in this order, in rounds of at most 4. For each question, give 2 or 3 options, mark your recommendation with its reason, and name the industry practice behind it (from `knowledge/industry-references.md`).

Round 1: source control
1. Which platform holds the code: Azure DevOps, GitHub, or both? (If both, which one is the primary of record, and how often should the mirror sync?)
2. Which branch model: trunk with release branches, or gitflow? Which branches are protected?
3. Is the code going into a repo the client owns? If yes, who approves what goes in, and when?

Round 2: code and orchestration
4. Notebooks: keep `.ipynb` in the repo (converted on deploy), or Fabric's native format? Does the team need outputs stripped before every commit?
5. Orchestrator: Fabric pipelines, ADF, Databricks workflows, or a mix? Any reason to prefer ADF (for example SSIS or managed VNet, see `azure-platform-standards.md`)?

Round 3: commit and approval policy
6. Who commits: a person, or the AI on a feature branch?
7. When does a commit happen: at each gate approval, per story, or only when a pull request is opened?
8. Does the client approve before each commit (per batch), before each release only, or not at all? Do they require signed commits?

Round 4: lifecycle to production
9. Is a pilot required? For how many weeks, with which users, and what are the measurable success criteria?
10. Who receives the platform after go-live (operations team), and how long is hypercare?
11. What happens to the legacy assets after the parallel run: retire, keep, or UNKNOWN?

Then:
- Write `project-constitution.yaml` in the repo root with `decision.status: draft`.
- Create an ADR `docs/decisions/NNNN-project-constitution.md` that lists each choice, the options considered, and who must approve it.
- Run `python3 <plugin>/scripts/validate_constitution.py .` and show me the result. Fix any error before asking for approval.
- Ask me to approve it. Only I set `decision.status: approved`. Record the approving roles and the date in the file.

The constitution is a gate for phase 1. Do not start discovery until it is approved.
