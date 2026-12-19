"""Lock the final question set: bench/questions/final_v1.yaml + final_v1.manifest.json.

Draws a fixed, stratified sample from every question set, then freezes it: the manifest holds a
SHA-256 of each question and of the whole set, and tests/test_final_set.py fails if the YAML
drifts from the manifest. The paper's numbers are tied to the set hash.

Composition (decided 2026-11-17, before any final run):
  hard_v1     state 12, calc 6, contested 4, longtail 4 (of 14), trap 4 (of 8)
  hard_v2     offgrid 10, chain 8, measured mixtures 22, trap 4 (of 8)
  mixtures_v1 40 of 137, stratified by paper and property kind, skipping hard_v2 duplicates
  textbook_v1 all 20
  thermoqa_v1 60 of 278, 20 per tier
Saturated material (seed_v0, most long-tail constants and traps) is left out because every arm
already scores 100% on it; a few stay as checks.

split: "core" marks 30 questions for the paid API run (every tier represented); the rest is
"extended", run on the subscription and the open model only.

    uv run python bench/questions/build_final.py
"""
from __future__ import annotations

import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).parent
OUT = HERE / "final_v1.yaml"
MANIFEST = HERE / "final_v1.manifest.json"
SEED = 20261117


def load(name: str) -> list[dict]:
    return yaml.safe_load((HERE / f"{name}.yaml").read_text())["questions"]


def take(qs: list[dict], n: int, rng: random.Random) -> list[dict]:
    return qs if len(qs) <= n else rng.sample(qs, n)


def stratified(qs: list[dict], key, n: int, rng: random.Random) -> list[dict]:
    groups = defaultdict(list)
    for q in qs:
        groups[key(q)].append(q)
    keys = sorted(groups)
    out: list[dict] = []
    i = 0
    pools = {k: rng.sample(v, len(v)) for k, v in groups.items()}
    while len(out) < n and any(pools.values()):
        k = keys[i % len(keys)]
        if pools[k]:
            out.append(pools[k].pop())
        i += 1
    return out


def qhash(q: dict) -> str:
    return hashlib.sha256(json.dumps(q, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def build() -> list[dict]:
    rng = random.Random(SEED)
    final: list[dict] = []

    def add(qs, src):
        for q in qs:
            final.append({**q, "source_set": src})

    h1 = load("hard_v1")
    by = defaultdict(list)
    for q in h1:
        by[q["tier"]].append(q)
    add(by["state"] + by["calc"] + by["contested"], "hard_v1")
    add(take(by["longtail"], 4, rng) + take(by["trap"], 4, rng), "hard_v1")

    h2 = load("hard_v2")
    by2 = defaultdict(list)
    for q in h2:
        by2[q["tier"]].append(q)
    add(by2["offgrid"] + by2["chain"] + by2["mixture"], "hard_v2")
    add(take(by2["trap"], 4, rng), "hard_v2")

    seen = {q["question"] for q in final}
    mx = [q for q in load("mixtures_v1") if q["question"] not in seen]
    add(stratified(mx, lambda q: (q["truth_source"].split(",")[0], q["kind"]), 40, rng), "mixtures_v1")

    add(load("textbook_v1"), "textbook_v1")

    tq = load("thermoqa_v1")
    tq_pick = []
    for tier in ("tq_property", "tq_component", "tq_cycle"):
        tq_pick += take([q for q in tq if q["tier"] == tier], 20, rng)
    add(tq_pick, "thermoqa_v1")

    # core: 30 for the paid run, spread over tiers
    quota = {"state": 4, "offgrid": 4, "mixture": 8, "chain": 3, "calc": 2, "textbook": 4, "contested": 1,
             "trap": 2, "tq_component": 1, "tq_cycle": 1}
    core_ids: set[str] = set()
    for tier, n in quota.items():
        pool = [q["id"] for q in final if q["tier"] == tier]
        core_ids |= set(rng.sample(sorted(pool), min(n, len(pool))))
    for q in final:
        q["split"] = "core" if q["id"] in core_ids else "extended"
    return final


if __name__ == "__main__":
    qs = build()
    assert len({q["id"] for q in qs}) == len(qs), "duplicate ids"
    OUT.write_text(yaml.safe_dump({"version": 1, "generated_by": "bench/questions/build_final.py", "seed": SEED,
                                   "questions": qs}, sort_keys=False, allow_unicode=True, width=110))
    hashes = {q["id"]: qhash(q) for q in qs}
    set_hash = hashlib.sha256("".join(f"{k}:{v}\n" for k, v in sorted(hashes.items())).encode()).hexdigest()
    MANIFEST.write_text(json.dumps({"set": "final_v1", "seed": SEED, "n": len(qs), "set_sha256": set_hash,
                                    "questions": hashes}, indent=1))
    print(f"wrote {len(qs)} questions; set sha256 {set_hash[:16]}")
    print("by tier:", dict(Counter(q["tier"] for q in qs)))
    print("core:", dict(Counter(q["tier"] for q in qs if q["split"] == "core")),
          sum(q["split"] == "core" for q in qs))
    print("verified:", sum(bool(q.get("verified")) for q in qs), " mcp_overlap false:",
          sum(q.get("mcp_overlap") is False for q in qs))
