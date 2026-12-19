"""Paper figures from a run log (vector PDF). Regenerate whenever the data changes:

    uv run python -m bench.analysis.figures RUN.jsonl --questions QUESTIONS.yaml --out paper/figs --tag exploratory

Writes <tag>-accuracy.pdf (accuracy by tier and arm), <tag>-error.pdf (median relative error
by tier, log scale) and <tag>-latency.pdf (time per question by arm).

Colors: the dataviz skill's validated categorical slots 1-6 in fixed order (one per arm, never
re-ordered by rank). Three of them sit below 3:1 contrast on white, so every mark also carries a
hatch pattern, a dark outline and a direct value label; the figures read in grayscale too.
"""
from __future__ import annotations

import argparse
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .analyze import ARM_NAME, TIERS, load  # noqa: E402

COLOR = {"A": "#2a78d6", "B": "#eb6834", "C": "#1baf7a", "D": "#eda100", "P": "#e87ba4", "Q": "#008300"}
HATCH = {"A": "", "B": "////", "C": "....", "D": "xxx", "P": "\\\\\\\\", "Q": "++"}
INK, MUTED = "#222222", "#6b6b6b"
TIER_LABEL = {"state": "EOS\nstates", "offgrid": "Off-grid\nstates", "mixture": "Mixtures\n(measured)",
              "calc": "Calcu-\nlations", "chain": "Process\nchains", "longtail": "Long-tail\nconstants",
              "contested": "Contested\nconstants", "trap": "Traps\n", "textbook": "Textbook\nPDF",
              "tq_property": "ThermoQA\nproperties", "tq_component": "ThermoQA\ncomponents",
              "tq_cycle": "ThermoQA\ncycles"}

plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "hatch.linewidth": 0.6})


def _done(rows):
    return [r for r in rows if not r.get("error")]


def _arms(rows):
    return [a for a in "ABCDPQ" if any(r["arm"] == a for r in rows)]


def _tiers(rows):
    return [t for t in TIERS if any(r["tier"] == t for r in rows)]


def accuracy(rows, out: Path) -> None:
    rows = _done(rows)
    arms, tiers = _arms(rows), _tiers(rows)
    fig, ax = plt.subplots(figsize=(6.5, 2.6))
    w = 0.8 / len(arms)
    for i, a in enumerate(arms):
        for j, t in enumerate(tiers):
            rs = [r for r in rows if r["arm"] == a and r["tier"] == t]
            if not rs:
                continue
            v = 100 * sum(r["grade"]["correct"] for r in rs) / len(rs)
            x = j + (i - (len(arms) - 1) / 2) * w
            ax.bar(x, v, w * 0.92, color=COLOR[a], hatch=HATCH[a], edgecolor=INK, linewidth=0.4,
                   label=f"{a} {ARM_NAME[a]}" if j == 0 else None)
            if v < 99.5:                                   # selective labels: only bars short of 100%
                ax.text(x, v + 1.5, f"{v:.0f}", ha="center", va="bottom", fontsize=5.5, color=INK)
    ax.set_xticks(range(len(tiers)), [f"{TIER_LABEL.get(t, t)}\n(n={len({r['qid'] for r in rows if r['tier'] == t})})"
                                      for t in tiers], fontsize=7)
    ax.set_ylabel("Correct (%)")
    ax.set_ylim(0, 112)
    ax.text(1.0, -0.52, "Unlabelled bars are 100%.", transform=ax.transAxes, ha="right", fontsize=6, color=MUTED)
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.5)
    ax.set_axisbelow(True)
    ax.legend(ncol=len(arms), frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.18), fontsize=7)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def error(rows, out: Path) -> None:
    rows = [r for r in _done(rows) if "rel_error" in r["grade"]]
    arms, tiers = _arms(rows), _tiers(rows)
    markers = {"A": "o", "B": "s", "C": "D", "D": "^", "P": "v", "Q": "P"}
    fig, ax = plt.subplots(figsize=(6.5, 2.4))
    for i, a in enumerate(arms):
        xs, ys = [], []
        for j, t in enumerate(tiers):
            e = [r["grade"]["rel_error"] for r in rows if r["arm"] == a and r["tier"] == t]
            if e:
                xs.append(j + (i - (len(arms) - 1) / 2) * 0.14)
                ys.append(max(100 * statistics.median(e), 1e-4))     # floor so exact answers show on a log axis
        ax.scatter(xs, ys, s=22, marker=markers[a], color=COLOR[a], edgecolor=INK, linewidth=0.5,
                   label=f"{a} {ARM_NAME[a]}", zorder=3)
    ax.set_yscale("log")
    ax.set_xticks(range(len(tiers)), [TIER_LABEL.get(t, t).replace("-\n", "").replace("\n", " ") for t in tiers], fontsize=7,
                  rotation=35, ha="right")
    ax.set_ylabel("Median relative error (%)")
    ax.yaxis.grid(True, which="major", color="#e6e6e6", linewidth=0.5)
    ax.set_axisbelow(True)
    ax.legend(ncol=len(arms), frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.2), fontsize=7)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def latency(rows, out: Path) -> None:
    rows = _done(rows)
    arms = _arms(rows)
    data = [[r["latency_s"] for r in rows if r["arm"] == a] for a in arms]
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    bp = ax.boxplot(data, widths=0.55, patch_artist=True, showfliers=False,
                    medianprops={"color": INK, "linewidth": 1.2}, whiskerprops={"color": MUTED},
                    capprops={"color": MUTED})
    for patch, a in zip(bp["boxes"], arms):
        patch.set(facecolor=COLOR[a], hatch=HATCH[a], edgecolor=INK, linewidth=0.5)
    for i, (a, d) in enumerate(zip(arms, data), 1):
        if d:
            m = statistics.median(d)
            ax.text(i + 0.33, m, f"{m:.0f} s", va="center", fontsize=6, color=INK)
    ax.set_xticks(range(1, len(arms) + 1), [f"{a}\n{ARM_NAME[a]}" for a in arms], fontsize=7)
    ax.set_ylabel("Time per question (s)")
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.5)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("logs", nargs="+")
    p.add_argument("--questions", required=True)
    p.add_argument("--out", default="paper/figs")
    p.add_argument("--tag", default="results")
    a = p.parse_args()
    rows = [r for log in a.logs for r in load(log, a.questions)]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    accuracy(rows, out / f"{a.tag}-accuracy.pdf")
    error(rows, out / f"{a.tag}-error.pdf")
    latency(rows, out / f"{a.tag}-latency.pdf")
    print(f"wrote {a.tag}-accuracy.pdf, {a.tag}-error.pdf, {a.tag}-latency.pdf to {out}")


if __name__ == "__main__":
    main()
