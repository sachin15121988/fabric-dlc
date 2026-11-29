# Azure DevOps standards (L1 extension)

Used for source control, backlog, CI/CD and approvals. Validated against Microsoft Learn on 2026-11-29. Items marked `VERIFY` need a recheck before a customer commitment.

## 1. Project and repository

- One Azure DevOps project per customer engagement (or per product domain for large customers). One Git repo per project, plus separate repos for shared libraries (`fabric-common`) if reused across projects.
- Repo layout follows `ARCHITECTURE.md` section 6. Fabric item definitions live in the folder connected to the workspace. Pipeline YAML lives in `.pipelines/`. Deployment scripts live in `src/deploy/`.
- Fabric Git integration supports Azure DevOps. Connect each workspace to one branch. Create the Fabric connection with the Azure DevOps source-control connector and a Microsoft Entra identity, preferably a service principal.

## 2. Branching

- Default: trunk-based. `main` is protected. Feature branches are short-lived and named `feature/<story-id>-<slug>`.
- For Fabric: only the `dev` branch (or the feature workspace branch) is connected to the development workspace. `test` and `prod` branches are deployment records, not edited directly. This is the pattern in Microsoft's `fabric-cicd` tutorial.
- Use "branched workspaces" (feature branches connected from the Fabric UI) for parallel development. `VERIFY` current limits.
- Git integration stores notebooks as folders (`<name>.Notebook/notebook-content.py`, plus `.platform`). See section 7 for the `.ipynb` policy.

## 3. Branch policies (applied to `main`, `test`, `prod`)

- Minimum 1 reviewer, 2 for production-bound branches. The author cannot approve their own PR.
- Reset approval votes when new commits are pushed.
- Require the pull request to link to a work item.
- Require the build validation pipeline to pass before merge. It runs the unit tests, the DQ rule lint and the `fabric-cicd` dry run.
- Require comment resolution.
- Restrict direct pushes to `main`, `test`, `prod`.

## 4. Backlog and traceability in Azure Boards

Hierarchy used by the plugin: Epic > Feature > User Story (or Product Backlog Item, per the process template) > Task. Bugs and Issues are separate.

| Plugin object | Azure Boards item | Key fields |
|---|---|---|
| Epic (per layer or source group) | Epic | `Custom.ReqIds`, `Custom.AdrIds`, target date |
| Feature (per use case, `uc1`) | Feature | acceptance criteria (the ACC IDs), business value |
| Story (per build unit) | User Story | story ID, artifact paths, estimate, dependencies (predecessor links) |
| Task (per artifact or test) | Task | remaining work, activity |
| Requirement | Requirement or a custom field | REQ ID |

Notes:
- Keep the plugin's story ID as a tag or custom field so the backlog can be regenerated from `backlog/stories.csv` without duplicates. Work items are matched on that ID.
- Use the `az boards` CLI (Azure DevOps CLI extension) or the Azure DevOps REST API to create and update items. The `/dlc-backlog-sync` command does this. Dry run first; print the diff; create only after the gate.
- Link commits and PRs to work items with `AB#<id>` in the commit message or PR title. This gives end-to-end traceability: requirement, story, commit, PR, pipeline run, environment deployment.
- `VERIFY` the exact `az boards work-item create` argument names for your CLI version before the first real sync.

## 5. Pipelines (YAML)

- Pipeline stages: `Validate` (on PR), `Build` (on merge to `dev`), `Deploy-Test`, `Deploy-Prod`.
- Use **deployment jobs** (`deployment:`, not `job:`) with `environment:` set. Deployment jobs record history and enable approval gates.
- Approvals live in the Environment (`test`, `prod`), not in the YAML. Pipeline authors cannot remove them by editing YAML. Administrators of the environment control approvals and checks.
- Use an **exclusive lock** check on `prod` with `lockBehavior: sequential` where two runs must not deploy at once. Use `runLatest` only for environments where skipping stale runs is safe.
- Add checks where they fit: **Branch control** on `prod` (only from `test`), **Required template** on the service connection (forces the shared deployment template), and **Business Hours** or **Invoke REST API** for change windows. `VERIFY` the check names in your organisation's UI.
- Approval evaluation order is static checks, then pre-check approvals, then dynamic checks, then post-check approvals, then exclusive lock. Plan the production gate with that order in mind.
- Secrets never appear in YAML. Use a variable group linked to Azure Key Vault, with the secret masked in logs.

## 6. Service connections and identity

- Use a **service principal** or workload identity federation for the Fabric deployment connection. Do not use a personal account. `VERIFY` that workload identity federation is the recommended option for Azure Resource Manager and Fabric connections in your tenant.
- One service connection per environment (`sc-fabric-dev`, `sc-fabric-test`, `sc-fabric-prod`). Each has only the permissions its environment needs. Prod has its own identity.
- Grant the service principal the Fabric workspace role it needs (usually Contributor on the target workspace, Admin only where the deployment must create workspaces). Add the service principal to the Fabric admin setting that allows service principals to use Fabric APIs. `VERIFY` the exact tenant setting name.
- Rotate secrets through Key Vault. Record the rotation date in the runbook.

## 7. Deploying Fabric content

- Preferred: `fabric-cicd` (Python package, installed with `pip install fabric-cicd`). It deploys item definitions from the repo to a target workspace. It supports target environments in `deploy.yml` (a workspace ID per environment) and parameter files that swap dev GUIDs for environment values with dynamic tokens. Variable libraries are deployed first, and a value set matching the environment name is activated.
- Alternatives: Fabric deployment pipelines (UI-driven promotion), or the Fabric REST API from a script. Record the choice in an ADR.
- Keep environment-specific settings in Azure DevOps variable groups (non-secret) and Key Vault (secret), and in Fabric Variable Libraries (items). Do not hard-code workspace or item IDs.

### Notebook format policy (`.ipynb`)

Code is authored and reviewed as `.ipynb` where the team wants Jupyter-style notebooks, because it is the standard format for Databricks and works in VS Code.

- Fabric stores notebooks in Git as `notebook-content.py` (PySpark) or `notebook-content.sql` and so on, inside `<name>.Notebook/`. It does not store `.ipynb` by default. Fabric can create a notebook-content file with an `.ipynb` extension, so both forms are possible. `VERIFY` which one your runtime and Git integration uses before you choose.
- Decision to make in phase 2 (ADR): one of the following.
  - Option A (default): the repo holds `.ipynb` as the source of truth. A build step converts `.ipynb` to the Fabric item format (`notebook-content.py`) before deploying. Reviews happen on the `.ipynb` text, with outputs stripped.
  - Option B: the repo holds Fabric's native format, and `.ipynb` is used only for local exploration.
  - For Databricks, `.ipynb` or `.py` source in a Git folder is fine; keep the same policy for both platforms.
- Strip outputs before commit with `nbstripout` (install as a Git filter). This keeps data samples out of Git. Add a pre-commit check that fails if any output cell contains data.
- Use `#%%` or markdown cells for structure. Keep reusable logic in `.py` modules (shared utilities), and keep notebooks thin: parameters, call, log.

## 8. Quality gates in the pipeline

Validation pipeline (every PR):
1. Lint: SQL lint, Python lint (ruff or flake8), notebook lint (nbqa or ruff on the converted `.py`).
2. Unit tests: pure Python utilities, DQ rule definitions, transform functions on small fixtures.
3. Metadata checks: control table rows valid, every story ID exists in `backlog/stories.csv`, every artifact header lists requirement IDs.
4. `fabric-cicd` dry run against the dev workspace (no write).
5. Secret scan (for example, gitleaks) and PII pattern scan on the repo.

Release pipeline (after approval):
1. Deploy items with `fabric-cicd`.
2. Run smoke tests: pipelines start, notebooks run on a small sample, SQL endpoint responds.
3. Run the reconciliation and acceptance tests from phase 5 against the target.
4. Publish the release note with work item links, generated from the PR and work item data.

## 9. Operations in Azure DevOps

- Use Azure Monitor and Log Analytics for pipeline and platform alerts, alongside the Fabric run log table.
- Keep a runbook link on every alert.
- Dashboards: story throughput, PR cycle time, deployment history per environment, approval wait time.
