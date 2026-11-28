import unittest

import yaml

PATH = ".github/workflows/pulse.yml"


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        with open(PATH, encoding="utf-8") as f:
            self.wf = yaml.safe_load(f)
        # PyYAML parses the bare key `on` as boolean True
        self.triggers = self.wf.get("on", self.wf.get(True))
        self.steps = self.wf["jobs"][next(iter(self.wf["jobs"]))]["steps"]

    def test_triggers_schedule_and_dispatch(self):
        self.assertEqual(len(self.triggers["schedule"]), 1)
        self.assertIn("cron", self.triggers["schedule"][0])
        self.assertIn("workflow_dispatch", self.triggers)

    def test_permissions_contents_write_only(self):
        self.assertEqual(self.wf["permissions"], {"contents": "write"})

    def test_runs_pulse_script_with_env(self):
        run = [s for s in self.steps if "scripts/pulse.py" in s.get("run", "")]
        self.assertEqual(len(run), 1)
        env = run[0]["env"]
        self.assertIn("GITHUB_TOKEN", env)
        self.assertIn("USERNAME", env)

    def test_commits_only_if_changed(self):
        commit = [s for s in self.steps if "git commit" in s.get("run", "")]
        self.assertEqual(len(commit), 1)
        script = commit[0]["run"]
        self.assertIn("assets/pulse.svg", script)
        self.assertIn("git diff --quiet", script)


if __name__ == "__main__":
    unittest.main()
