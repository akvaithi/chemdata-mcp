"""Generate bench/questions/mixtures_v1.yaml: measured mixture data from NIST TRC ThermoML.

Scales the hand-picked measured-mixture tier of hard_v2 (22 points) to a spread of points
from every data set listed below, chosen deterministically: within each (paper, mixture,
property, phase) group, points are sorted by state and taken at evenly spaced positions,
excluding pure-component endpoints. Every answer is a published measurement.

Tolerance: the larger of the measurement's expanded uncertainty and a floor for what a good
method achieves for that property class (FLOOR), the same for every arm. Nothing here is
computed by the MCP's models, so every question is mcp_overlap: false.

    uv run python bench/questions/build_mixtures_v1.py
"""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

import yaml

from thermoml import cite, records

OUT = Path(__file__).with_name("mixtures_v1.yaml")
PER_GROUP = 3

DOIS = [
    # natural gas, hydrogen blends, CCS streams (densities)
    "10.1021/acs.jced.6b00137", "10.1016/j.jct.2012.12.018", "10.1021/acs.jced.6b00131",
    "10.1021/acs.jced.7b01125", "10.1021/je300590v", "10.1021/acs.jced.7b00213", "10.1016/j.jct.2016.03.035",
    # phase equilibrium: CO2/CH4, refrigerant blends, natural-gas dew points, ethanol/glycol/water
    "10.1016/j.fluid.2020.112762", "10.1021/je034253u", "10.1021/je7002379", "10.1016/j.fluid.2017.01.024",
    "10.1016/j.fluid.2016.02.005", "10.1021/acs.jced.8b00706", "10.1016/j.fluid.2005.11.010",
    "10.1021/je2008704",
    # associating liquids with no reference mixture model (density, viscosity, conductivity)
    "10.1021/je020140j", "10.1021/je025610o",
]
FLOOR = {"density": ("rel", 0.005), "pressure": ("rel", 0.03), "temperature": ("abs", 1.0),
         "fraction": ("abs", 0.02), "viscosity": ("rel", 0.05), "conductivity": ("rel", 0.05)}
NICE = {"1,2-ethanediol": "ethylene glycol", "difluoromethane": "difluoromethane (R-32)",
        "pentafluoroethane": "pentafluoroethane (R-125)", "2,3,3,3-tetrafluoro-1-propene": "R-1234yf",
        "trans-1,3,3,3-tetrafluoropropene": "R-1234ze(E)", "trifluoromethane": "trifluoromethane (R-23)",
        "fluoroethane": "fluoroethane (R-161)"}


def _pct(x: float) -> str:
    return f"{100 * x:.2f}".rstrip("0").rstrip(".")


def composition(r: dict) -> dict[int, float] | None:
    """Mole fractions of every component, or None if the record doesn't pin them all down."""
    comps = r["components"]
    xs = {int(k[1:].split("_")[0]): v for k, v in r["vars"].items() if k.startswith("x")}
    xs = {o: v for o, v in xs.items() if o in comps}
    if len(xs) == len(comps) - 1:
        rest = [o for o in comps if o not in xs][0]
        xs[rest] = round(1 - sum(xs.values()), 6)
    if len(xs) != len(comps) or any(v <= 0 or v >= 1 for v in xs.values()):
        return None
    return xs


def comp_text(r: dict, xs: dict[int, float]) -> str:
    parts = [f"{_pct(xs[o])} mol% {NICE.get(n, n)}" for o, n in r["components"].items()]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def classify(r: dict) -> tuple[str, str, str, float] | None:
    """(kind, question, units, scale) for a record, or None if it isn't a benchmarkable point."""
    p, ph, v = r["property"], r["prop_phase"], r["vars"]
    xs = composition(r)
    if xs is None:
        return None
    c = comp_text(r, xs)
    T = f"{v['T']:g} K" if "T" in v else None
    P_MPa = f"{v['P_kPa'] / 1000:g} MPa" if "P_kPa" in v else None
    P_kPa = f"{v['P_kPa']:g} kPa" if "P_kPa" in v else None
    if p.startswith("Mass density") and T and P_MPa:
        state = {"Gas": "gas mixture", "Liquid": "liquid mixture"}.get(ph, "mixture")
        return "density", f"What is the density of a {state} of {c} at {T} and {P_MPa}?", "kg/m^3", 1
    if p.startswith("Vapor or sublimation pressure") and T and "P_kPa" not in v:
        if ph == "Liquid":
            return "pressure", f"What is the bubble-point pressure of a liquid mixture of {c} at {T}?", "kPa", 1
        if ph == "Gas":
            return "pressure", f"What is the dew-point pressure of a gas mixture of {c} at {T}?", "kPa", 1
    if p.startswith("Boiling temperature") and P_kPa:
        return "temperature", f"What is the bubble-point temperature of a liquid mixture of {c} at {P_kPa}?", "K", 1
    if p.startswith("Mole fraction of") and ph == "Gas":
        who = p.split("Mole fraction of ")[1]
        at = f"at {T}" if T and "P_kPa" not in v else f"at {P_kPa}" if P_kPa else None
        if at:
            return ("fraction", f"A liquid mixture of {c} is at its bubble point {at}. What is the mole fraction "
                                f"of {NICE.get(who, who)} in the equilibrium vapor?", "dimensionless", 1)
    if p.startswith("Viscosity") and T:
        return "viscosity", f"What is the dynamic viscosity of a liquid mixture of {c} at {T} and about 0.1 MPa?", "mPa*s", 1e3
    if p.startswith("Thermal conductivity") and T:
        return "conductivity", (f"What is the thermal conductivity of a liquid mixture of {c} at {T} and about "
                                "0.1 MPa?"), "W/(m*K)", 1
    if p.startswith("Mass density") and T and ph == "Liquid":
        return "density", f"What is the density of a liquid mixture of {c} at {T} and about 0.1 MPa?", "kg/m^3", 1
    return None


def spread(rs: list[dict], k: int) -> list[dict]:
    rs = sorted(rs, key=lambda r: tuple(sorted(r["vars"].items())))
    if len(rs) <= k:
        return rs
    return [rs[round((i + 0.5) * len(rs) / k - 0.5)] for i in range(k)]


def build() -> list[dict]:
    qs = []
    for doi in DOIS:
        groups = defaultdict(list)
        for r in records(doi):
            if len(r["components"]) < 2 or r["value"] is None:
                continue
            c = classify(r)
            if c:
                groups[(tuple(r["components"].values()), r["property"], r["prop_phase"])].append((r, c))
        for _, items in sorted(groups.items()):
            chosen = spread([r for r, _ in items], PER_GROUP)
            for r in chosen:
                kind, text, units, scale = classify(r)
                mode, floor = FLOOR[kind]
                U = (r["uncertainty"] or 0) * scale
                val = float(f"{r['value'] * scale:.6g}")
                tol = ({"tol_rel": round(max(U / abs(val), floor), 4)} if mode == "rel"
                       else {"tol_abs": round(max(U, floor), 4)})
                qs.append({"question": text, "tier": "mixture", "kind": kind,
                           "answer": {"value": val, "units": units}, **tol,
                           "mcp_overlap": False, "verified": True,
                           "truth_source": f"measured: {cite(r['citation'])}, via NIST TRC ThermoML"
                                           + (f"; expanded uncertainty {U:g} {units}" if U else ""),
                           "verification": f"published measurement; state {r['vars']}"})
    seen, out = set(), []
    for q in qs:
        if q["question"] not in seen:
            seen.add(q["question"])
            out.append(q)
    for i, q in enumerate(out, 1):
        q["id"] = f"MX-{i:03d}"
    return [{"id": q.pop("id"), **q} for q in out]


if __name__ == "__main__":
    qs = build()
    doc = {"version": 1, "generated_by": "bench/questions/build_mixtures_v1.py",
           "source": "NIST TRC ThermoML archive (trc.nist.gov/ThermoML); each truth_source cites the paper",
           "questions": qs}
    OUT.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110))
    print(f"wrote {len(qs)} questions to {OUT}")
    print(Counter(q["kind"] for q in qs))
    print(Counter(q["truth_source"].split(",")[0].replace("measured: ", "") for q in qs))
