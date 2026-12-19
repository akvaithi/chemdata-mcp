"""Estimate the list-price cost of an API run before making it. Makes no API calls.

Per-arm token and search profiles are the means measured in the paid seed run (2026-11-15,
Opus 5.5, 115 completed runs), scaled by HARD for the harder sets (the subscription runs on
hard_v2 used roughly twice the searches and output of the seed set). PDF arms add the attached
PDF once per question (~2,500 tokens/page, 5 pages). Prompt caching is ignored, so multi-turn
arms are over-estimated.

    uv run python -m bench.harness.estimate --questions bench/questions/final_v1.yaml --split core \
        --arms A,B,C,D --models claude-opus-5-5,claude-haiku-5-5
"""
from __future__ import annotations

import argparse

import yaml

from .runner import PRICES, WEB_SEARCH_USD_PER_1K

# arm: (input tokens, output tokens, web searches) per question, seed-run means
SEED = {"A": (223, 754, 0.0), "B": (37703, 1398, 1.66), "C": (8414, 534, 0.0), "D": (20737, 487, 0.0)}
HARD = 2.5
PDF_TOKENS = 5 * 2500


def per_question(arm: str, model: str) -> float:
    base = {"P": "A", "Q": "C"}.get(arm, arm)
    tin, tout, ws = SEED[base]
    tin, tout, ws = tin * HARD, tout * HARD, ws * HARD
    if arm in ("P", "Q"):
        tin += PDF_TOKENS * (1 if arm == "P" else 2)       # Q re-sends it on the tool turn
    cin, cout, _, _ = PRICES[model]
    return tin * cin / 1e6 + tout * cout / 1e6 + ws * WEB_SEARCH_USD_PER_1K / 1000


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--questions", default="bench/questions/final_v1.yaml")
    p.add_argument("--split", default="core")
    p.add_argument("--arms", default="A,B,C,D")
    p.add_argument("--models", default="claude-opus-5-5,claude-haiku-5-5")
    a = p.parse_args()
    qs = yaml.safe_load(open(a.questions))["questions"]
    if a.split != "all":
        qs = [q for q in qs if q.get("split") == a.split]
    arms = a.arms.split(",")
    total = 0.0
    for m in a.models.split(","):
        sub = 0.0
        for arm in arms:
            n = sum(1 for q in qs if (arm not in ("P", "Q") or q.get("attach_pdf")))
            c = n * per_question(arm, m)
            sub += c
            print(f"  {m:18} {arm}  {n:4} q  ${c:7.2f}")
        print(f"{m}: ${sub:.2f}")
        total += sub
    print(f"TOTAL (list price, caching ignored): ${total:.2f}")


if __name__ == "__main__":
    main()
