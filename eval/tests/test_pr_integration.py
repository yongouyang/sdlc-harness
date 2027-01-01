#!/usr/bin/env python3
"""Deterministic tests for the skill's optional PR integration helper."""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "skills" / "sdlc-harness" / "scripts" / "pr_integration.py"
MOCK_BIN = ROOT / "eval" / "mocks" / "bin"


def env_with_mock(extra=None):
    env = os.environ.copy()
    env["PATH"] = f"{MOCK_BIN}{os.pathsep}{env.get('PATH', '')}"
    if extra:
        env.update(extra)
    return env


class TestPRIntegration(unittest.TestCase):
    def test_info_and_status_via_mock_gh(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "info", "--pr", "1", "--provider", "github"],
            env=env_with_mock(),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
        info = json.loads(proc.stdout)
        self.assertTrue(info["ok"])
        self.assertEqual(info["provider"], "github")
        self.assertEqual(info["ciStatus"], "passing")
        self.assertEqual(info["baseSha"], "a" * 40)
        self.assertEqual(info["headSha"], "b" * 40)

        status = subprocess.run(
            [sys.executable, str(SCRIPT), "status", "--pr", "1", "--provider", "github"],
            env=env_with_mock(),
            capture_output=True,
            text=True,
        )
        self.assertEqual(status.returncode, 0)
        st = json.loads(status.stdout)
        self.assertEqual(st["ciStatus"], "passing")

    def test_diff_via_mock_gh(self):
        with tempfile.TemporaryDirectory() as td:
            out = pathlib.Path(td) / "pr.diff"
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "diff", "--pr", "1", "--provider", "github", "--out", str(out)],
                env=env_with_mock(),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            self.assertIn("diff --git", out.read_text())

    def test_post_records_comment_and_approval(self):
        with tempfile.TemporaryDirectory() as td:
            log = pathlib.Path(td) / "pr.jsonl"
            body = pathlib.Path(td) / "review.md"
            body.write_text("LGTM")
            env = env_with_mock({"PR_MOCK_LOG": str(log)})
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "post", "--pr", "1", "--provider", "github", "--event", "comment", "--body-file", str(body)],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)
            self.assertTrue(json.loads(proc.stdout)["posted"])
            proc2 = subprocess.run(
                [sys.executable, str(SCRIPT), "post", "--pr", "1", "--provider", "github", "--event", "approve", "--body-file", str(body)],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc2.returncode, 0)
            self.assertTrue(json.loads(proc2.stdout)["posted"])
            entries = [json.loads(line) for line in log.read_text().splitlines()]
            args = [e["args"] for e in entries]
            self.assertTrue(any(a[:2] == ["pr", "comment"] for a in args))
            self.assertTrue(any("--approve" in a for a in args))

    def test_missing_cli_returns_posted_false(self):
        with tempfile.TemporaryDirectory() as td:
            body = pathlib.Path(td) / "review.md"
            body.write_text("LGTM")
            env = {**os.environ, "PATH": "/usr/bin:/bin"}
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "post", "--pr", "1", "--provider", "github", "--event", "comment", "--body-file", str(body)],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 3)
            out = json.loads(proc.stdout)
            self.assertFalse(out["posted"])
            self.assertIn("error", out)


if __name__ == "__main__":
    unittest.main()
