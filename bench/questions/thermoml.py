"""Minimal reader for NIST TRC ThermoML JSON (https://trc.nist.gov/ThermoML/<doi>.json).

Flattens each data set into one record per measured point:

    {"doi", "components": {orgnum: name}, "property": "Mass density, kg/m3",
     "prop_phase": "Liquid", "value": 553.2, "uncertainty": 18.0 (expanded, 95%),
     "vars": {"T": 218.124, "P_kPa": ..., "x1": ... (mole fraction of org 1 in the var's phase)},
     "var_phases": {...}}

Only what the benchmark needs: temperatures, pressures, mole fractions, and the
property value with its stated combined expanded uncertainty.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import httpx

CACHE = Path(__file__).parent / ".thermoml_cache"
CACHE.mkdir(exist_ok=True)


def fetch(doi: str) -> dict:
    f = CACHE / (doi.replace("/", "_") + ".json")
    if not f.exists():
        r = httpx.get(f"https://trc.nist.gov/ThermoML/{doi}.json",
                      headers={"User-Agent": "chemdata-bench/0.1"}, timeout=60)
        r.raise_for_status()
        f.write_text(r.text)
        time.sleep(1)
    return json.loads(f.read_text())


def _only(d: dict) -> tuple[str, object]:
    keys = [k for k in d if k != "tml_elements"]
    return keys[0], d[keys[0]]


def _var_key(v: dict, names: dict) -> str:
    """Key for a variable or a constraint ("T", "P_kPa", "x2", "x1_vap", ...)."""
    ident = v.get("VariableID") or v.get("ConstraintID")
    vt = ident.get("VariableType") or ident.get("ConstraintType")
    k, label = _only(vt)
    reg = (ident.get("RegNum") or {}).get("nOrgNum")
    phase = (v.get("VarPhaseID") or v.get("ConstraintPhaseID") or {})
    phase = phase.get("eVarPhase") or phase.get("eConstraintPhase") or ""
    if "Temperature" in label:
        return "T"
    if "Pressure" in label:
        return "P_kPa" if "kPa" in label else "P_" + label.split(",")[-1].strip()
    if "Mole fraction" in label:
        return f"x{reg}" + ("_vap" if "Gas" in phase or "Vapor" in phase else "")
    return f"{label}{'_' + str(reg) if reg else ''}"


def records(doi: str) -> list[dict]:
    d = fetch(doi)
    names = {c["RegNum"]["nOrgNum"]: c["sCommonName"][0] for c in d["Compound"]}
    out = []
    for ds in d["PureOrMixtureData"]:
        comps = {c["RegNum"]["nOrgNum"]: names[c["RegNum"]["nOrgNum"]] for c in ds["Component"]}
        vkeys = {v["nVarNumber"]: _var_key(v, names) for v in ds.get("Variable", [])}
        fixed = {_var_key(c, names): c["nConstraintValue"] for c in ds.get("Constraint", [])}
        props = {}
        for p in ds["Property"]:
            _, grp = _only(p["Property-MethodID"]["PropertyGroup"])
            name = grp["ePropName"]
            reg = (p["Property-MethodID"].get("RegNum") or {}).get("nOrgNum")
            if reg:                                  # e.g. "Mole fraction" of a named component
                name = f"{name} of {comps.get(reg, reg)}"
            props[p["nPropNumber"]] = (name, (p.get("PropPhaseID") or {}).get("ePropPhase", ""))
        for row in ds["NumValues"]:
            vars_ = {**fixed, **{vkeys[v["nVarNumber"]]: v["nVarValue"] for v in row.get("VariableValue", [])}}
            for pv in row["PropertyValue"]:
                name, phase = props[pv["nPropNumber"]]
                unc = (pv.get("CombinedUncertainty") or {}).get("nCombExpandUncertValue")
                out.append({"doi": doi, "components": comps, "property": name, "prop_phase": phase,
                            "value": pv["nPropValue"], "uncertainty": unc, "vars": vars_,
                            "citation": d["Citation"]})
    return out


def cite(c: dict) -> str:
    authors = c.get("sAuthor") or []
    first = authors[0].split(",")[0] if authors else "?"
    return (f"{first}{' et al.' if len(authors) > 1 else ''}, {c.get('sPubName', '')} "
            f"{c.get('sVol', '')} ({c.get('yrPubYr', '')}), doi:{c.get('sDOI', '')}")


if __name__ == "__main__":
    import sys
    from collections import Counter
    for doi in sys.argv[1:]:
        rs = records(doi)
        print(doi, cite(rs[0]["citation"]) if rs else "")
        for k, n in Counter((tuple(r["components"].values()), r["property"], r["prop_phase"],
                             tuple(sorted(r["vars"]))) for r in rs).items():
            print(f"   {n:4} {k}")
