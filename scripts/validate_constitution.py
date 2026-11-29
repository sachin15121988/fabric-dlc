#!/usr/bin/env python3
"""Validate a customer repo's project-constitution.yaml against project-definition.yaml.

Usage:
    python3 validate_constitution.py <repo-dir>

Needs PyYAML (pip install pyyaml).
Exit code 0 = no errors (warnings allowed). Exit code 1 = at least one error.
"""
import pathlib
import sys

import yaml

ERRORS = []
WARNINGS = []


def err(msg):
    ERRORS.append(msg)


def warn(msg):
    WARNINGS.append(msg)


def load(path):
    if not path.exists():
        err(f"missing file: {path.name}")
        return None
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def get(data, *keys):
    for key in keys:
        if not isinstance(data, dict) or key not in data:
            return None
        data = data[key]
    return data


def is_set(value):
    return value not in (None, "", "UNKNOWN", [])


def check_source_control(c):
    mode = get(c, "source_control", "mode")
    if mode not in ("azure_devops", "github", "dual"):
        err("source_control.mode must be azure_devops, github or dual")
        return mode

    if mode == "dual":
        primary = get(c, "source_control", "primary_of_record")
        mirror = get(c, "source_control", "mirror")
        if primary not in ("azure_devops", "github"):
            err("dual mode needs source_control.primary_of_record = azure_devops or github")
        if mirror not in ("azure_devops", "github"):
            err("dual mode needs source_control.mirror = azure_devops or github")
        if primary and mirror and primary == mirror:
            err("primary_of_record and mirror must be different platforms")
        if get(c, "source_control", "mirror_direction") != "primary_to_mirror":
            err("mirror_direction must be primary_to_mirror (the mirror is read-only)")
        if get(c, "source_control", "fabric_connection") != "primary_only":
            err("fabric_connection must be primary_only (a workspace connects to one branch)")
        if get(c, "source_control", "mirror_sync") not in ("scheduled_pipeline", "on_push", "manual"):
            err("mirror_sync must be scheduled_pipeline, on_push or manual")

    if mode in ("azure_devops", "dual"):
        for key in ("organisation", "project", "repo"):
            if not is_set(get(c, "source_control", "azure_devops", key)):
                warn(f"Azure DevOps selected but source_control.azure_devops.{key} is not set")

    if mode in ("github", "dual"):
        for key in ("organisation", "repo"):
            if not is_set(get(c, "source_control", "github", key)):
                warn(f"GitHub selected but source_control.github.{key} is not set")
        warn("Fabric's GitHub connection uses a personal access token (Microsoft Learn). "
             "Use a dedicated service account and record the rotation date in the runbook.")
    return mode


def check_commit_policy(c):
    policy = c.get("commit_policy") or {}
    if policy.get("ai_may_push") != "feature_branches_only":
        err("commit_policy.ai_may_push must be feature_branches_only")
    if policy.get("commit_trigger") not in ("on_gate_approval", "per_story", "per_pr_only"):
        err("commit_policy.commit_trigger must be on_gate_approval, per_story or per_pr_only")
    client_approval = policy.get("client_approval_before_commit")
    if client_approval not in ("none", "per_batch", "per_release"):
        err("commit_policy.client_approval_before_commit must be none, per_batch or per_release")
    if policy.get("client_repo") and client_approval == "none":
        err("client_repo is true but client_approval_before_commit is none")
    if policy.get("pr_required_for_main") is not True:
        err("commit_policy.pr_required_for_main must be true")


def check_definition(d, c):
    project_id = get(d, "project", "id")
    if c.get("project_id") != project_id:
        err(f"project_id in constitution ({c.get('project_id')}) does not match "
            f"project.id in project-definition.yaml ({project_id})")

    if get(d, "project", "scale_profile") not in ("S", "M", "L", "E"):
        err("project.scale_profile must be S, M, L or E")

    project_mode = get(d, "project", "mode")
    if project_mode not in ("greenfield", "brownfield", "hybrid"):
        err("project.mode must be greenfield, brownfield or hybrid")
    if project_mode in ("brownfield", "hybrid"):
        legacy = d.get("legacy") or {}
        if not any(legacy.get(k) for k in ("fabric_workspaces", "adf_factories",
                                            "databricks_workspaces", "repos")):
            err("brownfield or hybrid needs at least one entry in legacy.* (the existing estate)")

    if get(d, "project", "delivery_stage") == "PRODUCTION" and not get(c, "lifecycle", "pilot_required"):
        warn("delivery_stage is PRODUCTION but lifecycle.pilot_required is false")

    orchestrator = c.get("orchestrator")
    if orchestrator not in ("fabric_pipelines", "adf", "databricks_workflows", "mixed"):
        err("orchestrator must be fabric_pipelines, adf, databricks_workflows or mixed")

    if c.get("notebook_format") not in ("ipynb_source", "fabric_native"):
        err("notebook_format must be ipynb_source or fabric_native")
    if c.get("notebook_format") == "ipynb_source" and c.get("strip_outputs_before_commit") is not True:
        err("notebook_format ipynb_source requires strip_outputs_before_commit: true")


def check_decision(c):
    status = get(c, "decision", "status")
    if status != "approved":
        warn("constitution is not approved yet (decision.status is draft). Phase 1 is blocked until it is.")
    elif not get(c, "decision", "approved_by_roles"):
        err("decision.status is approved but decision.approved_by_roles is empty")


def report(repo):
    print(f"Constitution check for: {repo}")
    for msg in ERRORS:
        print(f"  ERROR   {msg}")
    for msg in WARNINGS:
        print(f"  WARNING {msg}")
    if not ERRORS and not WARNINGS:
        print("  OK      no errors or warnings")
    print(f"Result: {'FAIL' if ERRORS else 'PASS'} ({len(ERRORS)} error(s), {len(WARNINGS)} warning(s))")
    return 1 if ERRORS else 0


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    root = pathlib.Path(argv[1])
    constitution = load(root / "project-constitution.yaml")
    definition = load(root / "project-definition.yaml")
    if constitution is not None and definition is not None:
        check_source_control(constitution)
        check_commit_policy(constitution)
        check_definition(definition, constitution)
        check_decision(constitution)
    return report(root)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
