"""Measured liquid-mixture data (NIST TRC ThermoML) with interpolation, plus validated estimates.

1. Measured tables (data/mixtures_measured.json, built by scripts/build_measured_mixtures.py)
   for binaries no reference model covers: water with ethanol, glycols and glycerol. A query
   inside the measured (x, T) region is interpolated linearly in (x, 1000/T) on ln(property);
   outside it, nothing is returned (no extrapolation from tables).

2. Estimates for aqueous mixtures when no measurement covers the state, using only rules
   whose error was measured on held-out data (none of it in the benchmark):
     viscosity, water + diol (glycols): Arrhenius mixing on mass fraction,
         median error 2-16%, 90th percentile <= 24% (Hoga 2018; Bernal-Garcia 2008;
         Begum 2011; Sun 2004 propylene glycol);
     thermal conductivity, water + any alcohol: Filippov, mass fraction,
         median error 7%, 90th percentile 11% (Sun 2004, propylene glycol + water);
     viscosity, water + mono-alcohol or triol: no rule tested within 40% (ethanol + water
         median 45%, glycerol + water 46-283%), so no estimate is given.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from ..provenance import Value, no_data, sig

DATA = Path(__file__).resolve().parents[1] / "data" / "mixtures_measured.json"
WATER = "7732-18-5"


@lru_cache(maxsize=1)
def _tables() -> dict[tuple[str, str, str], dict]:
    if not DATA.exists():
        return {}
    doc = json.loads(DATA.read_text())
    return {(t["cas"][0], t["cas"][1], t["property"]): t for t in doc["tables"]}


@lru_cache(maxsize=64)
def _interpolator(a: str, b: str, prop: str):
    from scipy.interpolate import LinearNDInterpolator
    t = _tables()[(a, b, prop)]
    acc: dict[tuple[float, float], list[float]] = {}
    for x, T, v in t["points"]:
        if v and v > 0:
            acc.setdefault((round(x, 4), round(1000 / T, 5)), []).append(math.log(v))
    pts = list(acc)
    vals = [sum(v) / len(v) for v in acc.values()]                 # merge repeats across papers
    return LinearNDInterpolator(pts, vals), t


def measured(cas: list[str], zs: list[float], T: float, prop: str) -> dict[str, Any] | None:
    """Interpolated measurement for a binary at (x, T), or None if not covered."""
    if len(cas) != 2:
        return None
    (a, xa), (b, _) = sorted(zip(cas, zs))
    if (a, b, prop) not in _tables():
        return None
    f, t = _interpolator(a, b, prop)
    v = float(f(round(xa, 4), round(1000 / T, 5)))     # same rounding as the table, so edges count
    if math.isnan(v):
        xs = [p[0] for p in t["points"]]
        Ts = [p[1] for p in t["points"]]
        return {"outside": {"x_range": [min(xs), max(xs)], "T_range_K": [min(Ts), max(Ts)],
                            "for_component": t["names"][0]}}
    near = sorted(t["points"], key=lambda p: abs(p[0] - xa) / 0.05 + abs(p[1] - T) / 5)[:3]
    val = Value(prop, sig(math.exp(v)), t["units"], "measured:ThermoML",
                "; ".join(s["citation"] for s in t["sources"]),
                conditions={"T_K": T, f"x_{t['names'][0]}": xa},
                valid_range={"x_range": [min(p[0] for p in t["points"]), max(p[0] for p in t["points"])],
                             "T_range_K": [min(p[1] for p in t["points"]), max(p[1] for p in t["points"])]},
                notes=[f"Interpolated linearly in (x, 1000/T) on ln({prop}) among {len(t['points'])} measured "
                       f"points (NIST TRC ThermoML). Nearest measurements (x, T, value): {near}."])
    return val.to_dict()


def _hydroxyls(cas: str) -> int | None:
    try:
        from chemicals.identifiers import search_chemical
        smi = search_chemical(cas).smiles or ""
    except Exception:
        return None
    return oh_count(smi)


def oh_count(smiles: str) -> int:
    """Hydroxyl groups in a SMILES string: an O at the start followed by an atom or branch, or an
    O that ends the string or a branch (OCCO -> 2, OCC(O)CO -> 3, CCO -> 1, ether OCCOCCO -> 2)."""
    import re
    return len(re.findall(r"^O(?=[A-Z(])|(?<=[A-Za-z)\](])O(?=\)|$)", smiles))


def estimate(cas: list[str], zs: list[float], mws: list[float], prop: str,
             pure_values: list[float]) -> dict[str, Any] | None:
    """Validated estimate for an aqueous associating binary, a no_data, or None (not this case)."""
    if len(cas) != 2 or WATER not in cas:
        return None
    other = cas[1 - cas.index(WATER)]
    oh = _hydroxyls(other)
    if not oh:
        return None
    w = [z * m for z, m in zip(zs, mws)]
    w = [x / sum(w) for x in w]
    a, b = pure_values
    if prop == "viscosity":
        if oh != 2:
            return no_data("viscosity", "no reliable predictive mixing rule for water with a mono-alcohol or triol "
                                        "(tested: ethanol + water median error 45%, glycerol + water 46-283%); "
                                        "no measured data covers this state")
        v = math.exp(w[0] * math.log(a) + w[1] * math.log(b))
        note = ("Arrhenius mixing on mass fraction. Tested on held-out water + glycol data (Hoga 2018, "
                "Bernal-Garcia 2008, Begum 2011, Sun 2004): median error 2-16%, 90th percentile <= 24%.")
        unc = {"kind": "validated_rule_error", "median_rel": 0.10, "p90_rel": 0.24}
    elif prop == "thermal_conductivity":
        i = 0 if a <= b else 1
        k1, k2, w1 = (a, b, w[0]) if i == 0 else (b, a, w[1])
        v = w1 * k1 + (1 - w1) * k2 - 0.72 * w1 * (1 - w1) * (k2 - k1)
        note = ("Filippov rule on mass fraction. Tested on held-out propylene glycol + water data (Sun 2004): "
                "median error 7%, 90th percentile 11%.")
        unc = {"kind": "validated_rule_error", "median_rel": 0.07, "p90_rel": 0.11}
    else:
        return None
    return Value(prop, sig(v), "Pa*s" if prop == "viscosity" else "W/(m*K)", "estimate:validated-mixing-rule",
                 "pure-component correlations via thermo (Bell et al.)", status="estimated",
                 uncertainty=unc, notes=[note]).to_dict()
