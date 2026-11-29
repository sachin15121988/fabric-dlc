# Source control: Azure DevOps, GitHub, or both (L1 extension)

The constitution (`templates/project-constitution.yaml`, section 1) decides which platform holds the code. This file explains how each option works, and how the plugin supports all three.

## 1. Options

| Mode | When to choose it | What the plugin does |
|---|---|---|
| `azure_devops` | Client or team already runs on Azure DevOps; Boards is the backlog tool | Full support: repo, branch policies, pipelines, environments, Boards sync |
| `github` | Client or team runs on GitHub; open-source or GitHub Actions estate | Full support: repo, branch protection, Actions workflows, GitHub environments, Issues or Projects for backlog (see section 5) |
| `dual` | Client needs one platform for delivery and the other for their own governance or hosting | One primary of record. The other is a read-only mirror, synced by a scheduled pipeline. Fabric connects to the primary only. |

## 2. Dual mode: rules

- **One primary of record.** All edits, reviews and merges happen there. The mirror receives changes and never accepts pushes.
- **Mirror sync is one way.** A scheduled pipeline pushes the primary's branches and tags to the mirror, with `git push --mirror` or a narrower refspec for protected branches. Use a dedicated sync identity with write access to the mirror only.
- **Mirror protection.** Lock the mirror's branches so only the sync identity can push. Disable direct pushes by people.
- **Fabric connects to the primary only.** A workspace connected to two branches would fight over the same items. The validator blocks any other setting.
- **Conflicts are impossible by design.** If someone pushes to the mirror, the next sync overwrites that change. Alert on any mirror write that is not from the sync identity.
- **Tags and releases** are created on the primary and copied to the mirror. The release note links to both.
- **Pull requests** are opened on the primary only. The mirror shows no PRs.
- **Work item and commit links:** `AB#<id>` links commits to Azure Boards. On GitHub the equivalent is `#<issue>` or `AB#<id>` in the message if the Boards link is configured. Use the link style of the primary.

## 3. Branch and protection defaults (both platforms)

| Control | Azure DevOps | GitHub |
|---|---|---|
| Protected branch | Branch policies on `main`, `test`, `prod` | Branch protection or rulesets on the same names |
| Reviewers | Minimum 1 (2 for prod-bound), author cannot approve | Required reviews (2 for prod-bound), dismiss stale approvals on new commits |
| Required checks | Validation pipeline must pass | Required status checks from the Actions workflow |
| Environments with approval | Environments `test` and `prod` with approvals and checks | Environments `test` and `prod` with required reviewers and deployment branch rules |
| Secrets | Variable group linked to Key Vault | Environment secrets, or better, OIDC federated credentials to Azure (no stored secret) |
| Deployment identity | Service connection with workload identity | Federated credential for the Azure login action |

## 4. Fabric and Git: what Microsoft documents

- Fabric Git integration supports Azure DevOps and GitHub (validated on Microsoft Learn).
- Azure DevOps uses the Azure DevOps source-control connection with a Microsoft Entra identity (user or service principal).
- GitHub uses the GitHub source-control connection with a personal access token (PAT), per Microsoft Learn. This means a person's or service account's token must be managed and rotated. The plugin warns about this in GitHub and dual modes. Prefer a dedicated service account with a rotation date recorded in the runbook.
- Notebook source in Git: `<name>.Notebook/notebook-content.py` plus `.platform`. Keep the `.ipynb` policy from `azure-devops-standards.md` section 7 in both modes.

## 5. Backlog on GitHub

Azure Boards is the backlog tool for Azure DevOps. For GitHub, use one of these, decided in the constitution:
- **GitHub Issues with a Project board** (default for GitHub-only). Epics are issues with a label, stories are issues with the story ID in the title and a custom field for the requirement IDs.
- **Azure Boards anyway** when the client already uses it. GitHub then links to Boards with `AB#`.

`/dlc-backlog-sync` supports both targets. The GitHub path uses the GitHub CLI (`gh issue create`, `gh project item-add`). `VERIFY` the exact flags for your `gh` version before the first real sync.

## 6. Test matrix

The plugin is tested in each mode before it is used on a client:

| Test | azure_devops | github | dual |
|---|---|---|---|
| Constitution validates | yes | yes | yes |
| Repo structure created | yes | yes | yes |
| Validation workflow runs on PR | yes | yes | yes |
| Mirror sync (dual only) | n/a | n/a | yes |
| Backlog dry run | yes | yes | yes |
| Environment approval blocks deploy to test | yes | yes | yes |

Run the local tests with `scripts/validate_constitution.py` and the fixtures in `test-fixtures/`. The live tests need a real repo; `docs/INSTALL-AND-TEST.md` has the steps.
