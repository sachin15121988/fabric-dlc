# Industry references behind the defaults (L1 extension)

Each area of the plugin points to a recognised standard. When a customer asks "why this?", the answer is here. Standard names and editions move over time: `VERIFY` the current version before citing it in a client document.

| Area | Standard or practice | How the plugin uses it |
|---|---|---|
| Cloud architecture quality | Microsoft Azure Well-Architected Framework (reliability, security, cost optimisation, operational excellence, performance efficiency) | Each design review scores the five pillars. Gaps become ADRs or backlog items. |
| Cloud adoption and landing zone | Microsoft Cloud Adoption Framework for Azure (data management and analytics scenario) | Workspace, identity, network and governance decisions in phase 2. |
| Data platform architecture | Medallion architecture (bronze, silver, gold) as documented for Fabric and Databricks | Layer rules in `fabric-standards.md` section 3. |
| Data operations | DataOps practices (version control, automated testing, CI/CD, monitoring of data pipelines) | Pipeline rules, validation workflow, run log. |
| Delivery performance | DORA metrics: deployment frequency, lead time, change failure rate, time to restore | `productivity-metrics.md`. |
| Reliability | SRE practice: service level objectives, error budgets, runbooks, blameless incident reviews | Freshness SLAs, severity matrix, incident template in phase 7. |
| Change management | ITIL change enablement: standard, normal and emergency changes; change advisory board | Production gate G7 and the CAB step for large and enterprise profiles. |
| Information security | ISO/IEC 27001 controls; least privilege; managed identity; secrets in a vault; private connectivity | `azure-platform-standards.md` sections 3 and 4; rule R-SEC set. |
| Supply chain of code | SLSA levels for build provenance; OpenSSF Scorecard for repos | Protected branches, signed commits (optional), secret scan, dependency pinning. |
| Privacy | GDPR (EU), and local equivalents such as India's DPDP Act 2023 | Classification and PII columns in the YAML; masking in gold; retention rules. |
| Assurance | SOC 2 Type II control mapping (for service organisations) | Audit logs, access reviews, change evidence kept in the repo. |
| AI management | ISO/IEC 42001 (AI management system) | Approval matrix, rule set, records of assumptions, model and plugin versioning. |
| AI risk | NIST AI Risk Management Framework (AI RMF 1.0): govern, map, measure, manage | Governance file sections 1 to 6; evals in phase 5; risk register in phase 3. |
| Responsible AI | Microsoft Responsible AI Standard principles (fairness, reliability and safety, privacy and security, inclusiveness, transparency, accountability) | Client AI policy check in the constitution; fairness review for models that affect people. |
| LLM application security | OWASP Top 10 for LLM applications | Applies to any AI feature built for a client; prompt and data handling rules. |
| Project management | Agile delivery with a defined definition of ready and done; pilot and hypercare as production-readiness steps | Backlog structure, gates, pilot and hypercare in phases 5 to 7. |
| Testing data platforms | Reconciliation testing (source to target counts and totals), data quality dimensions (completeness, accuracy, consistency, timeliness, validity, uniqueness) | Phase 5 reconciliation and DQ rules. |

## Pilot to production: the standard path

The plugin follows this path. Each step is a gate unless noted.

1. **Define and constitution** (phase 0): scope, decisions, approvals.
2. **Discover** (phase 1): requirements, source profiles, DQ profile, brownfield assessment if relevant.
3. **Design** (phase 2): architecture, ADRs, security, observability design, threat model for the AI tooling.
4. **Plan** (phase 3): backlog, POC scope, risk register.
5. **Build** (phase 4): stories built and reviewed; dev deployment.
6. **Validate** (phase 5): reconciliation, DQ, acceptance checks, performance, failure drills.
7. **Pilot** (phase 5b): a small group of real users on production-like data for the agreed weeks. Measure the success criteria in the constitution. Go or no-go.
8. **Production readiness review** (phase 6, gate G7): checklist below.
9. **Deploy** (phase 6): promote to prod through the approved pipeline. Rollback plan tested.
10. **Hypercare** (phase 7, first weeks): daily triage, faster response, extra monitoring.
11. **Handover and operate** (phase 7): runbooks, support model, ownership transferred to the operations team.
12. **Improve and retire** (phase 7, ongoing): backlog from incidents and usage; legacy assets retired after the parallel run.

## Production readiness checklist (gate G7)

- Acceptance checks passed and signed by the customer.
- Pilot success criteria met, or an accepted deviation recorded.
- Security review done. Access reviewed. No secrets in code. Private connectivity as required.
- Disaster recovery: restore and re-run tested. RTO and RPO recorded per use case.
- Monitoring and alerts tested with forced failures. Alert recipients confirmed and on-call rota agreed.
- Runbooks complete for daily operation, failed-load recovery, reprocessing and credential rotation.
- Capacity sized from measured data. Cost estimate approved.
- Data owner and business owner sign-off. Privacy and retention rules confirmed.
- Rollback plan tested. Previous release identified.
- Change record raised (ITIL change). CAB approval where the profile requires it.
- Support model and escalation path published. Handover date agreed.

## Phase 7 operating rhythm

- Daily: pipeline and freshness check, alert review.
- Weekly: capacity and cost review, backlog triage, access requests.
- Monthly: SLA report, DQ trend, incidents and actions, metrics report.
- Quarterly: access review, DR test, dependency and runtime version review, plugin and standards review.
