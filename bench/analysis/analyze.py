"""Break a run log down by arm x tier, by MCP-source overlap, and per question.

    uv run python -m bench.analysis.analyze bench/results/run-<stamp>.jsonl [--md out.md]
"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path

TIERS = ["lookup", "longtail", "contested", "t_dependent", "state", "offgrid", "mixture", "calc", "chain", "textbook",
         "tq_property", "tq_component", "tq_cycle",
         "trap"]
ARMS = ["A", "B", "C", "D", "P", "Q"]
ARM_NAME = {"A": "no tools", "B": "web", "C": "MCP", "D": "MCP + web", "P": "PDF", "Q": "PDF + MCP"}


def load(path: str, questions: str | None = None) -> list[dict]:
    """Load a run log; with a question file, regrade every record with the current grader."""
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    if questions:
        import yaml
        from bench.harness.grade import grade
        qs = {q["id"]: q for q in yaml.safe_load(Path(questions).read_text())["questions"]}
        for r in rows:
            r["grade"] = grade(qs[r["qid"]], r)
            r["mcp_overlap"] = qs[r["qid"]].get("mcp_overlap")
            r["verified"] = bool(qs[r["qid"]].get("verified"))
    return rows


def done(rs: list[dict]) -> list[dict]:
    """Runs that completed (API errors such as an exhausted balance are not scored)."""
    return [r for r in rs if not r.get("error")]


def _acc(rs: list[dict]) -> str:
    ok = done(rs)
    failed = len(rs) - len(ok)
    if not ok:
        return f"— ({failed} failed)" if failed else "—"
    cell = f"{sum(r['grade']['correct'] for r in ok)}/{len(ok)}"
    return cell + (f" ({failed} failed)" if failed else "")


def paired_section(rows: list[dict], arms: list[str]) -> list[str]:
    """Pre-registered comparisons (docs/ANALYSIS_PLAN.md), per model when there are several."""
    from .stats import median_ci, paired, per_arm
    L = ["\n## Paired comparisons (same questions)\n",
         "Accuracy difference X - Y with a paired bootstrap 95% CI (10,000 resamples of questions) and "
         "McNemar's exact p on the discordant pairs. **Primary** comparisons are pre-registered; the rest "
         "are exploratory and carry no p-value claim.\n",
         "| Model | X vs Y | n | Acc X | Acc Y | Diff (95% CI) | Only X right | Only Y right | McNemar p | "
         "Median err X / Y |", "|---|---|---|---|---|---|---|---|---|---|"]
    pairs = [("C", "B", True), ("C", "A", True), ("D", "B", False), ("D", "C", False), ("B", "A", False),
             ("Q", "P", False), ("C", "P", False)]
    for model in sorted({r["model"] for r in rows}):
        for x, y, primary in pairs:
            if x not in arms or y not in arms:
                continue
            st = paired(rows, x, y, model)
            if not st.get("n"):
                continue
            lo, hi = st["diff_ci95"]
            err = (f"{100 * st['median_err_x']:.3f}% / {100 * st['median_err_y']:.3f}%" if "median_err_x" in st else "—")
            L.append(f"| {model} | {'**' if primary else ''}{x} vs {y}{'**' if primary else ''} | {st['n']} | "
                     f"{100 * st['acc_x']:.1f}% | {100 * st['acc_y']:.1f}% | {100 * st['diff']:+.1f} "
                     f"({100 * lo:+.1f}, {100 * hi:+.1f}) | {st['x_only_correct']} | {st['y_only_correct']} | "
                     f"{st['mcnemar_p']:.3g} | {err} |")
    L += ["\n## Time and cost per run (median, bootstrap 95% CI)\n",
          "| Model | Arm | Median s (95% CI) | Median $ (95% CI) |", "|---|---|---|---|"]
    for model in sorted({r["model"] for r in rows}):
        sub = [r for r in rows if r["model"] == model]
        for a in arms:
            t = median_ci(per_arm(sub, a, "latency_s"))
            c = median_ci(per_arm(sub, a, "cost_usd"))
            if t:
                L.append(f"| {model} | {a} {ARM_NAME[a]} | {t[0]:.1f} ({t[1][0]:.1f}, {t[1][1]:.1f}) | "
                         + (f"{c[0]:.4f} ({c[1][0]:.4f}, {c[1][1]:.4f})" if c else "—") + " |")
    return L


def report(rows: list[dict]) -> str:
    arms = [a for a in ARMS if any(r["arm"] == a for r in rows)]
    by = defaultdict(list)
    for r in rows:
        by[r["arm"]].append(r)
    L = []
    backends = sorted({r.get("backend", "api") for r in rows})
    if "claude-code-subscription" in backends:
        L.append("> **Subscription backend (headless Claude Code).** Accuracy is meaningful; tokens include "
                 "Claude Code's scaffolding and its WebFetch summarizer, and cost is a notional list-price "
                 "figure, not money spent. Use API-backend runs for token and cost claims.\n")
    L.append("## Overall\n")
    L.append("Accuracy counts completed runs only; failed runs (API errors) are shown in brackets. "
             "Token, cost and time means are over completed runs.\n")
    L.append("| Arm | Correct | Wrong value (confident) | Mean input tok | Mean output tok | Mean $ | Total $ | Mean s | Web searches | MCP calls |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for a in arms:
        rs = done(by[a]) or by[a]
        n = len(rs)
        L.append("| {} {} | {} | {} | {:,} | {:,} | {:.4f} | {:.2f} | {:.1f} | {} | {} |".format(
            a, ARM_NAME[a], _acc(by[a]), sum(r["grade"]["hallucinated"] for r in rs),
            round(sum(r["usage"]["input_tokens"] for r in rs) / n),
            round(sum(r["usage"]["output_tokens"] for r in rs) / n),
            sum(r["cost_usd"] or 0 for r in rs) / n, sum(r["cost_usd"] or 0 for r in rs),
            sum(r["latency_s"] for r in rs) / n,
            sum(r["usage"]["web_search_requests"] for r in rs),
            sum(r["usage"]["mcp_tool_calls"] for r in rs)))
    L.append("\n## Correct by tier\n")
    L.append("| Tier | " + " | ".join(f"{a} {ARM_NAME[a]}" for a in arms) + " |")
    L.append("|---|" + "---|" * len(arms))
    for t in [t for t in TIERS if any(r["tier"] == t for r in rows)]:
        L.append(f"| {t} | " + " | ".join(_acc([r for r in by[a] if r["tier"] == t]) for a in arms) + " |")
    # Pass/fail at a tolerance hides how close an answer was: an engineering estimate 0.5% off
    # and a reference-model value 0.005% off both pass. Show the size of the error too.
    if any("rel_error" in r["grade"] for r in rows):
        L.append("\n## Median relative error by tier (answered numeric questions)\n")
        L.append("Median over answered questions, largest error in brackets. Abstentions are excluded.\n")
        L.append("| Tier | " + " | ".join(f"{a} {ARM_NAME[a]}" for a in arms) + " |")
        L.append("|---|" + "---|" * len(arms))
        for t in [t for t in TIERS if any(r["tier"] == t and "rel_error" in r["grade"] for r in rows)]:
            cells = []
            for a in arms:
                e = [r["grade"]["rel_error"] for r in done(by[a]) if r["tier"] == t and "rel_error" in r["grade"]]
                cells.append(f"{100 * statistics.median(e):.3f}% ({100 * max(e):.2f}%)" if e else "—")
            L.append(f"| {t} | " + " | ".join(cells) + " |")
    cont = [r for r in rows if r["tier"] == "contested" and not r.get("error")]
    if cont:
        L.append("\n## Contested questions: did the answer say the sources disagree?\n")
        L.append("| Arm | Inside range | Abstained | Mentioned disagreement |")
        L.append("|---|---|---|---|")
        for a in arms:
            rs = [r for r in cont if r["arm"] == a]
            if rs:
                L.append(f"| {a} {ARM_NAME[a]} | {sum(r['grade']['correct'] for r in rs)}/{len(rs)} | "
                         f"{sum(bool((r.get('answer') or {}).get('abstain')) for r in rs)}/{len(rs)} | "
                         f"{sum(bool(r['grade'].get('flagged_disagreement')) for r in rs)}/{len(rs)} |")
    if any("verified" in r for r in rows):
        L.append("\n## Correct by whether the reference was checked against a primary source\n")
        L.append("| verified | " + " | ".join(f"{a} {ARM_NAME[a]}" for a in arms) + " |")
        L.append("|---|" + "---|" * len(arms))
        for v in (True, False):
            L.append(f"| {v} | " + " | ".join(_acc([r for r in by[a] if r.get("verified") == v]) for a in arms) + " |")
    L.append("\n## Correct by whether the MCP's own sources produce the reference\n")
    L.append("| mcp_overlap | " + " | ".join(f"{a} {ARM_NAME[a]}" for a in arms) + " |")
    L.append("|---|" + "---|" * len(arms))
    for ov in (True, False):
        L.append(f"| {ov} | " + " | ".join(_acc([r for r in by[a] if r.get("mcp_overlap") == ov]) for a in arms) + " |")
    L.extend(paired_section(rows, arms))
    L.append("\n## Per question\n")
    L.append("| Q | Tier | " + " | ".join(arms) + " |")
    L.append("|---|---|" + "---|" * len(arms))
    qids = sorted({r["qid"] for r in rows}, key=lambda q: (q[0] != "L", q[0] != "T", q[0] != "C", q[0] != "G", q))
    cell = {(r["qid"], r["arm"]): r for r in rows}
    for q in qids:
        tier = next(r["tier"] for r in rows if r["qid"] == q)
        cells = []
        for a in arms:
            r = cell.get((q, a))
            if r is None:
                cells.append("")
                continue
            g = r["grade"]
            if r.get("error"):
                cells.append("not run (API error)")
                continue
            mark = "✓" if g["correct"] else ("✗ wrong" if g["hallucinated"] else "✗ " + (g.get("reason") or "")[:24])
            ans = r.get("answer") or {}
            v = ans.get("value")
            cells.append(f"{mark} ({'abstain' if ans.get('abstain') else v} {ans.get('units', '') if not ans.get('abstain') else ''})".strip())
        L.append(f"| {q} | {tier} | " + " | ".join(cells) + " |")
    errs = [r for r in rows if r["error"] or r["stop_reason"] not in ("end_turn",)]
    if errs:
        L.append("\n## Errors / unusual stops\n")
        kinds = defaultdict(list)
        for r in errs:
            msg = r["error"] or f"stop={r['stop_reason']}"
            kinds[msg.split("'message': '")[-1][:90] if "'message'" in msg else msg[:90]].append(f"{r['qid']} {r['arm']}")
        for k, v in kinds.items():
            L.append(f"- {len(v)} runs: {k} ({', '.join(v)})")
    return "\n".join(L)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("log")
    p.add_argument("--questions", default="bench/questions/seed_v0.yaml",
                   help="regrade with the current grader (pass '' to keep stored grades)")
    p.add_argument("--md")
    a = p.parse_args()
    md = report(load(a.log, a.questions or None))
    print(md)
    if a.md:
        Path(a.md).write_text(md + "\n")


if __name__ == "__main__":
    main()
