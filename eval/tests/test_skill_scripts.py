#!/usr/bin/env python3
"""Deterministic tests for the helper scripts shipped inside the skill package."""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "sdlc-harness" / "scripts"


class TestSkillScripts(unittest.TestCase):
    def test_init_validate_hash_risk_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            project = pathlib.Path(td)
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "init_feature.py"),
                    "--project-root", str(project),
                    "--feature-id", "FEAT-001",
                    "--title", "Test feature",
                    "--mode", "autonomous",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            info = json.loads(proc.stdout)
            self.assertTrue(pathlib.Path(info["statePath"]).is_file())
            self.assertTrue(pathlib.Path(info["decisionsPath"]).is_file())
            self.assertTrue((project / "docs" / "constitution.md").is_file())
            self.assertTrue(info["constitutionCreated"])
            state = json.loads(pathlib.Path(info["statePath"]).read_text())
            self.assertEqual(state["featureId"], "FEAT-001")
            self.assertEqual(state["operationalMode"], "autonomous")
            self.assertEqual(state["config"]["artifactRoot"], "docs/artifacts")
            self.assertEqual(state["currentStage"], "product")

            # Re-init without --force refuses
            proc2 = subprocess.run(
                [sys.executable, str(SCRIPTS / "init_feature.py"), "--project-root", str(project), "--feature-id", "FEAT-001"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc2.returncode, 2)

            # Validate empty feature passes
            val = subprocess.run(
                [sys.executable, str(SCRIPTS / "validate_artifacts.py"), info["featureDir"]],
                capture_output=True,
                text=True,
            )
            self.assertEqual(val.returncode, 0, msg=val.stdout + val.stderr)
            self.assertTrue(json.loads(val.stdout)["ok"])

            # Hash artifact script
            target = pathlib.Path(info["featureDir"]) / "brief.md"
            target.write_text("hello")
            h = subprocess.run([sys.executable, str(SCRIPTS / "hash_artifact.py"), str(target)], capture_output=True, text=True)
            self.assertEqual(h.returncode, 0)
            self.assertEqual(json.loads(h.stdout)["sha256"], hashlib.sha256(b"hello").hexdigest())

    def test_risk_policy_cli(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "risk_policy.py"),
                "--factors", "complexity=low,blast_radius=medium,sensitive_areas=low,verification=low,reversibility=low",
                "--checks", "pass",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        out = json.loads(proc.stdout)
        self.assertEqual(out["risk"], "medium")
        self.assertEqual(out["verdict"], "HUMAN_REVIEW_REQUIRED")
        self.assertTrue(out["human_review_required"])
        self.assertEqual(out["g2"], "pending_human")

        proc2 = subprocess.run(
            [sys.executable, str(SCRIPTS / "risk_policy.py"), "--risk", "low", "--checks", "fail"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc2.returncode, 0)
        self.assertEqual(json.loads(proc2.stdout)["verdict"], "CHANGES_REQUESTED")

        proc3 = subprocess.run(
            [sys.executable, str(SCRIPTS / "risk_policy.py"), "--risk", "low", "--checks", "pass", "--blocking"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(json.loads(proc3.stdout)["verdict"], "CHANGES_REQUESTED")

    def test_validate_detects_bad_hash(self):
        with tempfile.TemporaryDirectory() as td:
            project = pathlib.Path(td)
            init = subprocess.run(
                [sys.executable, str(SCRIPTS / "init_feature.py"), "--project-root", str(project), "--feature-id", "FEAT-002"],
                capture_output=True,
                text=True,
            )
            info = json.loads(init.stdout)
            feature_dir = pathlib.Path(info["featureDir"])
            prd = feature_dir / "product" / "prd.md"
            prd.write_text(
                "---\nartifact: prd\nfeature_id: FEAT-002\nstage: product\nversion: 1\nstatus: accepted\nauthor_role: po-maker\n---\n\n# PRD\n"
            )
            state = json.loads((feature_dir / "state.json").read_text())
            state["stages"]["product"].update(
                {
                    "status": "accepted",
                    "artifact": "product/prd.md",
                    "artifactVersion": 1,
                    "artifactHash": hashlib.sha256(prd.read_bytes()).hexdigest(),
                    "verdict": "PASS",
                }
            )
            (feature_dir / "state.json").write_text(json.dumps(state))
            ok = subprocess.run([sys.executable, str(SCRIPTS / "validate_artifacts.py"), str(feature_dir)], capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, msg=ok.stdout)
            prd.write_text(prd.read_text() + "\nedited\n")
            bad = subprocess.run([sys.executable, str(SCRIPTS / "validate_artifacts.py"), str(feature_dir)], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1)
            self.assertIn("artifactHash mismatch", bad.stdout)


if __name__ == "__main__":
    unittest.main()
