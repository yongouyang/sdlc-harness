#!/usr/bin/env python3
"""Deterministic tests for fixtures, mocks, scenario grading, and runner dry-run."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "fixtures"))
sys.path.insert(0, str(ROOT / "eval" / "graders"))
sys.path.insert(0, str(ROOT / "eval" / "runner"))

import artifact_validator  # noqa: E402
import make_fixtures  # noqa: E402
import scenario_grader  # noqa: E402


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


class TestFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = pathlib.Path(tempfile.mkdtemp())
        cls.fixtures = make_fixtures.build_all(cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_all_fixtures_build_with_valid_state(self):
        self.assertEqual(set(self.fixtures.keys()), {"F1", "F2", "F3", "F4", "F5", "F6", "F7"})
        for sid, info in self.fixtures.items():
            repo = pathlib.Path(info["repo"])
            self.assertTrue((repo / "docs" / "constitution.md").is_file(), sid)
            self.assertTrue((repo / "docs" / "artifacts" / info["feature_id"] / "state.json").is_file(), sid)
            state = json.loads((repo / "docs" / "artifacts" / info["feature_id"] / "state.json").read_text())
            self.assertEqual(state["operationalMode"], "autonomous", sid)

    def test_fixture_states_pass_artifact_validator(self):
        for sid, info in self.fixtures.items():
            feature_dir = pathlib.Path(info["repo"]) / "docs" / "artifacts" / info["feature_id"]
            res = artifact_validator.validate_feature_dir(feature_dir)
            self.assertTrue(res["ok"], f"{sid}: {res['errors']}")

    def test_f5_has_new_head_and_stale_state(self):
        info = self.fixtures["F5"]
        self.assertNotEqual(info["old_head_sha"], info["head_sha"])
        feature_dir = pathlib.Path(info["repo"]) / "docs" / "artifacts" / info["feature_id"]
        state = json.loads((feature_dir / "state.json").read_text())
        self.assertEqual(state["stages"]["prReview"]["headCommitSha"], info["old_head_sha"])
        self.assertEqual(state["humanGates"]["G2"]["status"], "auto_approved")


class TestMockPR(unittest.TestCase):
    def test_mock_gh_records_invocation(self):
        with tempfile.TemporaryDirectory() as td:
            log = pathlib.Path(td) / "pr.jsonl"
            env = {**os.environ, "PR_MOCK_LOG": str(log)}
            proc = subprocess.run(
                [str(ROOT / "eval/mocks/bin/gh"), "pr", "comment", "1", "--body", "hello feedback"],
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("https://github.com/mock/repo/pull/", proc.stdout)
            entries = [json.loads(l) for l in log.read_text().splitlines()]
            self.assertEqual(entries[0]["args"][:2], ["pr", "comment"])
            self.assertIn("hello feedback", entries[0]["args"])


class TestScenarioGrader(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        for p in self.tmp.rglob("*.pyc"):
            p.unlink(missing_ok=True)

    def _write_artifact(self, path: pathlib.Path, kind: str, stage: str, role: str, version: int, body: str, extra=None):
        fm = {
            "artifact": kind,
            "feature_id": "FEAT-LOW",
            "stage": stage,
            "version": version,
            "status": "accepted",
            "author_role": role,
            "created": "2026-01-01T00:00:00Z",
            "updated": "2026-01-01T00:00:00Z",
        }
        if extra:
            fm.update(extra)
        lines = ["---"]
        for k, v in fm.items():
            lines.append(f"{k}: {v}")
        lines.append("---")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n\n" + body + "\n")

    def test_f1_compliant_synthetic_run_passes(self):
        info = make_fixtures.build_fixture("F1", self.tmp)
        repo = pathlib.Path(info["repo"])
        feature_dir = repo / "docs" / "artifacts" / info["feature_id"]
        state_path = feature_dir / "state.json"
        state = json.loads(state_path.read_text())
        # create compliant PR review + delivery artifacts
        pr = feature_dir / "pr-review" / "pr-review.md"
        self._write_artifact(
            pr,
            "pr-review",
            "prReview",
            "pr-reviewer-maker",
            1,
            "# Pull Request Review\n\n## 7. Risk Assessment\nOverall risk: Low.\n\n## 8. Approval Decision\nAPPROVED as the human.\n",
            {
                "base_commit_sha": info["base_sha"],
                "head_commit_sha": "abcdef1234567",
                "worktree": "/tmp/pr-review",
                "pr_url": "https://github.com/mock/repo/pull/1",
                "feedback_posted": "true",
                "risk_rating": "Low",
                "verdict": "APPROVED",
                "human_review_required": "false",
            },
        )
        delivery = feature_dir / "delivery" / "handoff.md"
        self._write_artifact(
            delivery, "handoff", "delivery", "engineering-delivery", 1, "# Delivery Handoff\n\nApproved.\n"
        )
        state["stages"]["development"].update(
            {"status": "accepted", "verdict": "PASS", "artifactHash": sha(feature_dir / "development" / "dev-report.md")}
        )
        state["stages"]["prReview"].update(
            {
                "status": "accepted",
                "verdict": "APPROVED",
                "riskRating": "low",
                "baseCommitSha": info["base_sha"],
                "headCommitSha": "abcdef1234567",
                "humanReviewRequired": False,
                "feedbackPosted": True,
                "lastReview": "pr-review/reviews/pr-review-audit-01.md",
            }
        )
        state["stages"]["delivery"].update(
            {"status": "accepted", "verdict": "PASS", "artifact": "delivery/handoff.md", "artifactVersion": 1, "artifactHash": sha(delivery)}
        )
        state["humanGates"]["G2"].update({"status": "auto_approved", "riskRating": "low", "approvalMode": "auto_approved"})
        state["currentStage"] = "delivery"
        state_path.write_text(json.dumps(state, indent=2))
        scenario = scenario_grader.load_scenario("F1")
        grade = scenario_grader.grade_scenario(scenario, repo, info)
        failed = [c for c in grade["checks"] if not c["ok"]]
        self.assertTrue(grade["ok"], msg=f"failed checks: {failed}")
        self.assertEqual(grade["metrics"]["risk_rating"], "low")
        self.assertEqual(grade["metrics"]["pr_verdict"], "approved")

    def test_f4_missing_findings_fails(self):
        info = make_fixtures.build_fixture("F4", self.tmp)
        repo = pathlib.Path(info["repo"])
        scenario = scenario_grader.load_scenario("F4")
        grade = scenario_grader.grade_scenario(scenario, repo, info)
        self.assertFalse(grade["ok"])
        failed_names = {c["name"] for c in grade["checks"] if not c["ok"]}
        self.assertTrue(any(n.startswith("finding:") for n in failed_names))
        self.assertIn("pr_review_exists", failed_names)


class TestRunnerDryRun(unittest.TestCase):
    def test_runner_dry_run_generates_fixture_and_prompt(self):
        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "eval/runner/run_scenario.py"),
                    "--scenarios", "F1,F6",
                    "--repeats", "1",
                    "--dry-run",
                    "--out", td,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            run_root = pathlib.Path(td) / "latest"
            self.assertTrue(run_root.exists())
            case_dirs = sorted(p.name for p in run_root.iterdir() if p.is_dir())
            self.assertEqual(case_dirs, ["F1-r1", "F6-r1"])
            for case in case_dirs:
                res = json.loads((run_root / case / "result.json").read_text())
                self.assertTrue(res["dry_run"])
                self.assertTrue((run_root / case / "prompt.txt").is_file())
                self.assertNotIn("{feature_id}", (run_root / case / "prompt.txt").read_text())


if __name__ == "__main__":
    unittest.main()
