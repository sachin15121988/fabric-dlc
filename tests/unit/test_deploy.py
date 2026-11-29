"""Unit tests for src/deploy/deploy.py. They do not call Azure or Fabric."""
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "deploy"))

import deploy  # noqa: E402


def make_repo(workspace_ids, item_types=("Notebook",)):
    tmp = pathlib.Path(tempfile.mkdtemp())
    (tmp / "workspace").mkdir()
    config = {
        "source_dir": "workspace",
        "item_types": list(item_types),
        "environments": {name: {"workspace_id": value} for name, value in workspace_ids.items()},
    }
    return tmp, config


class CheckTests(unittest.TestCase):
    def test_placeholder_is_not_ready(self):
        repo, config = make_repo({"test": "REPLACE_WITH_TEST_WORKSPACE_ID"})
        errors, _ = deploy.check(config, "test", repo)
        self.assertTrue(any("placeholder" in e for e in errors))

    def test_real_id_is_ready(self):
        repo, config = make_repo({"test": "11111111-2222-3333-4444-555555555555"})
        errors, workspace_id = deploy.check(config, "test", repo)
        self.assertEqual(errors, [])
        self.assertEqual(workspace_id, "11111111-2222-3333-4444-555555555555")

    def test_unknown_environment_is_error(self):
        repo, config = make_repo({"test": "11111111-2222-3333-4444-555555555555"})
        errors, _ = deploy.check(config, "prod", repo)
        self.assertTrue(any("'prod' is not listed" in e for e in errors))

    def test_empty_item_types_is_error(self):
        repo, config = make_repo({"test": "11111111-2222-3333-4444-555555555555"}, item_types=())
        errors, _ = deploy.check(config, "test", repo)
        self.assertTrue(any("item_types is empty" in e for e in errors))

    def test_missing_source_folder_is_error(self):
        repo, config = make_repo({"test": "11111111-2222-3333-4444-555555555555"})
        (repo / "workspace").rmdir()
        errors, _ = deploy.check(config, "test", repo)
        self.assertTrue(any("does not exist" in e for e in errors))


class MainTests(unittest.TestCase):
    def test_plan_mode_never_fails_even_when_not_ready(self):
        # Default run is a plan. It reports NOT READY but exits 0 so the plan job stays green.
        self.assertEqual(deploy.main(["--environment", "test"]), 0)

    def test_execute_refuses_when_not_ready(self):
        # The real config in deploy.yml still has placeholders, so --execute must refuse.
        self.assertEqual(deploy.main(["--environment", "test", "--execute"]), 1)


if __name__ == "__main__":
    unittest.main()
