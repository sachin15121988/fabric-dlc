---
description: Run a specific lifecycle phase (discover, design, plan, build, validate, deploy, operate) for the current project
argument-hint: <discover|design|plan|build|validate|deploy|operate> [story or epic id for build]
---

Use the fabric-dlc skill to run the phase named in $ARGUMENTS for the current project.

1. Read `project-definition.yaml`, `.fabric-dlc/state.json`, and only the brief for this phase in `skills/fabric-dlc/phases.md`.
2. Check the entry criteria. If the previous phase is not `approved`, stop and tell me what is missing. Do not run the phase.
3. If the definition hash changed since the previous approval, list the stale phases and ask whether to regenerate them.
4. Run the work described in the phase brief, respecting `ai_settings.autonomy` from the YAML.
5. Write the outputs, update `state.json`, and set the phase to `in_review`.
6. End with the list of files written, the open questions raised, and the exact approval I need to give. Do not move on to the next phase.
