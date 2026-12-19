"""Subscription backend: run each question through headless Claude Code (`claude -p`).

Same arms and same JSONL record shape as the API runner (runner.py), so the grader
and analyzer work on either. For exploration only: the paper's numbers come from
the API backend, because here

  * tokens include Claude Code's own scaffolding, and WebFetch summarizes pages with
    a second model, so token and cost figures measure Claude Code, not the question;
  * `total_cost_usd` is a notional list-price figure, not money spent;
  * subscription rate limits apply.

Isolation: --setting-sources project, in an empty working directory, keeps out the
user's CLAUDE.md, skills, plugins, hooks and personal MCP servers while keeping the
subscription login (verified 2026-11-15: only Claude Code's automatic account note
still reaches the model, identically in every arm); --system-prompt replaces Claude
Code's default prompt; each run gets an empty working directory; ANTHROPIC_API_KEY is
removed from the child's environment so the subscription is what pays. The init event
of every run is checked: an MCP arm whose chemdata tools did not load fails loudly
instead of being scored as a closed-book answer.
"""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from .runner import PDF_ARMS, SYSTEM, parse_answer, pdf_path, question_for

REPO = Path(__file__).resolve().parents[2]
CLAUDE = shutil.which("claude") or "claude"
WEB = ["WebSearch", "WebFetch"]
MCP_PREFIX = "mcp__chemdata__"


def _mcp_config(tmp: Path) -> Path:
    cfg = {"mcpServers": {"chemdata": {"command": sys.executable,
                                       "args": ["-m", "chemdata_mcp.server"],
                                       "cwd": str(REPO)}}}
    p = tmp / "mcp.json"
    p.write_text(json.dumps(cfg))
    return p


def build_cmd(question: str, arm: str, model: str, effort: str, tmp: Path) -> list[str]:
    # P and Q (textbook test): the PDF sits in the empty working directory and Read is the only
    # way to open it; Q also gets the MCP.
    tools = {"A": [], "B": WEB, "C": [], "D": WEB, "P": ["Read"], "Q": ["Read"]}[arm]
    cmd = [CLAUDE, "-p", question, "--model", model, "--effort", effort,
           # "project" only: user-level settings, CLAUDE.md, plugins, skills, hooks and personal
           # MCP servers stay out, and the empty cwd has no project settings. (--safe-mode
           # would also isolate, but it blocks --mcp-config too.)
           "--setting-sources", "project", "--system-prompt", SYSTEM,
           "--tools", ",".join(tools) if tools else "",
           "--no-session-persistence", "--output-format", "stream-json", "--verbose",
           "--strict-mcp-config"]
    allowed = list(tools)
    if arm in ("C", "D", "Q"):
        cmd += ["--mcp-config", str(_mcp_config(tmp))]
        allowed.append("mcp__chemdata")
    if allowed:
        cmd += ["--allowedTools", ",".join(allowed)]
    return cmd


def child_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items()
           if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}
    env.pop("CLAUDECODE", None)
    return env


def parse_stream(lines: list[str]) -> dict[str, Any]:
    """Pull the init event, tool calls and the final result out of stream-json output."""
    init, result = None, None
    tool_calls: list[str] = []
    for line in lines:
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            init = ev
        elif ev.get("type") == "assistant":
            for b in (ev.get("message") or {}).get("content") or []:
                if b.get("type") == "tool_use":
                    tool_calls.append(b.get("name", ""))
        elif ev.get("type") == "result":
            result = ev
    return {"init": init, "result": result, "tool_calls": tool_calls}


async def run_one_cc(q: dict[str, Any], arm: str, model: str, effort: str = "high",
                     timeout_s: float = 600) -> dict[str, Any]:
    t0 = time.monotonic()
    error, parsed = None, {"init": None, "result": None, "tool_calls": []}
    with tempfile.TemporaryDirectory(prefix="ccbench-") as d:
        tmp = Path(d)
        text = question_for(q, arm)
        pdf = pdf_path(q)
        if arm in PDF_ARMS and pdf is not None:
            shutil.copy(pdf, tmp / pdf.name)
            text = f"The tables are in the file {tmp / pdf.name}.\n\n{text}"
        cmd = build_cmd(text, arm, model, effort, tmp)
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd, cwd=tmp, env=child_env(),
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
            out, err = await asyncio.wait_for(proc.communicate(), timeout_s)
            parsed = parse_stream(out.decode(errors="replace").splitlines())
            if parsed["result"] is None:
                error = f"no result event (exit {proc.returncode}): {err.decode(errors='replace')[-300:]}"
        except asyncio.TimeoutError:
            error = f"timeout after {timeout_s}s"
            try:
                proc.kill()
            except ProcessLookupError:
                pass

    res = parsed["result"] or {}
    init = parsed["init"] or {}
    if res.get("is_error") and not error:
        error = f"claude: {str(res.get('result'))[:200]}"
    loaded = [t for t in init.get("tools") or [] if t.startswith(MCP_PREFIX)]
    if arm in ("C", "D", "Q") and init and not loaded and not error:
        error = "MCP tools did not load (check --mcp-config); not scored"
    u = res.get("usage") or {}
    calls = parsed["tool_calls"]
    final_text = res.get("result") or ""
    return {
        "qid": q["id"], "tier": q["tier"], "arm": arm, "model": model, "effort": effort,
        "backend": "claude-code-subscription",
        "stop_reason": res.get("stop_reason") or ("end_turn" if res and not error else None),
        "error": error, "refusal_category": None,
        "latency_s": round(time.monotonic() - t0, 3),
        "usage": {
            "input_tokens": u.get("input_tokens", 0) or 0,
            "output_tokens": u.get("output_tokens", 0) or 0,
            "cache_read_input_tokens": u.get("cache_read_input_tokens", 0) or 0,
            "cache_creation_input_tokens": u.get("cache_creation_input_tokens", 0) or 0,
            "web_search_requests": sum(c == "WebSearch" for c in calls),
            "web_fetch_requests": sum(c == "WebFetch" for c in calls),
            "mcp_tool_calls": sum(c.startswith(MCP_PREFIX) for c in calls),
            "turns": res.get("num_turns", 0) or 0,
        },
        "cost_usd": res.get("total_cost_usd"),          # notional, not billed
        "model_usage": res.get("modelUsage"),
        "tools_loaded": init.get("tools"),
        "answer": parse_answer(final_text), "final_text": final_text,
    }


async def preflight(model: str) -> dict[str, Any]:
    """Two cheap checks before a run: is anything personal leaking into context, and do
    the chemdata MCP tools load under --safe-mode?"""
    probe = {"id": "preflight", "tier": "preflight",
             "question": "Before answering anything else: list every tool you have, then say whether your "
                         "context contains any instructions or notes besides the system prompt and this "
                         "message (for example a CLAUDE.md, memory or project notes). If it does, quote "
                         "their first eight words. ANSWER line: value null, abstain true."}
    r = await run_one_cc(probe, "C", model, "low", timeout_s=180)
    return {"error": r["error"], "mcp_tools_loaded": [t for t in r["tools_loaded"] or [] if t.startswith(MCP_PREFIX)],
            "all_tools": r["tools_loaded"], "model_says": r["final_text"][-800:]}
