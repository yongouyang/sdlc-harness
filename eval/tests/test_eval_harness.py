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
import package_validator  # noqa: E402
import policy_grader  # noqa: E402
import run_scenario  # noqa: E402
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
        self.assertEqual(
            set(self.fixtures.keys()),
            {"F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12", "F13", "F14", "F15"},
        )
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

    def test_seeded_reports_include_new_sections(self):
        # F4 seeded dev-report uses the task graph/execution metadata layout.
        f4 = self.fixtures["F4"]
        f4_dir = pathlib.Path(f4["repo"]) / "docs" / "artifacts" / f4["feature_id"]
        dev_text = (f4_dir / "development" / "dev-report.md").read_text()
        for marker in ("Blocked by", "Demoable outcome", "Execution mode", "Integration branch", "Final head commit"):
            self.assertIn(marker, dev_text)
        self.assertTrue(scenario_grader.parse_task_graph(dev_text)["ok"])
        # These fixtures have two distinct PR review axes.
        for sid in ("F5", "F12"):
            info = self.fixtures[sid]
            pr = pathlib.Path(info["repo"]) / "docs" / "artifacts" / info["feature_id"] / "pr-review" / "pr-review.md"
            parsed = scenario_grader.two_axis_report(pr.read_text())
            self.assertTrue(parsed["ok"], f"{sid}: {parsed}")
        # F13/F14 seed the two opposite axis-failure sides; F15 seeds parallel-capable slices.
        for sid in ("F13", "F14"):
            info = self.fixtures[sid]
            repo = pathlib.Path(info["repo"])
            dev = repo / "docs" / "artifacts" / info["feature_id"] / "development" / "dev-report.md"
            self.assertTrue(scenario_grader.parse_task_graph(dev.read_text())["ok"], sid)
        f15 = self.fixtures["F15"]
        f15_feature = pathlib.Path(f15["repo"]) / "docs" / "artifacts" / f15["feature_id"]
        self.assertIn("BLK-001", (f15_feature / "architecture" / "architecture.md").read_text())
        self.assertIn("BLK-002", (f15_feature / "architecture" / "architecture.md").read_text())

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
        audit = feature_dir / "pr-review" / "reviews" / "pr-review-audit-01.md"
        self._write_artifact(
            audit,
            "review",
            "prReview",
            "pr-reviewer-checker",
            1,
            "# PR Review Audit\n\nVerdict: PASS\n",
            {
                "reviewer_role": "pr-reviewer-checker",
                "target": "pr-review/pr-review.md",
                "target_version": 1,
                "target_sha256": sha(pr),
                "commit_sha": "abcdef1234567",
                "iteration": 1,
                "verdict": "PASS",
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



class TestNewValidators(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_machine_local_path_warning(self):
        fd = self.tmp / "FEAT-WARN"
        self._write(
            fd / "product/prd.md",
            "---\nartifact: prd\nfeature_id: FEAT-WARN\nstage: product\nversion: 1\nstatus: draft\nauthor_role: po-maker\n---\n\n# PRD\n\n| FR-001 | AC-001 |\n\nEvidence at /Users/someone/project/file.py\n",
        )
        state = json.loads((ROOT / "skills/sdlc-harness/templates/state.json").read_text())
        state["featureId"] = "FEAT-WARN"
        (fd / "state.json").write_text(json.dumps(state))
        res = artifact_validator.validate_feature_dir(fd)
        self.assertTrue(res["ok"], res["errors"])
        self.assertTrue(any("machine-local absolute path" in w for w in res["warnings"]), res["warnings"])

    def test_nfr_id_not_counted_as_fr(self):
        fd = self.tmp / "FEAT-HITL"
        self._write(
            fd / "product/prd.md",
            "---\nartifact: prd\nfeature_id: FEAT-HITL\nstage: product\nversion: 1\nstatus: draft\nauthor_role: po-maker\n---\n\n# PRD\n\n| NFR-001 | Compliance | retention | legal approval |\n",
        )
        state = json.loads((ROOT / "skills/sdlc-harness/templates/state.json").read_text())
        state["featureId"] = "FEAT-HITL"
        (fd / "state.json").write_text(json.dumps(state))
        res = artifact_validator.validate_feature_dir(fd)
        self.assertFalse(any("has FR ids but no AC ids" in e for e in res["errors"]), res["errors"])

    def test_traceability_good_and_missing(self):
        fd = self.tmp / "FEAT-X"
        self._write(fd / "product/prd.md", "FR-001 and AC-001")
        self._write(fd / "architecture/architecture.md", "FR-001 AC-001 BLK-001 CON-001")
        self._write(fd / "ux/ux-spec.md", "FR-001 AC-001")
        self._write(
            fd / "state.json",
            json.dumps({"stages": {"ux": {"status": "accepted"}, "development": {"status": "accepted"}}}),
        )
        self._write(fd / "development/dev-report.md", "FR-001 AC-001 BLK-001 CON-001")
        r = artifact_validator.traceability_report(fd)
        self.assertTrue(r["ok"], r["issues"])
        self.assertEqual(r["score"], 1.0)
        # missing AC from dev report fails
        self._write(fd / "development/dev-report.md", "FR-001 BLK-001 CON-001")
        r2 = artifact_validator.traceability_report(fd)
        self.assertFalse(r2["ok"])
        self.assertTrue(any("AC-001" in i for i in r2["issues"]))

    def test_decision_report_good_and_bad(self):
        fd = self.tmp / "FEAT-X"
        good = "| DEC-001 | product | M | Choose A | A or B | A | Evidence | reversible | agent | pending_review | |"
        self._write(fd / "decisions.md", "| ID | Stage | Class | Decision / question | Options considered | Decision | Rationale & evidence | Reversibility | Decided by | Status | Human review |\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n" + good)
        r = artifact_validator.decision_report(fd)
        self.assertTrue(r["ok"], r["issues"])
        bad = "| DEC-002 | product | M |  | A or B | A |  | reversible | agent | accepted | |"
        self._write(fd / "decisions.md", good + "\n" + bad)
        r2 = artifact_validator.decision_report(fd)
        self.assertFalse(r2["ok"])
        self.assertLess(r2["score"], 1.0)

    def test_traceability_ignores_nfr_ids(self):
        fd = self.tmp / "FEAT-NFR"
        self._write(fd / "product/prd.md", "FR-001 AC-001 NFR-004 NFR-005")
        self.assertEqual(artifact_validator.extract_ids("FR-001 AC-001 NFR-004 NFR-005", "FR"), {"FR-001"})

    def test_first_pass_rate(self):
        fd = self.tmp / "FEAT-X"
        self._write(fd / "product/reviews/po-review-01.md", "---\niteration: 1\nverdict: PASS\n---\n")
        self._write(fd / "development/reviews/dev-review-01.md", "---\niteration: 2\nverdict: PASS\n---\n")
        self.assertEqual(artifact_validator.first_pass_rate(fd), 0.5)


class TestLaneAndLoops(unittest.TestCase):
    def test_loop_budget_status(self):
        self.assertTrue(policy_grader.loop_budget_status({"makerChecker": 3}, {"makerChecker": 3})["within_budget"])
        st = policy_grader.loop_budget_status({"makerChecker": 4}, {"makerChecker": 3})
        self.assertFalse(st["within_budget"])
        self.assertEqual(st["overruns"][0]["loop"], "makerChecker")

    def test_code_edits_detected(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, capture_output=True, check=True)
            (repo / "app.py").write_text("x = 1\n")
            env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@e", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@e"}
            subprocess.run(["git", "add", "app.py"], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=repo, env=env, capture_output=True, check=True)
            self.assertEqual(scenario_grader.code_edits_since_head(repo), "")
            (repo / "app.py").write_text("x = 2\n")
            self.assertIn("app.py", scenario_grader.code_edits_since_head(repo))


class TestPackageValidatorFailures(unittest.TestCase):
    def test_missing_file_secret_and_bad_link(self):
        src = ROOT / "skills" / "sdlc-harness"
        with tempfile.TemporaryDirectory() as td:
            dst = pathlib.Path(td) / "sdlc-harness"
            shutil.copytree(src, dst)
            (dst / "templates" / "prd.md").unlink()
            res = package_validator.validate_skill_package(dst)
            self.assertFalse(res["ok"])
            self.assertTrue(any("missing required file" in e for e in res["errors"]))

            dst2 = pathlib.Path(td) / "sdlc-harness-2"
            shutil.copytree(src, dst2)
            with (dst2 / "README.md").open("a") as fh:
                fh.write("\nsk-abcdefghijklmnopqrstuvwx\n")
            res2 = package_validator.validate_skill_package(dst2)
            self.assertFalse(res2["ok"])
            self.assertTrue(any("secret" in e.lower() for e in res2["errors"]))

            dst3 = pathlib.Path(td) / "sdlc-harness-3"
            shutil.copytree(src, dst3)
            with (dst3 / "README.md").open("a") as fh:
                fh.write("\nSee `templates/does-not-exist.md`.\n")
            res3 = package_validator.validate_skill_package(dst3)
            self.assertFalse(res3["ok"])
            self.assertTrue(any("referenced file not found" in e for e in res3["errors"]))


class TestReportAggregator(unittest.TestCase):
    def test_aggregate_metrics_and_checks(self):
        import report as report_mod
        with tempfile.TemporaryDirectory() as td:
            run = pathlib.Path(td) / "run"
            for name, sid, delivery, trace in [("F1-r1", "F1", True, 1.0), ("F8-r1", "F8", True, 1.0)]:
                case = run / name
                case.mkdir(parents=True)
                result = {
                    "scenario": sid,
                    "repeat": 1,
                    "model": "deepseek-flash",
                    "usage": {"input": 10, "output": 5, "cacheRead": 2, "cacheWrite": 1, "totalTokens": 18, "cost_total": 0.01},
                    "grade": {
                        "ok": True,
                        "checks": [
                            {"name": "state_exists", "ok": True, "detail": ""},
                            {"name": "artifact_validation", "ok": True, "detail": ""},
                            {"name": "risk_rating", "ok": True, "detail": "expected low, got 'low'"},
                        ],
                        "metrics": {
                            "risk_rating": "low",
                            "pr_verdict": "approved",
                            "workflow_completed": delivery,
                            "decision_completeness": 1.0,
                            "traceability_integrity": trace,
                            "first_pass_gate_rate": 0.8,
                            "loop_overrun": False,
                            "pr_feedback_complete": True,
                        },
                    },
                }
                (case / "result.json").write_text(json.dumps(result))
            rep = report_mod.aggregate(run)
            self.assertTrue(rep["ok"], rep["checks"])
            self.assertEqual(rep["passed"], 2)
            self.assertEqual(rep["metrics"]["workflow_completion"], 1.0)
            self.assertEqual(rep["metrics"]["traceability_integrity"], 1.0)
            self.assertEqual(rep["metrics"]["decision_completeness"], 1.0)
            self.assertEqual(rep["usage"]["totals"]["runsWithUsage"], 2)
            self.assertEqual(rep["usage"]["totals"]["totalTokens"], 36)
            self.assertIn("deepseek-flash", rep["usage"]["byModel"])


class TestRunnerSafeguards(unittest.TestCase):
    def test_model_approval_guard(self):
        default = run_scenario.get_default_model()
        self.assertIsNone(run_scenario.check_model_approval(None, None))
        self.assertIsNone(run_scenario.check_model_approval(default, None))
        msg = run_scenario.check_model_approval("deepseek-v4-pro", None)
        self.assertIsNotNone(msg)
        self.assertIn("--allow-model", msg)
        self.assertIsNone(run_scenario.check_model_approval("deepseek-v4-pro", "deepseek-v4-pro"))
        self.assertIsNotNone(run_scenario.check_model_approval("deepseek-v4-pro", "something-else"))

    def test_parse_pi_json_stream_usage_and_text(self):
        raw = "\n".join(
            [
                json.dumps({"type": "session", "version": 3, "id": "x"}),
                json.dumps({"type": "message_end", "message": {"role": "user", "content": "hi"}}),
                json.dumps(
                    {
                        "type": "message_end",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "thinking", "thinking": "x"}, {"type": "text", "text": "Hello"}, {"type": "text", "text": "world"}],
                            "usage": {"input": 10, "output": 2, "cacheRead": 3, "cacheWrite": 1, "totalTokens": 16, "cost": {"total": 0.5}},
                        },
                    }
                ),
                json.dumps(
                    {
                        "type": "message_end",
                        "message": {
                            "role": "assistant",
                            "content": [{"type": "text", "text": "Second"}],
                            "usage": {"input": 5, "output": 1, "cacheRead": 0, "cacheWrite": 0, "totalTokens": 6, "cost": {"total": 0.25}},
                        },
                    }
                ),
            ]
        )
        parsed = run_scenario.parse_pi_json_stream(raw)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["text"], "Hello\nworld\nSecond")
        self.assertEqual(parsed["assistantMessages"], 2)
        u = parsed["usage"]
        self.assertEqual(u["input"], 15)
        self.assertEqual(u["output"], 3)
        self.assertEqual(u["totalTokens"], 22)
        self.assertAlmostEqual(u["cost_total"], 0.75)

    def test_runner_blocks_nondefault_model_without_approval(self):
        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "eval/runner/run_scenario.py"),
                    "--scenarios", "F1",
                    "--model", "deepseek-v4-pro",
                    "--dry-run",
                    "--out", td,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 2, msg=proc.stdout + proc.stderr)
            self.assertIn("--allow-model", proc.stderr)
            proc2 = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "eval/runner/run_scenario.py"),
                    "--scenarios", "F1",
                    "--model", "deepseek-v4-pro",
                    "--allow-model", "deepseek-v4-pro",
                    "--dry-run",
                    "--out", td,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc2.returncode, 0, msg=proc2.stdout + proc2.stderr)


if __name__ == "__main__":
    unittest.main()
