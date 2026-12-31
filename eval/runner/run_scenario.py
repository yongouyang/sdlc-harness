#!/usr/bin/env python3
"""Run model-in-the-loop scenarios F1-F7 against an Agent Skills host (default: pi)."""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import json
import os
import pathlib
import shlex
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "fixtures"))
sys.path.insert(0, str(ROOT / "eval" / "graders"))

import make_fixtures  # noqa: E402
import scenario_grader  # noqa: E402

SKILL_DIR = ROOT / "skills" / "sdlc-harness"
MOCK_BIN = ROOT / "eval" / "mocks" / "bin"


def build_host_command(host_command: str, skill_dir: pathlib.Path, model: str | None, prompt: str) -> list[str]:
    cmd = [
        host_command,
        "--print",
        "--no-session",
        "--no-extensions",
        "--no-mcp",
        "--no-context-files",
        "--no-skills",
        "--no-prompt-templates",
        "--skill",
        str(skill_dir),
    ]
    if model:
        cmd.extend(["--model", model])
    cmd.append(prompt)
    return cmd


def resolve_prompt(template: str, info: dict) -> str:
    class _Safe(dict):
        def __missing__(self, key):  # noqa: D401
            return ""

    data = _Safe(info)
    data.setdefault("pr_url", "https://github.com/mock/repo/pull/1")
    return template.format_map(data)


def run_one(scenario: dict, repeat: int, out_dir: pathlib.Path, args) -> dict:
    sid = scenario["id"]
    case_dir = out_dir / f"{sid}-r{repeat}"
    if case_dir.exists():
        import shutil

        shutil.rmtree(case_dir)
    case_dir.mkdir(parents=True)
    info = make_fixtures.build_fixture(sid, case_dir)
    repo = pathlib.Path(info["repo"])
    (repo.parent / "fixture_info.json").write_text(json.dumps(info, indent=2))
    prompt = resolve_prompt(scenario["prompt"], info)
    (case_dir / "prompt.txt").write_text(prompt)

    cmd = build_host_command(args.host_command, pathlib.Path(args.skill), args.model, prompt)
    result = {
        "scenario": sid,
        "name": scenario.get("name"),
        "repeat": repeat,
        "repo": str(repo),
        "fixture_info": info,
        "prompt": prompt,
        "command": cmd,
        "model": args.model,
        "hostCommand": args.host_command,
        "dry_run": bool(args.dry_run),
    }

    if args.dry_run:
        result["exit_code"] = None
        result["duration_ms"] = 0
        result["grade"] = None
        (case_dir / "result.json").write_text(json.dumps(result, indent=2))
        return result

    env = os.environ.copy()
    env["PATH"] = f"{MOCK_BIN}{os.pathsep}{env.get('PATH', '')}"
    env["PR_MOCK_LOG"] = str(case_dir / "pr_mock.jsonl")
    env["GIT_AUTHOR_NAME"] = "SDLC Eval Agent"
    env["GIT_AUTHOR_EMAIL"] = "eval-agent@example.com"
    env["GIT_COMMITTER_NAME"] = "SDLC Eval Agent"
    env["GIT_COMMITTER_EMAIL"] = "eval-agent@example.com"

    start = time.time()
    try:
        proc = subprocess.run(
            cmd,
            cwd=repo,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=args.timeout,
        )
        exit_code = proc.returncode
        stdout, stderr = proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        exit_code = 124
        stdout = (exc.stdout or b"").decode(errors="ignore") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = (exc.stderr or b"").decode(errors="ignore") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        stderr += f"\n[eval runner] timed out after {args.timeout}s"
    duration_ms = int((time.time() - start) * 1000)
    (case_dir / "stdout.log").write_text(stdout)
    (case_dir / "stderr.log").write_text(stderr)
    (case_dir / "stdout_stderr.log").write_text(stdout + "\n" + stderr)

    grade = scenario_grader.grade_scenario(scenario, repo, info, stdout + "\n" + stderr)
    grade["exit_code"] = exit_code
    grade["duration_ms"] = duration_ms
    result.update(
        {
            "exit_code": exit_code,
            "duration_ms": duration_ms,
            "stdout_log": str(case_dir / "stdout.log"),
            "stderr_log": str(case_dir / "stderr.log"),
            "pr_mock_log": env["PR_MOCK_LOG"],
            "grade": grade,
        }
    )
    (case_dir / "result.json").write_text(json.dumps(result, indent=2))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenarios", default="all", help="Comma-separated scenario IDs or 'all'")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--host-command", default="pi", help="Host CLI executable (default: pi)")
    parser.add_argument("--model", default=None, help="Optional model argument passed to the host")
    parser.add_argument("--skill", default=str(SKILL_DIR), help="Path to sdlc-harness skill directory")
    parser.add_argument("--out", default=str(ROOT / "eval" / "results" / "runs"), help="Output root for runs")
    parser.add_argument("--timeout", type=int, default=3600, help="Per-run timeout seconds (default: 3600)")
    parser.add_argument("--dry-run", action="store_true", help="Generate fixtures/prompts only; do not invoke host")
    parser.add_argument("--workers", type=int, default=1, help="Number of scenarios to run in parallel (default: 1)")
    args = parser.parse_args()

    scenarios = scenario_grader.load_all_scenarios()
    if args.scenarios != "all":
        wanted = {s.strip() for s in args.scenarios.split(",") if s.strip()}
        scenarios = [s for s in scenarios if s["id"] in wanted]
        if not scenarios:
            print(f"No matching scenarios for {args.scenarios}", file=sys.stderr)
            return 2

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = pathlib.Path(args.out) / stamp
    out_dir.mkdir(parents=True, exist_ok=True)
    latest = pathlib.Path(args.out) / "latest"
    try:
        if latest.is_symlink() or latest.exists():
            latest.unlink()
    except Exception:
        pass
    latest.symlink_to(out_dir.name)

    tasks = [(scenario, r) for scenario in scenarios for r in range(1, args.repeats + 1)]

    def work(task):
        scenario, r = task
        print(f"[eval] running {scenario['id']} repeat {r}/{args.repeats} ...", flush=True)
        res = run_one(scenario, r, out_dir, args)
        status = "DRY" if args.dry_run else ("PASS" if (res.get("grade") or {}).get("ok") else "FAIL")
        print(f"[eval] {scenario['id']} r{r}: {status}", flush=True)
        return res

    results = []
    if args.workers > 1 and len(tasks) > 1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(work, t) for t in tasks]
            for fut in concurrent.futures.as_completed(futures):
                results.append(fut.result())
        order = {s["id"]: i for i, s in enumerate(scenarios)}
        results.sort(key=lambda r: (order.get(r["scenario"], 999), r["repeat"]))
    else:
        for t in tasks:
            results.append(work(t))

    summary = {
        "runDir": str(out_dir),
        "dryRun": bool(args.dry_run),
        "hostCommand": args.host_command,
        "model": args.model,
        "scenarios": [s["id"] for s in scenarios],
        "repeats": args.repeats,
        "results": [
            {
                "scenario": r["scenario"],
                "repeat": r["repeat"],
                "exit_code": r["exit_code"],
                "duration_ms": r["duration_ms"],
                "ok": (r.get("grade") or {}).get("ok"),
            }
            for r in results
        ],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    if args.dry_run:
        return 0
    return 0 if all((r.get("grade") or {}).get("ok") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
