---
description: Sync the approved backlog (backlog/stories.csv) to Azure Boards. Dry run first; creates or updates only after I confirm.
argument-hint: [optional: epic or story ID to limit the sync]
---

Use the fabric-dlc skill with `knowledge/azure-devops-standards.md` section 4 to sync the backlog to Azure Boards for this project. Limit to $ARGUMENTS if given.

Preconditions (stop and tell me if any fails):
- Phase 3 (plan) is `approved` in `.fabric-dlc/state.json`.
- Azure DevOps organisation, project and area path are set in `project-definition.yaml` (`tooling.azure_devops`). If they are `UNKNOWN`, ask me.
- Autonomy is `execute`, or I explicitly ask for the sync. In `draft` mode, produce the CSV import file and stop.

Steps:
1. Read `backlog/epics.md` and `backlog/stories.csv`. Map each row to a work item type (Epic, Feature, User Story, Task). Put the story ID in a tag or custom field on every item.
2. Query Azure Boards for existing items with those IDs. Build the list of creates and updates.
3. Show me the dry-run diff: items to create, items to update (with changed fields), items to leave alone. Wait for my confirmation.
4. After I confirm, create or update the items. Verify the `az boards` argument names against the installed CLI version first (`VERIFY`).
5. Write the mapping (story ID to work item ID) to `backlog/ado-map.csv`. Add a metrics event per sync to `.fabric-dlc/metrics.jsonl`.
6. Report the counts and any failures. Do not retry a failed item silently.
