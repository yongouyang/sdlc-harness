#!/usr/bin/env python3
"""Run model-in-the-loop scenarios against an Agent Skills host (default: pi)."""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import json
import os
import pathlib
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
DEFAULT_MODEL = "deepseek-flash"


def get_default_model() -> str:
    """Read the host's configured default model if available; fall back to deepseek-flash."""
    agent_dir = pathlib.Path(os.environ.get("PI_CODING_AGENT_DIR", pathlib.Path.home() / ".pi" / "agent"))
    settings = agent_dir / "settings.json"
    try:
        data = json.loads(settings.read_text())
        return str(data.get("defaultModel") or DEFAULT_MODEL)
    except Exception:
        return DEFAULT_MODEL


def check_model_approval(model: str | None, allow_model: str | None) -> str | None:
    """Guard against accidentally spending on a non-default model."""
    if not model:
        return None
    default = get_default_model()
    if model == default:
        return None
    if allow_model == model:
        return None
    return (
        f"Refusing to run non-default model {model!r} (default: {default!r}). "
        f"Re-run with `--allow-model {model}` to explicitly approve this model."
    )


def parse_pi_json_stream(raw: str) -> dict:
    """Parse Pi --mode json JSONL events into assistant text and summed usage."""
    texts: list[str] = []
    events = 0
    assistant_messages = 0
    usage_totals = {
        "input": 0,
        "output": 0,
        "cacheRead": 0,
        "cacheWrite": 0,
        "totalTokens": 0,
        "cost_total": 0.0,
    }
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if not isinstance(ev, dict):
            continue
        events += 1
        if ev.get("type") != "message_end":
            continue
        msg = ev.get("message") or {}
        if not isinstance(msg, dict) or msg.get("role") != "assistant":
            continue
        assistant_messages += 1
        content = msg.get("content")
        if isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    txt = block.get("text")
                    if txt:
                        texts.append(str(txt))
        elif isinstance(content, str):
            texts.append(content)
        usage = msg.get("usage") or {}
        if isinstance(usage, dict):
            for key in ("input", "output", "cacheRead", "cacheWrite", "totalTokens"):
                try:
                    usage_totals[key] += int(usage.get(key) or 0)
                except (TypeError, ValueError):
                    pass
            cost = usage.get("cost") or {}
            if isinstance(cost, dict):
                try:
                    usage_totals["cost_total"] += float(cost.get("total") or 0)
                except (TypeError, ValueError):
                    pass

    parsed_ok = events > 0 and assistant_messages > 0
    text = "\n".join(texts).strip()
    if not text:
        text = raw.strip()
    usage = dict(usage_totals) if assistant_messages > 0 else None
    return {
        "ok": parsed_ok,
        "text": text,
        "usage": usage,
        "events": events,
        "assistantMessages": assistant_messages,
    }


def build_host_command(host_command: str, skill_dir: pathlib.Path, model: str | None, prompt: str) -> list[str]:
    cmd = [
        host_command,
        "--mode",
        "json",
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


def add_usage(total: dict, usage: dict | None) -> None:
    if not isinstance(usage, dict):
        return
    for key in ("input", "output", "cacheRead", "cacheWrite", "totalTokens"):
        total[key] = total.get(key, 0) + int(usage.get(key) or 0)
    total["cost_total"] = total.get("cost_total", 0.0) + float(usage.get("cost_total") or 0.0)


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
        result["usage"] = None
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
        raw_stdout, stderr = proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        exit_code = 124
        raw_stdout = (exc.stdout or b"").decode(errors="ignore") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = (exc.stderr or b"").decode(errors="ignore") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        stderr += f"\n[eval runner] timed out after {args.timeout}s"
    duration_ms = int((time.time() - start) * 1000)

    parsed = parse_pi_json_stream(raw_stdout)
    if parsed["ok"] or parsed["events"] > 0:
        (case_dir / "events.jsonl").write_text(raw_stdout)
    display_stdout = parsed["text"] if parsed["text"] else raw_stdout
    (case_dir / "stdout.log").write_text(display_stdout)
    (case_dir / "stderr.log").write_text(stderr)
    (case_dir / "stdout_stderr.log").write_text(display_stdout + "\n" + stderr)

    extra_text = display_stdout + "\n" + stderr
    grade = scenario_grader.grade_scenario(scenario, repo, info, extra_text)
    grade["exit_code"] = exit_code
    grade["duration_ms"] = duration_ms
    result.update(
        {
            "exit_code": exit_code,
            "duration_ms": duration_ms,
            "usage": parsed["usage"],
            "streamParsed": parsed["ok"],
            "stdout_log": str(case_dir / "stdout.log"),
            "stderr_log": str(case_dir / "stderr.log"),
            "events_log": str(case_dir / "events.jsonl") if (case_dir / "events.jsonl").exists() else None,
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
    parser.add_argument(
        "--allow-model",
        default=None,
        help="Explicit approval for a non-default model; must exactly match --model",
    )
    parser.add_argument("--skill", default=str(SKILL_DIR), help="Path to sdlc-harness skill directory")
    parser.add_argument("--out", default=str(ROOT / "eval" / "results" / "runs"), help="Output root for runs")
    parser.add_argument("--timeout", type=int, default=3600, help="Per-run timeout seconds (default: 3600)")
    parser.add_argument("--dry-run", action="store_true", help="Generate fixtures/prompts only; do not invoke host")
    parser.add_argument("--workers", type=int, default=1, help="Number of scenarios to run in parallel (default: 1)")
    args = parser.parse_args()

    model_error = check_model_approval(args.model, args.allow_model)
    if model_error:
        print(f"[eval] ERROR: {model_error}", file=sys.stderr)
        return 2

    scenarios = scenario_grader.load_all_scenarios()
    if args.scenarios != "all":
        wanted = {s.strip() for s in args.scenarios.split(",") if s.strip()}
        scenarios = [s for s in scenarios if s["id"] in wanted]
        if not scenarios:
            print(f"No matching scenarios for {args.scenarios}", file=sys.stderr)
            return 2

    total_runs = len(scenarios) * args.repeats
    print(
        f"[eval] model={args.model or '(host default: ' + get_default_model() + ')'} "
        f"scenarios={len(scenarios)} repeats={args.repeats} runs={total_runs} workers={args.workers} "
        f"timeout={args.timeout}s",
        flush=True,
    )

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

    usage_total = {
        "input": 0,
        "output": 0,
        "cacheRead": 0,
        "cacheWrite": 0,
        "totalTokens": 0,
        "cost_total": 0.0,
        "runsWithUsage": 0,
    }
    for r in results:
        if isinstance(r.get("usage"), dict):
            add_usage(usage_total, r["usage"])
            usage_total["runsWithUsage"] += 1

    summary = {
        "runDir": str(out_dir),
        "dryRun": bool(args.dry_run),
        "hostCommand": args.host_command,
        "model": args.model or get_default_model(),
        "scenarios": [s["id"] for s in scenarios],
        "repeats": args.repeats,
        "usage": usage_total,
        "results": [
            {
                "scenario": r["scenario"],
                "repeat": r["repeat"],
                "exit_code": r["exit_code"],
                "duration_ms": r["duration_ms"],
                "usage": r.get("usage"),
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
