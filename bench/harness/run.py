"""CLI: run a question set across arms and write graded JSONL plus a summary.

    uv run python -m bench.harness.run --questions bench/questions/seed_v0.yaml \
        --arms B,C --model claude-opus-5-5 --limit 5 --dry-run

--dry-run prints the plan and makes no API calls. Without it, every run is a
billed API call: check the plan's run count first.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time
from collections import defaultdict
from pathlib import Path

import yaml

from .grade import grade
from .runner import McpBridge, run_one


def _server_version() -> str:
    """Package version plus git commit (with '-dirty' if the tree has changes), so every record
    says exactly which server answered."""
    import subprocess
    from importlib.metadata import version
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                             cwd=Path(__file__).resolve().parents[2]).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "src"], capture_output=True, text=True,
                               cwd=Path(__file__).resolve().parents[2]).stdout.strip()
    except Exception:
        sha, dirty = "unknown", ""
    return f"{version('chemdata-mcp')}+{sha}{'-dirty' if dirty else ''}"


SERVER_VERSION = _server_version()


def load(path: str) -> list[dict]:
    return yaml.safe_load(Path(path).read_text())["questions"]


def summarize(rows: list[dict]) -> dict:
    by = defaultdict(list)
    for r in rows:
        by[(r["arm"], r["model"])].append(r)
    out = {}
    for (arm, model), rs in sorted(by.items()):
        n = len(rs)
        out[f"{arm}|{model}"] = {
            "n": n,
            "accuracy": round(sum(r["grade"]["correct"] for r in rs) / n, 4),
            "hallucination_rate": round(sum(r["grade"]["hallucinated"] for r in rs) / n, 4),
            "parse_rate": round(sum(r["grade"]["parsed"] for r in rs) / n, 4),
            "mean_input_tokens": round(sum(r["usage"]["input_tokens"] for r in rs) / n),
            "mean_output_tokens": round(sum(r["usage"]["output_tokens"] for r in rs) / n),
            "mean_cost_usd": round(sum(r["cost_usd"] or 0 for r in rs) / n, 5),
            "mean_latency_s": round(sum(r["latency_s"] for r in rs) / n, 2),
            "errors": sum(1 for r in rs if r["error"]),
        }
    return out


async def main_async(a: argparse.Namespace) -> None:
    if a.preflight_only:
        from .cc_runner import preflight
        print(json.dumps(await preflight(a.model.split(",")[0]), indent=2))
        return
    qs = load(a.questions)
    if a.ids:
        keep = set(a.ids.split(","))
        qs = [q for q in qs if q["id"] in keep]
    if a.split:
        qs = [q for q in qs if q.get("split") == a.split]
    qs = qs[: a.limit] if a.limit else qs
    arms = a.arms.split(",")
    models = a.model.split(",")
    # Question-major order, so a run cut short (usage limit) still covers every arm on the questions
    # it reached. PDF arms only apply to questions that come with a PDF.
    jobs = [(q, arm, m, rep) for rep in range(a.repeats) for q in qs for m in models for arm in arms
            if arm not in ("P", "Q") or q.get("attach_pdf")]
    done: set[tuple] = set()
    if a.resume and Path(a.resume).exists():
        for line in Path(a.resume).read_text().splitlines():
            r = json.loads(line)
            if not r.get("error"):
                done.add((r["qid"], r["arm"], r["model"], r.get("repeat", 0)))
        jobs = [j for j in jobs if (j[0]["id"], j[1], j[2], j[3]) not in done]
        print(f"resume: {len(done)} runs already done in {a.resume}")
    label = {"cc": "subscription via claude -p (exploratory: tokens and cost not comparable)",
             "ollama": "local Ollama (free)"}.get(a.backend, "API")
    print(f"[{label}] "
          f"{len(qs)} questions x {len(arms)} arms x {len(models)} models x {a.repeats} repeats "
          f"= {len(jobs)} runs")
    print(f"server {SERVER_VERSION}")
    if a.dry_run:
        for q, arm, m, rep in jobs[:10]:
            print(f"  {q['id']:4} arm={arm} model={m} rep={rep}")
        print("dry run: no API calls made")
        return

    if a.backend == "cc":
        from .cc_runner import preflight, run_one_cc
        pf = await preflight(models[0])
        print("preflight:", json.dumps({k: pf[k] for k in ("error", "mcp_tools_loaded")}))
        if pf["error"] or (any(x in arms for x in ("C", "D", "Q")) and not pf["mcp_tools_loaded"]):
            print("preflight failed; not running. Model said:\n" + pf["model_says"])
            return
        client, bridge = None, None
    elif a.backend == "ollama":
        if any(x not in ("A", "C") for x in arms):
            print("ollama backend runs arms A and C only (no web search, no PDF input)")
            return
        client = None
        bridge = await McpBridge().start() if "C" in arms else None
    else:
        import anthropic
        client = anthropic.AsyncAnthropic()
        bridge = await McpBridge().start() if any(x in arms for x in ("C", "D", "Q")) else None
    sem = asyncio.Semaphore(a.concurrency)
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    suffix = {"cc": "-cc", "ollama": "-ollama"}.get(a.backend, "")
    raw = Path(a.resume) if a.resume else out_dir / f"run-{stamp}{suffix}.jsonl"
    rows: list[dict] = []
    spent = {"usd": 0.0, "skipped": 0, "limit_hit": False}

    async def job(q, arm, m, rep):
        async with sem:
            # Hard spending cap (API backend): stop starting runs once spend comes within the
            # reserve of the cap. Runs already in flight finish, so the reserve covers them.
            if a.backend == "api" and spent["usd"] >= a.max_usd - a.reserve_usd:
                spent["skipped"] += 1
                return
            # Subscription usage limit: once hit, every later run would fail instantly. Stop
            # starting runs; --resume picks up where this left off after the reset.
            if spent["limit_hit"]:
                spent["skipped"] += 1
                return
            if a.backend == "cc":
                rec = await run_one_cc(q, arm, m, a.effort)
            elif a.backend == "ollama":
                from .ollama_runner import run_one_ollama
                rec = await run_one_ollama(q, arm, m, bridge if arm == "C" else None)
            else:
                rec = await run_one(client, q, arm, m, bridge if arm in ("C", "D", "Q") else None, a.effort)
                rec["backend"] = "api"
        rec["repeat"] = rep
        rec["server_version"] = SERVER_VERSION
        rec["grade"] = grade(q, rec)
        rec["mcp_overlap"] = q.get("mcp_overlap")
        err = (rec.get("error") or "").lower()
        if a.backend == "cc" and ("hit your" in err or "usage limit" in err or "limit · resets" in err):
            if not spent["limit_hit"]:
                print(f"usage limit reached: {rec['error'][:120]}. Stopping; resume with --resume {raw}")
            spent["limit_hit"] = True
            return                                   # not recorded: it never ran
        rows.append(rec)
        spent["usd"] += rec.get("cost_usd") or 0.0
        with raw.open("a") as fh:
            fh.write(json.dumps(rec, default=str) + "\n")
        g = rec["grade"]
        print(f"{q['id']:4} {arm} {m:18} {'PASS' if g['correct'] else 'fail'}  "
              f"${rec['cost_usd'] or 0:.4f}  {rec['latency_s']:.1f}s  {g.get('reason', '')}")

    if a.backend == "api" and not a.dry_run and a.max_usd <= 0:
        print("API runs need --max-usd (a hard cap on list-price spend). Nothing run.")
        return
    try:
        await asyncio.gather(*(job(*j) for j in jobs))
    finally:
        if bridge:
            await bridge.close()
    summary = summarize(rows)
    (out_dir / f"summary-{stamp}{suffix}.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    if spent["skipped"]:
        print(f"runs not started (cap or usage limit): {spent['skipped']}")
    if a.backend == "api":
        print(f"spent (list price): ${spent['usd']:.2f} of ${a.max_usd:.2f} cap; runs skipped by the cap: {spent['skipped']}")
    print(f"raw: {raw}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--questions", default="bench/questions/seed_v0.yaml")
    p.add_argument("--arms", default="A,B,C,D")
    p.add_argument("--model", default="claude-opus-5-5", help="comma-separated model ids")
    p.add_argument("--effort", default="high")
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--ids", default="")
    p.add_argument("--split", default="", help="only questions with this split (e.g. core)")
    p.add_argument("--concurrency", type=int, default=4)
    p.add_argument("--out", default="bench/results")
    p.add_argument("--backend", choices=["api", "cc", "ollama"], default="api",
                   help="api: Messages API (billed, the paper's numbers). cc: headless Claude Code on "
                        "your subscription (exploratory). ollama: a local open model on your own GPU, arms A and C "
                        "(free).")
    p.add_argument("--preflight-only", action="store_true",
                   help="cc backend: run only the isolation / MCP-loading check")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--resume", default="", help="append to this JSONL and skip runs already completed in it")
    p.add_argument("--max-usd", type=float, default=0.0,
                   help="API backend: hard cap on list-price spend for this run (required for API runs)")
    p.add_argument("--reserve-usd", type=float, default=1.0,
                   help="stop starting new runs when spend is within this much of --max-usd")
    asyncio.run(main_async(p.parse_args()))


if __name__ == "__main__":
    main()
