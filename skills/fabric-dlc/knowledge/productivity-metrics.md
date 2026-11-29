# Productivity and ROI measurement (L1 extension)

The plugin records measurements automatically as it works, in `.fabric-dlc/metrics.jsonl` in the customer repo. Each line is one event. Azure DevOps and Git provide the delivery data; the plugin adds the AI-specific data.

## 1. What to measure

### Delivery (DORA-style, from Azure DevOps and Git)
- **Deployment frequency**: production deployments per month.
- **Lead time for change**: from story "Active" to production deployment.
- **Change failure rate**: share of deployments that caused a rollback or hotfix.
- **Mean time to restore (MTTR)**: from P1 alert to recovery.

### Flow (from Azure Boards)
- **Cycle time per story**: from "Active" to "Done".
- **Wait time at gates**: time from `in_review` to approval, per gate. This shows where humans are the bottleneck.
- **Throughput**: stories completed per sprint, normalised by story size.

### AI effectiveness (from the plugin)
- **First-pass acceptance**: share of AI artifacts accepted at the Reviewer or merge gate without edits.
- **Rework ratio**: lines changed by a human before merge, divided by lines generated.
- **Gate rejections**: count and reasons per gate.
- **Standards violations** by rule ID (from `ai-dlc-governance.md` section 3). A rule that is violated often is a candidate for a better template.
- **Assumption count** and the share that were later wrong (from `R-AI-05` records).

### Quality and outcome (from the platform)
- **DQ pass rate** per layer, over time.
- **Freshness SLA attainment** per use case.
- **Incidents per month** and **repeat incidents**.
- **Defects found in acceptance** (phase 5) versus defects found after go-live.

### Cost
- **Capacity CU per use case** (from Capacity Metrics).
- **Cost per GB processed** and **cost per use case**.

## 2. Baseline and ROI

Productivity gains need a baseline. Capture it at the start of the engagement, or use the last comparable project.

Baseline capture (phase 0, one-time):
- Estimated effort in person-days for the reference scope, from the team's last comparable project or a timed estimate.
- Lead time for a typical new source, in days.
- Defect rate in the first 30 days after go-live, from a comparable project.

Formulas (use them as written, and show the inputs):

```
Effort saved (days)     = baseline_effort_days − actual_effort_days
Engineering cost saved  = Effort saved × blended_daily_rate
Platform savings        = (baseline_run_cost − actual_run_cost) per month  (if measured)
AI tooling cost         = model usage + plugin maintenance time
ROI (ratio)             = (Engineering cost saved + Platform savings − AI tooling cost) / AI tooling cost
Lead time reduction (%) = (baseline_lead_time − actual_lead_time) / baseline_lead_time
```

Report ROI only when both the baseline and the actual figures come from records, not estimates. If the baseline is an estimate, label the ROI as "estimated" in the report.

## 3. Data captured per event

`.fabric-dlc/metrics.jsonl`, one JSON object per line:

```json
{"ts":"2027-02-10T09:14:00+05:30","type":"gate","phase":"2-design","gate":"G2","decision":"approved","approver_role":"solution_architect","wait_hours":26.5,"rework":false}
{"ts":"2027-02-11T16:02:00+05:30","type":"artifact","story":"ING-003","path":"src/fabric/pipelines/ing_sap.json","generated":true,"first_pass_accepted":false,"human_lines_changed":42,"generated_lines":180,"rule_violations":["R-CODE-03"]}
{"ts":"2027-02-12T11:00:00+05:30","type":"assumption","adr":"0007","assumption":"SAP delta queue retention is 7 days","status":"open"}
{"ts":"2027-02-20T08:00:00+05:30","type":"dq","layer":"silver","table":"silver.orders","pass_rate":0.997}
```

No personal data goes into metrics: approvers are recorded by role, not by name, unless the customer agrees otherwise.

## 4. Reports

- `/dlc-metrics` prints the current dashboard in the chat and writes `docs/reports/metrics-<date>.md`.
- Monthly report contents: delivery, flow, AI effectiveness, quality, cost, ROI (if baseline is recorded), and three actions.
- Keep the report short. One page, with the numbers and what changed because of them.

## 5. Guardrails on metrics

- Do not rank engineers by their metrics. Report team-level numbers only.
- Do not use lines of code as a productivity measure. Use it only as the denominator for rework.
- Compare a project with its own baseline, not with other projects, because scale profiles differ.
- Review the metric list every quarter. Remove any number nobody acts on.
