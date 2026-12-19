"""Paired statistics from docs/ANALYSIS_PLAN.md: McNemar's exact test and paired bootstrap CIs.

Arms are compared on the same questions. Runs that failed for infrastructure reasons are
excluded, and a question counts only if both arms have a completed run for it. With repeats,
a question's score for an arm is its mean over repeats (McNemar uses repeat 0 only).
"""
from __future__ import annotations

import random
import statistics
from collections import defaultdict
from typing import Any

from scipy.stats import binomtest

SEED = 20261117
N_BOOT = 10_000


def _by_question(rows: list[dict], arm: str, model: str | None = None) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r["arm"] == arm and not r.get("error") and (model is None or r["model"] == model):
            out[r["qid"]].append(r)
    return out


def _ci(samples: list[float]) -> tuple[float, float]:
    s = sorted(samples)
    return s[int(0.025 * len(s))], s[int(0.975 * len(s)) - 1]


def paired(rows: list[dict], arm_x: str, arm_y: str, model: str | None = None) -> dict[str, Any]:
    """Arm X vs arm Y on the questions both completed: accuracy difference (X - Y) with a paired
    bootstrap 95% CI, McNemar's exact p on repeat-0 discordant pairs, and the difference in median
    relative error over questions both answered numerically."""
    X, Y = _by_question(rows, arm_x, model), _by_question(rows, arm_y, model)
    qs = sorted(set(X) & set(Y))
    if not qs:
        return {"n": 0}
    acc = lambda rs: sum(r["grade"]["correct"] for r in rs) / len(rs)  # noqa: E731
    dx = {q: acc(X[q]) - acc(Y[q]) for q in qs}
    first = lambda rs: min(rs, key=lambda r: r.get("repeat", 0))  # noqa: E731
    b = sum(first(X[q])["grade"]["correct"] and not first(Y[q])["grade"]["correct"] for q in qs)
    c = sum(first(Y[q])["grade"]["correct"] and not first(X[q])["grade"]["correct"] for q in qs)
    p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    rng = random.Random(SEED)
    boots = [statistics.fmean(dx[rng.choice(qs)] for _ in qs) for _ in range(N_BOOT)]
    out = {"n": len(qs), "acc_x": statistics.fmean(acc(X[q]) for q in qs),
           "acc_y": statistics.fmean(acc(Y[q]) for q in qs), "diff": statistics.fmean(dx.values()),
           "diff_ci95": _ci(boots), "x_only_correct": b, "y_only_correct": c, "mcnemar_p": p}
    err = lambda rs: statistics.median(r["grade"]["rel_error"] for r in rs if "rel_error" in r["grade"])  # noqa: E731
    eq = [q for q in qs if any("rel_error" in r["grade"] for r in X[q]) and any("rel_error" in r["grade"] for r in Y[q])]
    if len(eq) >= 5:
        ex, ey = {q: err(X[q]) for q in eq}, {q: err(Y[q]) for q in eq}
        rng = random.Random(SEED)
        mb = []
        for _ in range(N_BOOT):
            s = [rng.choice(eq) for _ in eq]
            mb.append(statistics.median(ex[q] for q in s) - statistics.median(ey[q] for q in s))
        out.update(n_err=len(eq), median_err_x=statistics.median(ex.values()),
                   median_err_y=statistics.median(ey.values()),
                   median_err_diff=statistics.median(ex.values()) - statistics.median(ey.values()),
                   median_err_diff_ci95=_ci(mb))
    return out


def median_ci(values: list[float]) -> tuple[float, tuple[float, float]] | None:
    """Median with a bootstrap 95% CI (cost, latency)."""
    if not values:
        return None
    rng = random.Random(SEED)
    boots = [statistics.median(rng.choice(values) for _ in values) for _ in range(N_BOOT)]
    return statistics.median(values), _ci(boots)


def per_arm(rows: list[dict], arm: str, key: str) -> list[float]:
    """Per-run values of 'latency_s' or 'cost_usd' for completed runs of an arm."""
    return [float(r[key]) for r in rows if r["arm"] == arm and not r.get("error") and r.get(key) is not None]
