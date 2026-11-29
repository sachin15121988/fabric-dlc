---
description: Start a new Fabric project, or complete its project-definition.yaml (phase 0)
argument-hint: [optional: project name or customer]
---

Use the fabric-dlc skill to run phase 0 (define) for this project.

1. If `project-definition.yaml` does not exist in the current repo, copy the template from the plugin's `templates/project-definition.yaml`. Set `project.name` and `project.customer` from $ARGUMENTS if given.
2. Read the current file and `.fabric-dlc/state.json` if present. Work out which sections are blank, `UNKNOWN` or inconsistent.
3. Interview me for the missing items, in rounds of at most 5 questions, starting with use cases, then sources, then platform, security and observability. Offer a default with each question when the fabric-standards file has one.
4. Keep the YAML as the single source of truth. Update it as answers arrive.
5. When the definition is complete enough for phase 1, run the consistency checks in the phase brief, write `docs/discovery/open-questions.md`, create or update `.fabric-dlc/state.json`, and ask me to approve the definition.
