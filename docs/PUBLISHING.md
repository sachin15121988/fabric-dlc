# Publishing and using fabric-dlc

Facts below come from the official Claude Code plugin docs (code.claude.com/docs/en/plugins/*), read on 2026-11-29. Items marked UNCONFIRMED were not in the pages read; check them with `/help` or the docs before relying on them.

## 1. Which container to use: plugin, project or claude.ai Project

| Option | What it is | Use it for |
|---|---|---|
| **Claude Code plugin** (this folder) | A versioned bundle of skills, commands, agents, hooks and MCP config, namespaced under the plugin name. Installed once, reused in many repos, updated by version. | Your personal method, used across all customer projects. **Recommended.** |
| **Project `.claude/` folder** | Skills and settings committed inside one repo, loaded when that repo is open. | Rules that belong to one customer repo only (for example, its naming overrides). |
| **claude.ai Project** | A chat workspace with its own instructions and knowledge files, used in the claude.ai chat. | Discussions and documents outside the code. Not where the plugin runs. |

You do not need a claude.ai Project for this work. The plugin lives in Claude Code. Each customer is a repo that holds its own `project-definition.yaml`, its design docs and its code. Keep the method in the plugin, and the customer facts in the repo.

## 2. Folder layout of the plugin

```
fabric-dlc/
  .claude-plugin/plugin.json      manifest (only this file goes in .claude-plugin/)
  commands/                       slash commands (flat .md files)
  skills/fabric-dlc/
    SKILL.md                      orchestrator
    phases.md                     phase briefs
    knowledge/                    standards and patterns (L1, L2)
  templates/project-definition.yaml
  docs/                           design of the plugin itself
```

The docs prefer `skills/` for new work and allow `commands/` for flat slash commands. This plugin uses both, which the docs permit.

## 3. Test it locally first

```bash
# validate the manifest and components
claude plugin validate ./fabric-dlc

# load it for one session from the folder, without installing
claude --plugin-dir ./fabric-dlc
```

Inside the session:
- Run `/fabric-dlc:dlc-status` (commands are namespaced under the plugin name).
- After editing files, run `/reload-plugins`. No restart is needed.
- Debug with `/plugin` (Installed and Errors tabs) or `claude plugin list`.

Behaviour tests (eval suites) are documented at code.claude.com/docs/en/plugin-evals.md. Add one for the phase gate behaviour: the AI must not move a phase to `approved`.

## 4. Install it for yourself, across all projects

Option A: a personal marketplace (recommended, so you can version and update it).

```bash
# 1. Make a marketplace folder that holds this plugin
mkdir -p ~/dev/my-marketplace/.claude-plugin ~/dev/my-marketplace/plugins
cp -r ./fabric-dlc ~/dev/my-marketplace/plugins/

# 2. Write ~/dev/my-marketplace/.claude-plugin/marketplace.json
```

```json
{
  "name": "my-marketplace",
  "description": "Personal Claude Code plugins",
  "owner": { "name": "Your name" },
  "plugins": [
    {
      "name": "fabric-dlc",
      "source": "./plugins/fabric-dlc",
      "description": "AI-assisted Fabric data engineering lifecycle"
    }
  ]
}
```

```bash
claude plugin validate ~/dev/my-marketplace
claude plugin marketplace add ~/dev/my-marketplace
claude plugin install fabric-dlc@my-marketplace
claude plugin list
```

In a session, the same steps are `/plugin marketplace add ~/dev/my-marketplace` and `/plugin install fabric-dlc@my-marketplace`. The install panel offers the scope: user (all your projects), project (committed to a repo, shared with the team) or local.

Option B: a private git repo as the marketplace. Push `my-marketplace` to Azure DevOps or GitHub, then run `claude plugin marketplace add <org>/<repo>` (or the full URL) on each machine. A `#tag` pins a version, for example `#v0.2.0`. Private repos use your existing git credentials. Azure DevOps Git URLs work the same way (`UNCONFIRMED` for the exact URL format; test with one repo first).

Option C: during development only, `claude --plugin-dir ./fabric-dlc` loads it for one session.

Option D: `~/.claude/skills/<name>/` with `.claude-plugin/plugin.json` loads in every session with no flag. `claude plugin init <name>` scaffolds it. Useful, but you lose versioning.

## 5. Use it on a customer project

1. Create the customer repo in Azure DevOps.
2. Open it in Claude Code. The plugin is already installed at user scope, so the commands work.
3. Run `/fabric-dlc:dlc-define`. This creates `project-definition.yaml` from the template.
4. Run `/fabric-dlc:dlc-status`, then `/fabric-dlc:dlc-phase discover`, and so on.
5. Commit the generated folders (`docs/`, `backlog/`, `src/`, `tests/`, `.fabric-dlc/state.json`). Do not commit secrets or data samples.

To share with the team, install at project scope so it is committed to `.claude/settings.json`. Each collaborator then runs `claude plugin install fabric-dlc@my-marketplace --scope project`. Cloud sessions (claude.ai/code) use plugins from the claude.ai account, not local user installs (from the docs).

## 6. Versioning and updates

- Bump `version` in `.claude-plugin/plugin.json` on every change (semver: patch for fixes to briefs, minor for new phases or commands, major for changed gates or state format). If `version` is omitted, Claude Code uses the git commit SHA, which means every commit is a new version.
- Push the marketplace repo, then update:

```bash
claude plugin marketplace update my-marketplace
claude plugin update fabric-dlc@my-marketplace
```

For a marketplace added from a local path with a relative source, changes show on the next session start or `/reload-plugins`, with no version bump needed. Hosted marketplaces serve a cached copy, so bump the version for them.

- Record each version in a `CHANGELOG.md` in the plugin root. Note any change to the state file format, because existing customer repos depend on it.

## 7. Publishing to others

Public publishing to the Anthropic plugin directory is possible (see the publish page, not read here). For your own use it is not needed. Keep the marketplace private until the templates contain no customer names, no internal URLs and no tenant IDs.

Before any publish, check:
- `customer` and `owner` values in the template are placeholders.
- No Azure IDs, emails, workspace GUIDs or secrets in any file.
- `VERIFY` items in the knowledge files are either resolved or clearly labelled.

## 8. Open items to confirm

- Exact `claude plugin update` flags and `--scope` support (UNCONFIRMED, check `claude plugin --help`).
- Full `marketplace.json` entry fields beyond `name`, `source` and `description` (UNCONFIRMED).
- Whether the plugin's `commands/` folder is namespaced the same way as `skills/` (`/fabric-dlc:dlc-status` assumed; confirm on first `--plugin-dir` run).
