#!/usr/bin/env python3
"""Deterministic tests for the sdlc-harness skill package (no LLM required)."""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "graders"))

import artifact_validator  # noqa: E402
import package_validator  # noqa: E402
import policy_grader  # noqa: E402
import scenario_grader  # noqa: E402


class TestSkillPackage(unittest.TestCase):
    def test_package_structure_and_templates(self):
        result = package_validator.validate_skill_package()
        self.assertTrue(result["ok"], msg="\n".join(result["errors"]))

    def test_skill_router_and_invocation(self):
        skill_md = ROOT / "skills" / "sdlc-harness" / "SKILL.md"
        text = skill_md.read_text()
        fm, body = package_validator.parse_frontmatter(text)
        self.assertIsNotNone(fm)
        self.assertEqual(fm.get("name"), "sdlc-harness")
        description = fm.get("description", "")
        self.assertTrue(description)
        self.assertLessEqual(len(description), 1024)
        self.assertNotEqual(fm.get("disable-model-invocation", "").strip().lower(), "true")
        for ref in (
            "references/two-axis-review.md",
            "references/development-execution.md",
            "references/domain-modeling.md",
            "references/roles-and-capabilities.md",
        ):
            self.assertIn(f"`{ref}`", body, msg=f"SKILL.md body does not link {ref}")

    def test_state_template_defaults(self):
        state = json.loads(
            (ROOT / "skills/sdlc-harness/templates/state.json").read_text()
        )
        self.assertEqual(state["schemaVersion"], 3)
        self.assertEqual(state["operationalMode"], "autonomous")
        self.assertEqual(state["config"]["artifactRoot"], "docs/artifacts")
        self.assertEqual(
            set(state["stages"].keys()),
            {"product", "ux", "architecture", "development", "prReview", "delivery"},
        )
        self.assertEqual(state["config"]["maxLoopIterations"]["prReviewToDev"], 3)


class TestPolicyTruthTable(unittest.TestCase):
    def test_pr_policy_all_combinations(self):
        for mode in ("autonomous", "hitl"):
            for risk in ("low", "medium", "high"):
                for checks_pass in (True, False):
                    for blocking in (True, False):
                        outcome = policy_grader.evaluate_pr_policy(risk, checks_pass, blocking, mode)
                        with self.subTest(mode=mode, risk=risk, checks=checks_pass, blocking=blocking):
                            if not checks_pass or blocking:
                                self.assertEqual(outcome["verdict"], "CHANGES_REQUESTED")
                                self.assertEqual(outcome["return_to"], "development")
                            elif risk == "low":
                                self.assertEqual(outcome["verdict"], "APPROVED")
                                self.assertEqual(outcome["g2"], "auto_approved")
                                self.assertFalse(outcome["human_review_required"])
                            else:
                                self.assertEqual(outcome["verdict"], "HUMAN_REVIEW_REQUIRED")
                                self.assertTrue(outcome["human_review_required"])
                                self.assertEqual(outcome["g2"], "pending_human")

    def test_risk_rating_highest_factor_wins(self):
        self.assertEqual(
            policy_grader.risk_rating_from_factors(
                {
                    "complexity": "low",
                    "blast_radius": "medium",
                    "sensitive_areas": "low",
                    "verification": "low",
                    "reversibility": "low",
                }
            ),
            "medium",
        )
        self.assertEqual(
            policy_grader.risk_rating_from_factors(
                {
                    "complexity": "low",
                    "blast_radius": "low",
                    "sensitive_areas": "high",
                    "verification": "medium",
                    "reversibility": "low",
                }
            ),
            "high",
        )

    def test_unknown_factor_defaults_upward(self):
        self.assertEqual(
            policy_grader.risk_rating_from_factors({"complexity": "low", "mystery": "unknown"}),
            "high",
        )


class TestTaskGraphGrader(unittest.TestCase):
    def test_require_task_graph_markers(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            dev_report = repo / "docs" / "artifacts" / "FEAT-T" / "development" / "dev-report.md"
            dev_report.parent.mkdir(parents=True)
            scenario = {"id": "T", "expected": {"feature_id": "FEAT-T", "require_task_graph": True}}
            dev_report.write_text(
                "# Dev\n\n| Blocked by | Demoable outcome |\n"
                "| Execution mode | Integration branch | Final head commit |\n"
            )
            grade = scenario_grader.grade_scenario(scenario, repo, {})
            check = next(c for c in grade["checks"] if c["name"] == "task_graph")
            self.assertTrue(check["ok"], check["detail"])
            dev_report.write_text("# Dev\n\nBlocked by only\n")
            grade = scenario_grader.grade_scenario(scenario, repo, {})
            check = next(c for c in grade["checks"] if c["name"] == "task_graph")
            self.assertFalse(check["ok"])
            self.assertIn("Demoable outcome", check["detail"])


class TestArtifactValidator(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        feature = self.tmp / "FEAT-001"
        (feature / "product").mkdir(parents=True)
        shutil.copy(
            ROOT / "skills/sdlc-harness/templates/prd.md",
            feature / "product" / "prd.md",
        )
        state = json.loads(
            (ROOT / "skills/sdlc-harness/templates/state.json").read_text()
        )
        state["featureId"] = "FEAT-001"
        state["config"]["artifactRoot"] = str(self.tmp)
        h = hashlib.sha256((feature / "product" / "prd.md").read_bytes()).hexdigest()
        state["stages"]["product"].update(
            {
                "status": "in_review",
                "artifact": "product/prd.md",
                "artifactVersion": 1,
                "artifactHash": h,
            }
        )
        (feature / "state.json").write_text(json.dumps(state, indent=2))
        self.feature = feature

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_valid_feature_dir_passes(self):
        result = artifact_validator.validate_feature_dir(self.feature)
        self.assertTrue(result["ok"], msg="\n".join(result["errors"]))

    def test_edit_invalidates_hash(self):
        prd = self.feature / "product" / "prd.md"
        prd.write_text(prd.read_text() + "\nEdited after review.\n")
        result = artifact_validator.validate_feature_dir(self.feature)
        self.assertFalse(result["ok"])
        self.assertTrue(any("artifactHash mismatch" in e for e in result["errors"]))


if __name__ == "__main__":
    unittest.main()
