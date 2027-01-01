#!/usr/bin/env python3
"""Optional PR integration helper for the sdlc-harness PR Reviewer.

Uses `gh` (GitHub) or `glab` (GitLab) when installed and authenticated.
Falls back to JSON output with posted=false/error so the skill can record feedback_posted:false.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys


def run_cmd(cmd: list[str], input_text: str | None = None, timeout: int = 90):
    try:
        proc = subprocess.run(
            cmd,
            input=input_text,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return 127, "", f"command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", f"command timed out after {timeout}s: {' '.join(cmd[:3])}"
    except Exception as exc:  # noqa: BLE001
        return 1, "", str(exc)


def detect_provider(pr: str | None, requested: str) -> str:
    if requested != "auto":
        return requested
    if pr and "gitlab" in pr.lower():
        return "gitlab"
    # inspect git origin when available
    try:
        rc, out, _ = run_cmd(["git", "remote", "get-url", "origin"], timeout=10)
        if rc == 0 and "gitlab" in out.lower():
            return "gitlab"
    except Exception:
        pass
    if shutil.which("gh") or os.environ.get("PR_MOCK_LOG"):
        return "github"
    if shutil.which("glab"):
        return "gitlab"
    return "github"


def compute_ci_status(checks) -> str:
    if not isinstance(checks, list) or not checks:
        return "none"
    states = []
    for c in checks:
        if not isinstance(c, dict):
            continue
        status = str(c.get("status") or c.get("state") or "").upper()
        conclusion = str(c.get("conclusion") or c.get("state") or "").upper()
        states.append((status, conclusion))
    if not states:
        return "none"
    failing = {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "FAILED"}
    pending = {"PENDING", "IN_PROGRESS", "QUEUED", "WAITING", "REQUESTED"}
    ok = {"SUCCESS", "NEUTRAL", "SKIPPED", "PASSED"}
    if any(con in failing or st in failing for st, con in states):
        return "failing"
    if any(st in pending or con in pending for st, con in states):
        return "pending"
    if all((con in ok or st in ok) for st, con in states):
        return "passing"
    return "unknown"


def github_info(pr: str, repo: str | None):
    fields = "number,url,baseRefOid,headRefOid,state,isDraft,statusCheckRollup,title"
    cmd = ["gh", "pr", "view", pr]
    if repo:
        cmd += ["--repo", repo]
    cmd += ["--json", fields]
    rc, out, err = run_cmd(cmd)
    if rc != 0:
        return {"ok": False, "provider": "github", "error": err.strip() or out.strip() or f"gh exited {rc}"}
    try:
        data = json.loads(out)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "provider": "github", "error": f"invalid gh JSON: {exc}", "raw": out[:1000]}
    return {
        "ok": True,
        "provider": "github",
        "url": data.get("url"),
        "number": data.get("number"),
        "title": data.get("title"),
        "baseSha": data.get("baseRefOid"),
        "headSha": data.get("headRefOid"),
        "state": data.get("state"),
        "isDraft": data.get("isDraft"),
        "ciStatus": compute_ci_status(data.get("statusCheckRollup")),
    }


def gitlab_info(pr: str):
    rc, out, err = run_cmd(["glab", "mr", "view", pr, "--output", "json"])
    if rc != 0:
        return {"ok": False, "provider": "gitlab", "error": err.strip() or out.strip() or f"glab exited {rc}"}
    try:
        data = json.loads(out)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "provider": "gitlab", "error": f"invalid glab JSON: {exc}", "raw": out[:1000]}
    pipeline = data.get("pipeline") or data.get("head_pipeline") or {}
    ci = "none"
    if isinstance(pipeline, dict) and pipeline.get("status"):
        st = str(pipeline.get("status")).upper()
        ci = "passing" if st == "SUCCESS" else ("failing" if st in {"FAILED", "CANCELED"} else "pending")
    return {
        "ok": True,
        "provider": "gitlab",
        "url": data.get("web_url") or data.get("webUrl"),
        "number": data.get("iid") or data.get("id"),
        "title": data.get("title"),
        "baseSha": data.get("target_branch") and data.get("diff_refs", {}).get("base_sha") if isinstance(data.get("diff_refs"), dict) else data.get("base_sha"),
        "headSha": data.get("sha") or data.get("diff_head_sha"),
        "state": data.get("state"),
        "ciStatus": ci,
    }


def provider_info(provider: str, pr: str, repo: str | None):
    if provider == "gitlab":
        return gitlab_info(pr)
    return github_info(pr, repo)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("info", "diff", "status", "post"))
    parser.add_argument("--pr", default=os.environ.get("PR_URL") or os.environ.get("PR_NUMBER"), help="PR number or URL")
    parser.add_argument("--repo", default=None, help="Repository (GitHub owner/repo)")
    parser.add_argument("--provider", choices=("auto", "github", "gitlab"), default="auto")
    parser.add_argument("--out", default=None, help="For diff: write diff to this file")
    parser.add_argument("--body-file", default=None, help="For post: review/comment body file (use '-' for stdin)")
    parser.add_argument("--event", choices=("comment", "approve", "request-changes"), default="comment")
    args = parser.parse_args()

    if not args.pr:
        print(json.dumps({"ok": False, "error": "no PR specified (use --pr or set PR_URL/PR_NUMBER)"}, indent=2))
        return 2
    provider = detect_provider(args.pr, args.provider)

    if args.action in ("info", "status"):
        res = provider_info(provider, args.pr, args.repo)
        if args.action == "status" and res.get("ok"):
            res = {"ok": True, "provider": provider, "url": res.get("url"), "headSha": res.get("headSha"), "ciStatus": res.get("ciStatus")}
        print(json.dumps(res, indent=2))
        return 0 if res.get("ok") else 3

    if args.action == "diff":
        if provider == "gitlab":
            cmd = ["glab", "mr", "diff", args.pr]
        else:
            cmd = ["gh", "pr", "diff", args.pr]
            if args.repo:
                cmd += ["--repo", args.repo]
        rc, out, err = run_cmd(cmd)
        if rc != 0:
            print(json.dumps({"ok": False, "provider": provider, "error": err.strip() or out.strip() or f"diff failed ({rc})"}, indent=2))
            return 3
        if args.out:
            pathlib.Path(args.out).write_text(out)
            print(json.dumps({"ok": True, "provider": provider, "diffFile": args.out, "bytes": len(out)}, indent=2))
        else:
            print(out)
        return 0

    # post
    if not args.body_file:
        print(json.dumps({"posted": False, "error": "--body-file is required for post"}, indent=2))
        return 2
    if args.body_file == "-":
        body = sys.stdin.read()
        body_arg = ["--body-file", "-"]
    else:
        p = pathlib.Path(args.body_file)
        if not p.is_file():
            print(json.dumps({"posted": False, "error": f"body file not found: {p}"}, indent=2))
            return 2
        body = p.read_text()
        body_arg = ["--body-file", "-"]

    if provider == "gitlab":
        if args.event == "approve":
            cmd = ["glab", "mr", "approve", args.pr]
            rc, out, err = run_cmd(cmd)
            if rc == 0 and body.strip():
                run_cmd(["glab", "mr", "note", args.pr, "-m", body])
        else:
            prefix = "Changes requested:\n\n" if args.event == "request-changes" else ""
            cmd = ["glab", "mr", "note", args.pr, "-m", prefix + body]
            rc, out, err = run_cmd(cmd)
    else:
        if args.event == "comment":
            cmd = ["gh", "pr", "comment", args.pr]
        elif args.event == "approve":
            cmd = ["gh", "pr", "review", args.pr, "--approve"]
        else:
            cmd = ["gh", "pr", "review", args.pr, "--request-changes"]
        if args.repo:
            cmd += ["--repo", args.repo]
        cmd += body_arg
        rc, out, err = run_cmd(cmd, input_text=body)

    if rc != 0:
        print(
            json.dumps(
                {
                    "posted": False,
                    "provider": provider,
                    "event": args.event,
                    "error": err.strip() or out.strip() or f"{'gh' if provider == 'github' else 'glab'} exited {rc}",
                },
                indent=2,
            )
        )
        return 3
    url = None
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("http"):
            url = line
            break
    print(
        json.dumps(
            {
                "posted": True,
                "provider": provider,
                "event": args.event,
                "url": url,
                "stdout": out.strip()[:1000],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
