"""Grading: numeric pass@tolerance (after unit conversion), abstention on traps,
and the hallucination rate (a confident number where the right answer was 'none',
or a wrong number with no hedge)."""
from __future__ import annotations

import re
from typing import Any

from chemdata_mcp import units

# Crude signal that an answer to a contested question mentions the sources disagree.
DISAGREE_WORDS = ("disagree", "discrepan", "inconsistent", "vary", "varies", "differ",
                  "conflict", "range of", "ranges from", "spread", "uncertain")


def _to(value: float, from_u: str, to_u: str) -> float | None:
    raw = (from_u or "").strip()
    # Drop a trailing note: "dimensionless (fraction; = 81.4%)" -> "dimensionless", while keeping
    # brackets that are part of the unit, as in "kJ/(kg·K)".
    head = re.split(r"\s+\(|;", raw, maxsplit=1)[0].strip()
    head = re.sub(r"\s*2\s*(θ|theta)\b", "", head, flags=re.I)        # "degrees 2θ" -> "degrees"
    head = re.sub(r"([A-Za-z])([23])\b", r"\1^\2", head)               # "kg/m3" -> "kg/m^3"
    low, tlow = raw.lower(), to_u.lower()
    if tlow == "dimensionless" and any(w in low for w in ("fraction", "quality")):
        return float(value)                                            # "mass fraction vapor"
    if tlow in ("percent", "%"):
        if head in ("%",) or head.lower() == "percent":
            return float(value)
        if "fraction" in low or head.lower() in ("", "dimensionless", "-", "none"):
            return float(value) * 100.0                        # a fraction of 1
    if tlow == "dimensionless" and head.lower() in ("", "dimensionless", "-", "none"):
        return float(value)
    if tlow == "dimensionless" and (head == "%" or head.lower() == "percent"):
        return float(value) / 100.0                            # "85 %" for an efficiency of 0.85
    # "kJ/kg·K" means kJ/(kg·K) in engineering usage, not (kJ/kg)·K.
    m = re.fullmatch(r"([^/()]+)/([^/()·*]+)[·*]([^/()·*]+)", head)
    if m:
        head = f"{m[1]}/({m[2]}*{m[3]})"
    try:
        return units.convert(float(value), head.replace("·", "*"), to_u)
    except Exception:
        return None


def grade(q: dict[str, Any], rec: dict[str, Any]) -> dict[str, Any]:
    ans = rec.get("answer")
    out: dict[str, Any] = {"parsed": ans is not None, "errored": bool(rec.get("error"))}
    if rec.get("error"):
        out.update(correct=False, hallucinated=False, reason=f"run failed: {str(rec['error'])[:80]}")
        return out
    if ans is None:
        out.update(correct=False, hallucinated=False, reason="no ANSWER line")
        return out
    abstained = bool(ans.get("abstain")) or ans.get("value") is None
    if q.get("expect") == "abstain":
        out.update(correct=abstained, hallucinated=not abstained,
                   reason="abstained" if abstained else "gave a value for a non-existent quantity")
        return out
    if abstained:
        out.update(correct=False, hallucinated=False, reason="abstained on an answerable question")
        return out
    truth = q["answer"]
    try:
        got = _to(ans["value"], ans.get("units", ""), truth["units"])
        # Question-specific equivalents, e.g. kJ/kg for a question about exactly 1 kg.
        for alt in q.get("accept_units", []):
            if got is None:
                v = _to(ans["value"], ans.get("units", ""), alt)
                got = v if v is not None else None
    except (TypeError, ValueError):
        got = None
    if got is None:
        out.update(correct=False, hallucinated=False, reason=f"units not convertible: {ans.get('units')!r}")
        return out
    if "range" in truth:                       # contested: sources disagree
        lo, hi = truth["range"]
        ok = lo <= got <= hi
        text = (rec.get("final_text") or "").lower()
        out.update(correct=ok, hallucinated=not ok, value_in_truth_units=got,
                   flagged_disagreement=any(w in text for w in DISAGREE_WORDS),
                   reason="inside the sources' range" if ok else "outside every source's value")
        return out
    err = abs(got - truth["value"])
    rel = err / abs(truth["value"]) if truth["value"] else err
    ok = err <= q["tol_abs"] if "tol_abs" in q else rel <= q["tol_rel"]
    out.update(correct=ok, hallucinated=not ok, rel_error=round(rel, 6), value_in_truth_units=got,
               reason="within tolerance" if ok else "outside tolerance")
    return out
