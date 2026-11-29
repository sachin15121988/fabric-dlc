---
description: Show the lifecycle status of the current Fabric project (phases, gates, blocking open questions, stale phases)
---

Use the fabric-dlc skill to report the status of the current project. Do not write any files.

1. Read `project-definition.yaml` and `.fabric-dlc/state.json`.
2. Report, in at most 10 lines:
   - Current phase and its status.
   - Phases approved, in review, and not started.
   - Phases that are stale because `definition_hash` changed since approval.
   - Open questions that block the next phase, with owner.
   - The single next action, and whether it needs my approval.
