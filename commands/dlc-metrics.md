---
description: Show productivity, quality, AI-effectiveness and ROI metrics for the current project from .fabric-dlc/metrics.jsonl and Azure Boards
argument-hint: [optional: period, e.g. "last 30 days" or "phase 4"]
---

Use the fabric-dlc skill with `knowledge/productivity-metrics.md` to report metrics for this project over $ARGUMENTS (default: since project start).

1. Read `.fabric-dlc/metrics.jsonl`. If it is missing or empty, say so and stop. Do not invent numbers.
2. If Azure DevOps is connected, add flow and delivery data (cycle time, lead time, change failure rate) from Azure Boards and pipeline runs. If it is not connected, mark those rows `not measured`.
3. Compute, for the period:
   - Gate wait times and rejections.
   - First-pass acceptance and rework ratio for generated artifacts.
   - Rule violations by rule ID, top five.
   - DQ pass rate and freshness SLA attainment, if the platform data is available.
   - ROI only if the baseline was recorded in phase 0. Otherwise say "no baseline recorded".
4. Print the summary in the chat (at most 15 lines). Write the full report to `docs/reports/metrics-<date>.md`.
5. End with three actions the numbers suggest, and which rule or template to change if the rework is high.
