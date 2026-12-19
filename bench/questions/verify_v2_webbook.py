"""Check hard_v2 offgrid and chain references against NIST Chemistry WebBook (REFPROP).

Recomputes each answer from raw WebBook fluid tables: an isotherm at exactly (T, P)
for point states, and isobar tables (which include the saturation rows) for chains,
interpolating in entropy or enthalpy where a step is isentropic or isenthalpic.
Only differences of h and s are used, so WebBook's reference state doesn't matter.

Writes hard_v2_webbook.json, which build_hard_v2.py reads. Fetches are cached in
bench/questions/.webbook_cache/ (gitignored) and spaced a second apart.

    uv run python bench/questions/verify_v2_webbook.py && uv run python bench/questions/build_hard_v2.py
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import CoolProp.CoolProp as CP
import httpx
import yaml

HERE = Path(__file__).parent
CACHE = HERE / ".webbook_cache"
CACHE.mkdir(exist_ok=True)
URL = "https://webbook.nist.gov/cgi/fluid.cgi"
COMMON = dict(Action="Data", Wide="on", Digits="7", RefState="DEF", TUnit="K", PUnit="MPa",
              DUnit="kg/m3", HUnit="kJ/kg", WUnit="m/s", VisUnit="uPa*s", STUnit="N/m")
client = httpx.Client(headers={"User-Agent": "chemdata-bench/0.1"}, timeout=60)


def wid(fluid: str) -> str:
    return "C" + CP.get_fluid_param_string(fluid, "CAS").replace("-", "")


def fetch(params: dict) -> list[dict]:
    key = hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest()[:16]
    f = CACHE / f"{key}.tsv"
    if not f.exists():
        r = client.get(URL, params={**COMMON, **params})
        r.raise_for_status()
        if "\t" not in r.text:
            raise RuntimeError(f"WebBook returned no table for {params}: {r.text[:200]}")
        f.write_text(r.text)
        time.sleep(1)
    lines = [ln for ln in f.read_text().splitlines() if ln.strip()]
    head = lines[0].split("\t")
    rows = []
    for ln in lines[1:]:
        cells = ln.split("\t")
        row = {}
        for h, c in zip(head, cells):
            try:
                row[h] = float(c)
            except ValueError:
                row[h] = c
        rows.append(row)
    return rows


def point(fluid, T, P_MPa):
    rows = fetch(dict(ID=wid(fluid), Type="IsoTherm", T=f"{T}", PLow=f"{P_MPa}", PHigh=f"{P_MPa}", PInc="1"))
    return rows[0]


def isobar(fluid, P_MPa, lo, hi, inc):
    return fetch(dict(ID=wid(fluid), Type="IsoBar", P=f"{P_MPa}", TLow=f"{lo}", THigh=f"{hi}", TInc=f"{inc}"))


def sat_rows(rows):
    """The two saturation rows: the adjacent liquid/vapor pair at the phase change. Works for
    isobars (liquid then vapor as T rises) and isotherms (vapor then liquid as P rises)."""
    for a, b in zip(rows, rows[1:]):
        if {a["Phase"], b["Phase"]} == {"liquid", "vapor"}:
            return (a, b) if a["Phase"] == "liquid" else (b, a)
    raise ValueError("no saturation rows in this table")


def interp(rows, xkey, x, ykey, phase=None):
    rs = [r for r in rows if phase is None or r["Phase"] == phase]
    for a, b in zip(rs, rs[1:]):
        if (a[xkey] - x) * (b[xkey] - x) <= 0 and a[xkey] != b[xkey]:
            return a[ykey] + (b[ykey] - a[ykey]) * (x - a[xkey]) / (b[xkey] - a[xkey])
    raise ValueError(f"{xkey}={x} not bracketed")


H, S, T_, D = "Enthalpy (kJ/kg)", "Entropy (J/g*K)", "Temperature (K)", "Density (kg/m3)"
COL = {"Dmass": D, "Cpmass": "Cp (J/g*K)", "viscosity": "Viscosity (uPa*s)",
       "speed_of_sound": "Sound Spd. (m/s)", "conductivity": "Therm. Cond. (W/m*K)"}


def offgrid(q):
    w = q["webbook"]
    r = point(w["fluid"], w["T"], w["P"] / 1e6)
    if w["output"] == "Z":
        M = CP.PropsSI("molar_mass", w["fluid"])
        return w["P"] * M / (r[D] * 8.314462618 * w["T"]), f"rho {r[D]} kg/m^3 at {w['T']} K, {w['P']/1e6} MPa -> Z"
    v = r[COL[w["output"]]]
    return v, f"{COL[w['output']]} = {v} at {w['T']} K, {w['P']/1e6} MPa"


def chain(qid):
    if qid in ("V-C01", "V-C02"):
        ev = fetch(dict(ID=wid("R134a"), Type="IsoTherm", T="263.15", PLow="0.15", PHigh="0.25", PInc="0.05"))
        cd = fetch(dict(ID=wid("R134a"), Type="IsoTherm", T="313.15", PLow="0.95", PHigh="1.05", PInc="0.05"))
        _, v1 = sat_rows(ev)
        l3, _ = sat_rows(cd)
        Pc = l3["Pressure (MPa)"]
        sup = isobar("R134a", Pc, 313.2, 345, 0.05)
        h2s = interp(sup, S, v1[S], H, "vapor")
        if qid == "V-C01":
            cop = (v1[H] - l3[H]) / (h2s - v1[H])
            return cop, f"h1 {v1[H]}, h3 {l3[H]}, h2s {h2s:.3f} kJ/kg (P_cond {Pc} MPa) -> COP"
        h2 = v1[H] + (h2s - v1[H]) / 0.75
        return interp(sup, H, h2, T_, "vapor"), f"h2 = {h2:.3f} kJ/kg on the {Pc} MPa isobar -> T"
    if qid == "V-C03":
        h = point("Methane", 300, 10)[H]
        return interp(isobar("Methane", 0.1, 230, 280, 0.1), H, h, T_), f"h(300 K, 10 MPa) {h} kJ/kg on the 0.1 MPa isobar"
    if qid == "V-C04":
        i = point("Water", 773.15, 10)
        l, v = sat_rows(isobar("Water", 0.01, 310, 330, 5))
        x = (i[S] - l[S]) / (v[S] - l[S])
        hs = l[H] + x * (v[H] - l[H])
        return 0.85 * (i[H] - hs), f"h_in {i[H]}, s_in {i[S]}; at 10 kPa x_s {x:.4f}, h_s {hs:.2f} kJ/kg"
    if qid == "V-C05":
        dh = point("Water", 353.15, 0.1)[H] - point("Water", 293.15, 0.1)[H]
        l, v = sat_rows(isobar("Water", 0.5, 420, 430, 5))
        return dh / (v[H] - l[H]), f"Δh water {dh:.3f}; h_fg(0.5 MPa) {v[H] - l[H]:.2f} kJ/kg"
    if qid == "V-C06":
        i = point("CO2", 305, 7.8)
        h2 = interp(isobar("CO2", 25, 330, 380, 0.1), S, i[S], H)
        return h2 - i[H], f"h1 {i[H]}, s1 {i[S]}; h(25 MPa, s1) {h2:.3f} kJ/kg"
    if qid == "V-C07":
        h = point("Nitrogen", 300, 0.101325)[H]
        l, _ = sat_rows(isobar("Nitrogen", 0.101325, 70, 80, 2))
        return h - l[H], f"h(300 K, 1 atm) {h}; h_f(1 atm) {l[H]} kJ/kg"
    if qid == "V-C08":
        h = point("Ammonia", 400, 1.5)[H]
        l, _ = sat_rows(isobar("Ammonia", 1.5, 300, 320, 5))
        return h - l[H], f"h(400 K, 1.5 MPa) {h}; h_f(1.5 MPa) {l[H]} kJ/kg"
    raise KeyError(qid)


def main():
    qs = yaml.safe_load((HERE / "hard_v2.yaml").read_text())["questions"]
    out = {}
    for q in qs:
        if q["tier"] not in ("offgrid", "chain"):
            continue
        try:
            nist, how = offgrid(q) if q["tier"] == "offgrid" else chain(q["id"])
        except Exception as e:  # noqa: BLE001
            out[q["id"]] = {"ok": False, "note": f"WebBook check failed: {e}"}
            print(q["id"], "FAILED", e)
            continue
        ref = q["answer"]["value"]
        rel = abs(nist - ref) / abs(ref)
        out[q["id"]] = {"ok": True, "nist_value": round(nist, 6), "rel_diff": round(rel, 6),
                        "note": f"NIST WebBook fluid tables, 2026-11-16: {how} -> {nist:.6g} "
                                f"(CoolProp {ref:.6g}, diff {rel:.3%})"}
        print(f"{q['id']} ref {ref:<12.6g} nist {nist:<12.6g} diff {rel:.4%}")
    (HERE / "hard_v2_webbook.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
