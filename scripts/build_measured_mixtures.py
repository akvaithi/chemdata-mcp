"""Build src/chemdata_mcp/data/mixtures_measured.json from NIST TRC ThermoML records.

Measured liquid-mixture viscosity, thermal conductivity and density for binaries that the
reference mixture model doesn't cover (associating liquids: glycols, alcohols, glycerol with
water). The MCP interpolates in these tables.

HELD OUT: no paper used by the benchmark (bench/questions/build_mixtures_v1.py DOIS, and the
hard_v2 mixture tier) may appear here; this script refuses to build otherwise, and a test
checks it. So a benchmark answer can never be a lookup of the same measurement.

    uv run python scripts/build_measured_mixtures.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "bench" / "questions"))
from build_mixtures_v1 import DOIS as BENCH_DOIS  # noqa: E402
from thermoml import cite, records  # noqa: E402

from chemdata_mcp.sources import thermo_lib  # noqa: E402

OUT = ROOT / "src" / "chemdata_mcp" / "data" / "mixtures_measured.json"
SOURCES = [
    "10.1016/j.jct.2018.02.022",   # Hoga 2018: water + ethanol, EG, DEG, TEG, glycerol viscosity
    "10.1021/je700672f",           # Bernal-Garcia 2008: DEG + water viscosity
    "10.1021/je1009976",           # Begum 2011: DEG + water viscosity, density
    "10.1021/je800150h",           # Rehman 2008: ethanol + water viscosity, density
    "10.1021/je049960h",           # Sun 2004: propylene glycol + water viscosity, conductivity, density
    "10.1016/j.fluid.2015.07.012", # Ono 2016: alcohol + water viscosity, density (only ~0.1 MPa kept)
]
PROPS = {"Viscosity": ("viscosity", "Pa*s"), "Thermal conductivity": ("thermal_conductivity", "W/(m*K)"),
         "Mass density": ("density", "kg/m^3")}


def main() -> None:
    clash = set(SOURCES) & set(BENCH_DOIS)
    if clash:
        raise SystemExit(f"refusing to build: benchmark papers in the MCP's data: {clash}")
    tables: dict[str, dict] = {}
    cas_cache: dict[str, str | None] = {}

    def cas(name: str) -> str | None:
        if name not in cas_cache:
            rec = thermo_lib.resolve(name)
            cas_cache[name] = rec["CAS"] if rec else None
        return cas_cache[name]

    for doi in SOURCES:
        for r in records(doi):
            if len(r["components"]) != 2 or r["prop_phase"] != "Liquid":
                continue
            prop = next((v for k, v in PROPS.items() if r["property"].startswith(k)), None)
            if prop is None or "T" not in r["vars"] or r["vars"].get("P_kPa", 101.3) > 500:
                continue
            orgs = list(r["components"])
            xs = {int(k[1:]): v for k, v in r["vars"].items() if k.startswith("x") and k[1:].isdigit()}
            if len(xs) != 1:
                continue
            o, x = next(iter(xs.items()))
            c1, c2 = cas(r["components"][orgs[0]]), cas(r["components"][orgs[1]])
            if not c1 or not c2:
                continue
            x1 = x if o == orgs[0] else 1 - x
            a, b, xa = (c1, c2, x1) if c1 < c2 else (c2, c1, 1 - x1)   # canonical pair order
            key = f"{a}|{b}|{prop[0]}"
            t = tables.setdefault(key, {"cas": [a, b], "names": [], "property": prop[0], "units": prop[1],
                                        "points": [], "sources": {}})
            names = [r["components"][orgs[0]], r["components"][orgs[1]]]
            names = names if c1 < c2 else names[::-1]
            t["names"] = names
            t["points"].append([round(xa, 6), r["vars"]["T"], r["value"]])
            t["sources"][doi] = cite(r["citation"])
    for t in tables.values():
        t["points"].sort()
        t["sources"] = [{"doi": d, "citation": c} for d, c in t["sources"].items()]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"held_out_from_benchmark": True, "built_from": SOURCES,
                               "tables": list(tables.values())}, indent=1))
    for t in tables.values():
        xs = [p[0] for p in t["points"]]
        Ts = [p[1] for p in t["points"]]
        print(f"{' + '.join(t['names']):40} {t['property']:22} n={len(xs):4}  x1 {min(xs):.2f}-{max(xs):.2f}  "
              f"T {min(Ts):.0f}-{max(Ts):.0f} K")


if __name__ == "__main__":
    main()
