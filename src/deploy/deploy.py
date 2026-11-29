#!/usr/bin/env python3
"""Deploy Fabric item definitions from the workspace/ folder to a Fabric workspace.

Usage:
    python3 src/deploy/deploy.py --environment test            # plan only (safe, default)
    python3 src/deploy/deploy.py --environment test --execute  # really deploy

Without --execute this only checks deploy.yml and prints the plan. It never touches Azure or Fabric.
With --execute it refuses to run unless every setting for that environment is filled in.
Exit codes: 0 = ok, 1 = not ready (or deploy failed), 2 = bad arguments.
"""
import argparse
import pathlib
import sys

import yaml

PLACEHOLDER_PREFIX = "REPLACE_WITH"
DEFAULT_CONFIG = pathlib.Path(__file__).resolve().parents[2] / "deploy.yml"


def load_config(path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def check(config, environment, repo_root):
    """Return (errors, workspace_id). An empty error list means ready."""
    errors = []
    environments = config.get("environments") or {}
    target = environments.get(environment)
    workspace_id = None

    if target is None:
        errors.append(f"environment '{environment}' is not listed in deploy.yml")
    else:
        workspace_id = str(target.get("workspace_id") or "")
        if not workspace_id or workspace_id.startswith(PLACEHOLDER_PREFIX):
            errors.append(f"workspace_id for '{environment}' is still a placeholder")

    if not config.get("item_types"):
        errors.append("item_types is empty in deploy.yml")

    source = repo_root / config.get("source_dir", "workspace")
    if not source.exists():
        errors.append(f"source folder '{source.relative_to(repo_root)}' does not exist")
    return errors, workspace_id


def describe(config, environment, repo_root, errors, workspace_id):
    source = config.get("source_dir", "workspace")
    items = config.get("item_types") or []
    print(f"Environment : {environment}")
    print(f"Source      : {source}/  ({len(list((repo_root / source).glob('**/*')) if (repo_root / source).exists() else [])} files)")
    print(f"Item types  : {', '.join(items) if items else '(none)'}")
    print(f"Workspace   : {workspace_id if workspace_id and not workspace_id.startswith(PLACEHOLDER_PREFIX) else 'NOT SET'}")
    if errors:
        print("Status      : NOT READY")
        for msg in errors:
            print(f"  - {msg}")
    else:
        print("Status      : READY")


def execute(config, environment, repo_root, workspace_id):
    """Real deploy. Imports are done here so the plan mode needs no Azure packages."""
    from azure.identity import DefaultAzureCredential
    from fabric_cicd import FabricWorkspace, publish_all_items

    source = repo_root / config.get("source_dir", "workspace")
    workspace = FabricWorkspace(
        workspace_id=workspace_id,
        repository_directory=str(source),
        item_type_in_scope=config.get("item_types"),
        token_credential=DefaultAzureCredential(),
    )
    publish_all_items(workspace)
    print(f"Deployed item definitions to '{environment}'.")


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--environment", required=True, choices=["test", "prod"])
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument("--execute", action="store_true", help="really deploy (default is plan only)")
    args = parser.parse_args(argv)

    repo_root = pathlib.Path(args.config).resolve().parent
    config = load_config(args.config)
    errors, workspace_id = check(config, args.environment, repo_root)
    describe(config, args.environment, repo_root, errors, workspace_id)

    if not args.execute:
        return 0  # plan mode reports, never fails the job
    if errors:
        print("Refusing to deploy: fix the items above first.")
        return 1
    try:
        execute(config, args.environment, repo_root, workspace_id)
    except Exception as exc:  # surface the real reason in the CI log
        print(f"Deploy failed: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
