# Install, use and test fabric-dlc

## 1. Where it runs (Chrome or Edge?)

**It does not install as a Chrome or Edge extension.** fabric-dlc is a Claude Code plugin. It runs in Claude Code, which is available as:
- the terminal CLI (macOS, Linux, Windows),
- the desktop app,
- an IDE extension (VS Code or JetBrains).

Claude Code can run in a browser through claude.ai/code. Per the plugin docs, cloud sessions there use plugins from your claude.ai account, not plugins installed on your laptop. So for this plugin, the practical choices are:

| Where you work | How to get fabric-dlc | Works? |
|---|---|---|
| Terminal (Terminal.app, iTerm, Windows Terminal) | Install from your personal marketplace (see section 2) | Yes, recommended |
| VS Code with the Claude Code extension | Same install, then open the customer repo in VS Code | Yes, good for reviewing the generated files |
| Desktop app | Same install | Yes, if your desktop app version supports plugins (check `/plugin`) |
| Browser (claude.ai/code) | Would need the plugin added to your claude.ai account. UNCONFIRMED for this plugin. | Not tested. Start with the terminal. |
| Chrome or Edge extension | Not applicable. Claude in Chrome is a different product for browsing, not for this plugin. | No |

## 2. Install (personal marketplace)

Prerequisites: Claude Code installed, Python 3.10 or later with PyYAML (`pip install pyyaml`) for the validator, git.

```bash
# Get the plugin folder (wherever you saved it)
cd ~/dev

# Make a personal marketplace that holds the plugin
mkdir -p my-marketplace/.claude-plugin my-marketplace/plugins
cp -r /Users/sachinsisodiya/test/fabric-dlc my-marketplace/plugins/

# Create my-marketplace/.claude-plugin/marketplace.json (example in docs/PUBLISHING.md)

claude plugin validate ./my-marketplace
claude plugin marketplace add ./my-marketplace
claude plugin install fabric-dlc@my-marketplace
claude plugin list
```

Inside a Claude Code session, the same steps are `/plugin marketplace add ./my-marketplace` and `/plugin install fabric-dlc@my-marketplace`.

To update after a change: bump `version` in `.claude-plugin/plugin.json`, copy the folder again, then run `claude plugin marketplace update my-marketplace` and `claude plugin update fabric-dlc@my-marketplace`. For a local-path marketplace, `/reload-plugins` picks up changes without a version bump.

## 3. Use it on a customer repo

1. Create or open the customer repo (Azure DevOps, GitHub or both).
2. Start Claude Code in the repo: `claude`.
3. Run the phases in order:

| Step | Command | Output |
|---|---|---|
| Define the project | `/fabric-dlc:dlc-define` | `project-definition.yaml` |
| Set the constitution | `/fabric-dlc:dlc-constitution` | `project-constitution.yaml`, ADR |
| Check the constitution | `python3 <plugin>/scripts/validate_constitution.py .` | PASS or FAIL list |
| Status | `/fabric-dlc:dlc-status` | current phase and next gate |
| Existing estate (brownfield) | `/fabric-dlc:dlc-assess` | `docs/discovery/as-is/` |
| Each phase | `/fabric-dlc:dlc-phase design` (and so on) | phase outputs |
| Backlog to Azure Boards | `/fabric-dlc:dlc-backlog-sync` | dry run, then items created |
| Metrics | `/fabric-dlc:dlc-metrics` | report |

Commands are namespaced under the plugin name. Confirm the prefix on your first run; if the prefix differs, use what `/` autocomplete shows.

The plugin asks you for decisions and gives suggestions with a recommended option. You answer, and it records each answer as an ADR.

## 4. Test it: GitHub project (local, no network)

This tests the logic without touching GitHub or Fabric.

```bash
cd /Users/sachinsisodiya/test/fabric-dlc

# 1. The GitHub sample must PASS (with one warning about the PAT)
python3 scripts/validate_constitution.py test-fixtures/github-sample

# 2. The broken sample must FAIL with clear errors
python3 scripts/validate_constitution.py test-fixtures/bad-dual
```

Expected: step 1 prints `Result: PASS`, step 2 prints `Result: FAIL` with about a dozen errors.

Then test the flow in a scratch copy of the GitHub sample, using Claude Code with the plugin loaded (`claude --plugin-dir /Users/sachinsisodiya/test/fabric-dlc`):

1. Copy `test-fixtures/github-sample` to a new folder outside the plugin, and `git init` it.
2. Ask the agent to run `/fabric-dlc:dlc-status`. Expected: phase 0 approved, phase 1 next.
3. Ask it to change `source_control.mode` to `dual` without setting the mirror. Expected: the validator fails, and the agent proposes the fix (primary and mirror, and `fabric_connection: primary_only`).
4. Ask it for a suggestion on the notebook format. Expected: two options with a recommendation, the reason, and the Learn reference, and no change to files until you choose.

## 5. Test it: live GitHub repo (only with your approval)

Creating a GitHub repo and pushing to it is an outward-facing action, so it needs your explicit go-ahead. When you give it:

1. Create a private repo, for example `fabric-dlc-test-github`, in your GitHub account or a test org.
2. Copy the GitHub sample into it, commit to `main`, and open a pull request from a feature branch.
3. Confirm the validation workflow (`templates/github-actions/validate-and-deploy.yml`) runs on the pull request and passes.
4. Create the `test` and `prod` environments with required reviewers. Confirm a deploy job waits for approval.
5. Do not connect a real Fabric workspace until the test is done. Use a Fabric sandbox workspace with a service principal for the first run.

## 6. Test it: Azure DevOps (when you are ready)

Same as section 5 but with Azure DevOps repos, `templates/azure-pipelines/validate-and-deploy.yml` as the pipeline, and the `test` and `prod` environments with approvals. The validator needs `source_control.azure_devops.*` set in the constitution.

## 7. Checks before using it on a client

- Constitution validates with PASS and no warnings you have not accepted.
- `scripts/validate_constitution.py` runs in the validation pipeline on every pull request.
- The `VERIFY` items relevant to the project are checked against Microsoft Learn and resolved.
- No client data, tokens or tenant IDs are in the plugin repo. Run a secret scan on the plugin folder before any push.
- The plugin version is recorded in the customer's state file.

## 8. Known gaps

- The live GitHub and Azure DevOps paths are untested. Only the local validator and fixtures have been run.
- The `gh` and `az boards` command flags are `VERIFY`.
- The `commands/` namespacing (`/fabric-dlc:...`) is assumed; confirm on the first run.
- The browser route for the plugin is UNCONFIRMED.
