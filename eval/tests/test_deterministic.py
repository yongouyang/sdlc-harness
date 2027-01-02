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

PR_BODY_SECTIONS = ("Smallest-Visual Summary", "Before/After Evidence", "Merge Danger")


class TestSkillPackage(unittest.TestCase):
    def test_package_structure_and_templates(self):
        result = package_validator.validate_skill_package()
        self.assertTrue(result["ok"], msg="\n".join(result["errors"]))

    def test_rubrics_docs_synced(self):
        self.assertEqual(
            (ROOT / "docs" / "rubrics.md").read_bytes(),
            (ROOT / "skills" / "sdlc-harness" / "references" / "rubrics.md").read_bytes(),
            "docs/rubrics.md and skills/sdlc-harness/references/rubrics.md must stay identical",
        )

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


    def test_pr_body_template_sections_and_guidance(self):
        template_path = ROOT / "skills/sdlc-harness/templates/pr-body.md"
        self.assertTrue(template_path.is_file(), f"missing {template_path}")
        text = template_path.read_text()
        h1 = [line for line in text.splitlines() if line.startswith("# ")]
        h2 = [line for line in text.splitlines() if line.startswith("## ")]
        self.assertEqual(len(h1), 1, "template needs exactly one H1 title")
        self.assertEqual(h2, [f"## {name}" for name in PR_BODY_SECTIONS])
        self.assertFalse([line for line in text.splitlines() if line.startswith("###")], "template should not skip heading levels")

        sections = {}
        current = None
        for line in text.splitlines():
            if line.startswith("## "):
                current = line[3:].strip()
                sections[current] = []
            elif current is not None:
                sections[current].append(line)

        visual = "\n".join(sections["Smallest-Visual Summary"]).lower()
        for token in ("smallest sufficient visual", "diagram", "tree", "diff"):
            self.assertIn(token, visual)
        evidence = "\n".join(sections["Before/After Evidence"]).lower()
        for token in ("before", "after", "command", "output", "diff"):
            self.assertIn(token, evidence)
        danger = "\n".join(sections["Merge Danger"]).lower()
        for token in ("one-way door", "two-way door", "blast radius", "rollback plan", "reviewer attention"):
            self.assertIn(token, danger)

        intro = text.split("## Smallest-Visual Summary", 1)[0]
        self.assertIn("Replace every placeholder before merging", intro)
        self.assertIn("no section may be left empty", intro.lower())

    def test_pr_body_template_references_inventories_and_validation(self):
        ref_text = (ROOT / "skills/sdlc-harness/references/stages/pr-review.md").read_text()
        ref_lines = [line for line in ref_text.splitlines() if "templates/pr-body.md" in line]
        self.assertGreaterEqual(len(ref_lines), 1, "PR review reference must link templates/pr-body.md")
        self.assertTrue(any("when a pr body exists" in line.lower() for line in ref_text.splitlines()), "checker audit must verify the PR body")
        for term in PR_BODY_SECTIONS + ("rollback plan", "reviewer attention"):
            self.assertIn(term.lower(), ref_text.lower())
        for forbidden in ("/Users/", "/home/", "http://", "https://"):
            self.assertNotIn(forbidden, ref_lines[0])

        readme_text = (ROOT / "skills/sdlc-harness/README.md").read_text()
        readme_lines = [line for line in readme_text.splitlines() if "templates/pr-body.md" in line]
        self.assertEqual(len(readme_lines), 1, "README must list templates/pr-body.md exactly once")
        row = readme_lines[0]
        self.assertTrue(row.strip().startswith("|"), "README entry must be in a markdown table row")
        contents_marker = readme_text.index("## Contents")
        validation_marker = readme_text.index("## Validation")
        self.assertGreaterEqual(readme_text.index(row), contents_marker)
        self.assertLess(readme_text.index(row), validation_marker)
        for term in PR_BODY_SECTIONS:
            self.assertIn(term, row)

        self.assertIn("templates/pr-body.md", package_validator.REQUIRED_FILES)
        state_doc = (ROOT / "skills/sdlc-harness/references/state-and-artifacts.md").read_text()
        self.assertIn("pr-body.md", state_doc)
        design_doc = (ROOT / "docs/design-spec.md").read_text()
        self.assertIn("pr-body.md", design_doc)
        ux_doc = (ROOT / "skills/sdlc-harness/references/stages/ux.md").read_text()
        self.assertIn("named human reviewer", ux_doc)
        self.assertIn("general task instruction is not sufficient human approval", ux_doc)
        result = package_validator.validate_skill_package()
        self.assertTrue(result["ok"], msg="\n".join(result["errors"]))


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
    @staticmethod
    def _report(
        rows,
        *,
        mode="sequential (default/fallback)",
        integration="feature/T",
        final_head="abc1234",
        fallback="sequential fallback",
        records=None,
    ):
        table = "\n".join(rows)
        record_rows = "\n".join(records or ["| | | | | |"])
        return (
            "# Dev\n\n"
            "## 2. Task Breakdown & Traceability\n"
            "| Task ID | Description | Block(s) | FR / AC | Blocked by | Demoable outcome | Branch / worktree | Changed files | Status |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
            f"{table}\n\n"
            "**Execution metadata**\n"
            "| Field | Value |\n"
            "| :--- | :--- |\n"
            f"| Execution mode | {mode} |\n"
            f"| Integration branch | {integration} |\n"
            f"| Final head commit | {final_head} |\n"
            f"| Capability check / fallback reason | {fallback} |\n\n"
            "| Task ID | Branch | Worktree | Worktree base | Merge commit |\n"
            "| :--- | :--- | :--- | :--- | :--- |\n"
            f"{record_rows}\n"
        )

    def test_require_task_graph_markers_and_valid_graph(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            dev_report = repo / "docs" / "artifacts" / "FEAT-T" / "development" / "dev-report.md"
            dev_report.parent.mkdir(parents=True)
            scenario = {"id": "T", "expected": {"feature_id": "FEAT-T", "require_task_graph": True}}
            dev_report.write_text(self._report([
                "| TASK-001 | Prefactor | BLK-001 | FR-001 / AC-001 | — | Demo one | — | app.py | done |",
                "| TASK-002 | Slice two | BLK-001 | FR-002 / AC-002 | TASK-001 | Demo two | — | app.py | done |",
            ]))
            grade = scenario_grader.grade_scenario(scenario, repo, {})
            checks = {c["name"]: c for c in grade["checks"]}
            self.assertTrue(checks["task_graph"]["ok"], checks["task_graph"]["detail"])
            self.assertTrue(checks["task_graph_consistency"]["ok"], checks["task_graph_consistency"]["detail"])
            dev_report.write_text("# Dev\n\nBlocked by only\n")
            grade = scenario_grader.grade_scenario(scenario, repo, {})
            checks = {c["name"]: c for c in grade["checks"]}
            self.assertFalse(checks["task_graph"]["ok"])
            self.assertIn("Demoable outcome", checks["task_graph"]["detail"])
            self.assertFalse(checks["task_graph_consistency"]["ok"])

    def test_task_graph_consistency_failures(self):
        cases = [
            (
                "unknown blocker",
                ["| TASK-001 | Slice | BLK-001 | FR-001 | TASK-999 | Demo | — | app.py | done |"],
                "unknown blocker",
            ),
            (
                "cycle",
                [
                    "| TASK-001 | A | BLK-001 | FR-001 | TASK-002 | Demo A | — | app.py | done |",
                    "| TASK-002 | B | BLK-001 | FR-002 | TASK-001 | Demo B | — | app.py | done |",
                ],
                "cycle",
            ),
            (
                "done order violation",
                [
                    "| TASK-001 | A | BLK-001 | FR-001 | TASK-002 | Demo A | — | app.py | done |",
                    "| TASK-002 | B | BLK-001 | FR-002 | — | Demo B | — | app.py | done |",
                ],
                "done order",
            ),
            (
                "self block",
                ["| TASK-001 | A | BLK-001 | FR-001 | TASK-001 | Demo A | — | app.py | done |"],
                "self-blocking",
            ),
            (
                "ready with unfinished blocker",
                [
                    "| TASK-001 | A | BLK-001 | FR-001 | — | Demo A | — | app.py | in_progress |",
                    "| TASK-002 | B | BLK-001 | FR-002 | TASK-001 | Demo B | — | app.py | ready |",
                ],
                "ready but blocker",
            ),
        ]
        for name, rows, expected in cases:
            with self.subTest(name=name):
                parsed = scenario_grader.parse_task_graph(self._report(rows))
                self.assertFalse(parsed["ok"], parsed)
                self.assertTrue(any(expected in e for e in parsed["errors"]), parsed["errors"])

    def test_execution_records_sequential_fallback_valid(self):
        rows = [
            "| TASK-001 | Slice A | BLK-001 | FR-001 | — | Demo A | — | app.py | done |",
            "| TASK-002 | Slice B | BLK-002 | FR-002 | — | Demo B | — | tags.py | done |",
        ]
        parsed = scenario_grader.parse_execution_records(self._report(rows))
        self.assertTrue(parsed["ok"], parsed)
        self.assertEqual(parsed["mode"], "sequential")

    def test_execution_records_backticked_sequential_with_parenthetical_parallel(self):
        rows = [
            "| TASK-001 | Slice A | BLK-001 | FR-001 | — | Demo A | — | app.py | done |",
        ]
        text = self._report(
            rows,
            mode="`sequential` fallback (default when parallel capabilities are incomplete)",
            fallback="worktree yes, no subagents; sequential fallback selected",
        )
        parsed = scenario_grader.parse_execution_records(text)
        self.assertTrue(parsed["ok"], parsed)
        self.assertEqual(parsed["mode"], "sequential")

    def test_execution_records_parallel_requires_worktree_and_merge(self):
        rows = [
            "| TASK-001 | Slice A | BLK-001 | FR-001 | — | Demo A | — | app.py | done |",
            "| TASK-002 | Slice B | BLK-002 | FR-002 | — | Demo B | — | tags.py | done |",
        ]
        valid_records = [
            "| TASK-001 | task/TASK-001 | /tmp/w1 | abc1234 | def5678 |",
            "| TASK-002 | task/TASK-002 | /tmp/w2 | abc1234 | 0f1e2d3 |",
        ]
        text = self._report(
            rows,
            mode="parallel (capability-gated)",
            integration="feature/T",
            final_head="9a8b7c6",
            fallback="fresh subagents + worktrees available",
            records=valid_records,
        )
        parsed = scenario_grader.parse_execution_records(text)
        self.assertTrue(parsed["ok"], parsed)
        self.assertEqual(parsed["mode"], "parallel")

        missing = self._report(
            rows,
            mode="parallel",
            records=["| TASK-001 | — | — | — | — |", "| TASK-002 | — | — | — | — |"],
        )
        parsed = scenario_grader.parse_execution_records(missing)
        self.assertFalse(parsed["ok"])
        self.assertTrue(any("missing parallel branch" in e or "missing parallel worktree" in e for e in parsed["errors"]), parsed["errors"])
        self.assertTrue(any("missing parallel merge commit" in e for e in parsed["errors"]), parsed["errors"])

        placeholder = self._report(
            rows,
            mode="parallel",
            final_head="<recorded in state.json commitSha>",
            records=valid_records,
        )
        parsed = scenario_grader.parse_execution_records(placeholder)
        self.assertFalse(parsed["ok"])
        self.assertTrue(any("Final head commit" in e for e in parsed["errors"]), parsed["errors"])


class TestTwoAxisGrader(unittest.TestCase):
    @staticmethod
    def _report(standards_rows, spec_rows, std_summary, spec_summary):
        return (
            "# Pull Request Review\n\n"
            "## 3. Standards Review (Standards axis)\n"
            "| Finding | Severity | File:line | Standard / smell | Description | Required action |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            + "\n".join(standards_rows)
            + f"\n\n**Standards axis summary:** {std_summary}\n\n"
            "## 4. Spec Review (Spec axis)\n"
            "| Finding | Severity | File:line | Linked ID | Spec statement | Observed | Required action |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
            + "\n".join(spec_rows)
            + f"\n\n**Spec axis summary:** {spec_summary}\n\n"
            "## 5. Findings\n| Finding | Axis |\n| :--- | :--- |\n"
        )

    def test_standards_pass_spec_fail_is_separated(self):
        text = self._report(
            ["| none | — | — | — | No standards findings | — |"],
            ["| PRF-001 | blocking | app.py:10 | AC-002 | Empty tag raises ValueError | Returns empty string | Raise ValueError |"],
            "`0 findings (0 blocking, 0 advisory); worst: none.`",
            "`1 findings (1 blocking, 0 advisory); worst: missing AC-002 error.`",
        )
        parsed = scenario_grader.two_axis_report(text)
        self.assertTrue(parsed["ok"], parsed)
        self.assertEqual(parsed["standards_count"], 0)
        self.assertEqual(parsed["spec_count"], 1)
        self.assertEqual(parsed["standards_ids"], [])
        self.assertEqual(parsed["spec_ids"], ["PRF-001"])

    def test_spec_pass_standards_fail_is_separated(self):
        text = self._report(
            ["| PRF-001 | blocking | app.py:1 | CODING_STANDARDS.md | Missing docstring | Add docstring |"],
            ["| none | — | — | — | — | Meets all AC | — |"],
            "`1 findings (1 blocking, 0 advisory); worst: missing docstring.`",
            "`0 findings (0 blocking, 0 advisory); worst: none.`",
        )
        parsed = scenario_grader.two_axis_report(text)
        self.assertTrue(parsed["ok"], parsed)
        self.assertEqual(parsed["standards_count"], 1)
        self.assertEqual(parsed["spec_count"], 0)

    def test_cross_axis_id_reuse_and_missing_summary_fail(self):
        reused = self._report(
            ["| PRF-001 | blocking | app.py:1 | Standard | Issue | Fix |"],
            ["| PRF-001 | blocking | app.py:1 | AC-001 | Issue | Fix |"],
            "`1 findings (1 blocking, 0 advisory); worst: x.`",
            "`1 findings (1 blocking, 0 advisory); worst: x.`",
        )
        parsed = scenario_grader.two_axis_report(reused)
        self.assertFalse(parsed["ok"])
        self.assertTrue(any("reused across axes" in e for e in parsed["errors"]), parsed["errors"])
        missing = "## 3. Standards Review\nno summary\n\n## 4. Spec Review\nno summary\n"
        parsed = scenario_grader.two_axis_report(missing)
        self.assertFalse(parsed["ok"])
        self.assertTrue(any("summary" in e for e in parsed["errors"]), parsed["errors"])

    def test_axis_finding_counts_check_wiring(self):
        with tempfile.TemporaryDirectory() as td:
            repo = pathlib.Path(td)
            pr = repo / "docs" / "artifacts" / "FEAT-T" / "pr-review" / "pr-review.md"
            pr.parent.mkdir(parents=True)
            pr.write_text(self._report(
                ["| none | — | — | — | No standards findings | — |"],
                ["| PRF-001 | blocking | app.py:10 | AC-002 | Spec mismatch | Fix |"],
                "`0 findings (0 blocking, 0 advisory); worst: none.`",
                "`1 findings (1 blocking, 0 advisory); worst: x.`",
            ))
            scenario = {
                "id": "T",
                "expected": {
                    "feature_id": "FEAT-T",
                    "require_two_axis_separation": True,
                    "require_axis_finding_counts": {"standards": {"max": 0}, "spec": {"min": 1}},
                },
            }
            grade = scenario_grader.grade_scenario(scenario, repo, {})
            checks = {c["name"]: c for c in grade["checks"]}
            self.assertTrue(checks["two_axis_separation"]["ok"], checks["two_axis_separation"]["detail"])
            self.assertTrue(checks["axis_finding_counts"]["ok"], checks["axis_finding_counts"]["detail"])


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
