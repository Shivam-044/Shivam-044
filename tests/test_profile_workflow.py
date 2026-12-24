import unittest

import yaml

PATH = ".github/workflows/tests.yml"


class ProfileWorkflowTests(unittest.TestCase):
    def setUp(self):
        with open(PATH, encoding="utf-8") as f:
            self.workflow = yaml.safe_load(f)
        # PyYAML's YAML 1.1 loader treats the bare key "on" as a boolean.
        self.triggers = self.workflow.get("on", self.workflow.get(True))
        self.job = self.workflow["jobs"]["test"]

    def test_runs_on_main_push_and_pull_request(self):
        self.assertIn("main", self.triggers["push"]["branches"])
        self.assertIn("main", self.triggers["pull_request"]["branches"])
        self.assertIn("workflow_dispatch", self.triggers)

    def test_uses_read_only_repository_permissions(self):
        self.assertEqual(self.workflow["permissions"], {"contents": "read"})

    def test_tests_supported_python_versions(self):
        self.assertEqual(self.job["strategy"]["matrix"]["python-version"], ["3.11", "3.13"])

    def test_installs_test_dependencies_and_runs_unittest(self):
        steps = self.job["steps"]
        self.assertTrue(any("requirements-dev.txt" in step.get("run", "") for step in steps))
        self.assertTrue(any("python -m unittest discover -s tests -v" in step.get("run", "")
                            for step in steps))


if __name__ == "__main__":
    unittest.main()
