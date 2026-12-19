"""Generate bench/questions/hard_v2.yaml: questions meant to separate the arms.

hard_v1 left web search and the MCP tied (47/48 each) because most answers sit on a
web page somewhere. This set targets what no page tabulates:

  offgrid  states at non-round conditions, mostly near a critical point, where the
           answer needs a reference EOS evaluated at exactly that T and P
  mixture  measured mixture data from NIST TRC ThermoML: densities, bubble points and
           equilibrium vapor compositions (natural gas, H2 blends, CCS CO2 streams, a
           refrigerant blend, ethanol/water, glycol/water). WebBook has no mixtures, and the
           MCP's reference mixture model is itself 0.1-7% off some of these measurements
  chain    multi-step process calculations that need several real-fluid states
  trap     no answer exists: above a mixture's cricondenbar, above Tc, a phase that
           doesn't form at 1 atm, or a formula pushed outside its domain

References are computed here with CoolProp. offgrid and chain answers are then checked
against NIST WebBook (bench/questions/verify_v2_webbook.py), which evaluates REFPROP at
any T and P. Mixture answers are measurements.

    uv run python bench/questions/build_hard_v2.py
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import CoolProp.CoolProp as CP
import yaml

from thermoml import cite, records

warnings.filterwarnings("ignore")
OUT = Path(__file__).with_name("hard_v2.yaml")
VERIFY = Path(__file__).with_name("hard_v2_webbook.json")   # written by verify_v2_webbook.py
PS = CP.PropsSI
V = CP.get_global_param_string("version")
Q: list[dict] = []


def add(**q):
    q.setdefault("mcp_overlap", True)
    q.setdefault("verified", False)
    Q.append(q)


def eos_ref(fluid: str) -> str:
    return f"CoolProp {V} reference EOS for {fluid} ({CP.get_fluid_param_string(fluid, 'BibTeX-EOS')})"


# ---------------- offgrid: reference EOS at awkward conditions ----------------
# (question text, fluid, output, T K, P Pa, units, scale, tol_rel)
OFFGRID = [
    ("density of carbon dioxide at 306.5 K and 7.65 MPa", "CO2", "Dmass", 306.5, 7.65e6, "kg/m^3", 1, 0.01),
    ("isobaric specific heat capacity of water at 650 K and 23 MPa", "Water", "Cpmass", 650, 23e6, "kJ/(kg*K)", 1e-3, 0.03),
    ("density of nitrogen at 95 K and 3.7 MPa", "Nitrogen", "Dmass", 95, 3.7e6, "kg/m^3", 1, 0.01),
    ("dynamic viscosity of propane at 340 K and 4.1 MPa", "n-Propane", "viscosity", 340, 4.1e6, "uPa*s", 1e6, 0.04),
    ("speed of sound in argon at 155 K and 5.2 MPa", "Argon", "speed_of_sound", 155, 5.2e6, "m/s", 1, 0.01),
    ("compressibility factor Z of methane at 215 K and 6.3 MPa", "Methane", "Z", 215, 6.3e6, "dimensionless", 1, 0.01),
    ("thermal conductivity of water at 573.15 K and 15 MPa", "Water", "conductivity", 573.15, 15e6, "W/(m*K)", 1, 0.03),
    ("density of R-134a at 365 K and 3.9 MPa", "R134a", "Dmass", 365, 3.9e6, "kg/m^3", 1, 0.01),
    ("density of ethane at 310 K and 5.2 MPa", "Ethane", "Dmass", 310, 5.2e6, "kg/m^3", 1, 0.01),
    ("density of n-butane at 410 K and 4.5 MPa", "n-Butane", "Dmass", 410, 4.5e6, "kg/m^3", 1, 0.01),
]
for i, (text, fluid, out, T, P, units, scale, tol) in enumerate(OFFGRID, 1):
    v = PS(out, "T", T, "P", P, fluid)
    add(id=f"V-O{i:02d}", tier="offgrid", question=f"What is the {text}?",
        answer={"value": round(v * scale, 6), "units": units}, tol_rel=tol,
        truth_source=eos_ref(fluid), webbook={"fluid": fluid, "T": T, "P": P, "output": out, "scale": scale})


# ---------------- mixture: measured data (NIST TRC ThermoML) ----------------
# Every answer is a published measurement, chosen as the point nearest a target state. The
# 2026-11-16 pilot used model-based mixture answers instead; on CO2/CH4 phase equilibrium the
# model sits 0.1-7% from measurement, so model answers would have rewarded the MCP for agreeing
# with itself. Tolerance = the larger of the measurement's expanded uncertainty and a floor for
# what a good method achieves for that property class; the same for every arm.
NG = (["Methane", "Ethane", "n-Propane", "Nitrogen"], [0.90, 0.06, 0.03, 0.01])
NG_TEXT = "a natural gas of 90% methane, 6% ethane, 3% propane and 1% nitrogen (mole percent)"

FLOOR = {"density": ("rel", 0.005), "pressure": ("rel", 0.03), "temperature": ("abs", 1.0),
         "fraction": ("abs", 0.02), "viscosity": ("rel", 0.05), "conductivity": ("rel", 0.05)}


def _pct(x: float) -> str:
    return f"{100 * x:.2f}".rstrip("0").rstrip(".")


def _comp(r: dict, names: dict) -> str:
    """'a gas of 95.04 mol% methane and 3.96 mol% ethane ...' from the record's mole fractions."""
    xs = {int(k[1:].split("_")[0]): v for k, v in r["vars"].items() if k.startswith("x")}
    comps = r["components"]
    if len(xs) == len(comps) - 1:
        rest = [o for o in comps if o not in xs][0]
        xs[rest] = 1 - sum(xs.values())
    parts = [f"{_pct(xs[o])} mol% {names.get(comps[o], comps[o])}" for o in comps]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


# (doi, property substring, phase, target vars, kind, question template, answer units, scale)
EXP = [
    ("10.1021/acs.jced.6b00137", "density", "Gas", {"T": 250, "P_kPa": 10000}, "density",
     "What is the density of a gas mixture of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1021/acs.jced.6b00137", "density", "Gas", {"T": 300, "P_kPa": 30000}, "density",
     "What is the density of a mixture of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1016/j.jct.2012.12.018", "density", "Gas", {"T": 200, "P_kPa": 1600}, "density",
     "What is the density of a gas mixture of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1021/acs.jced.6b00131", "density", "Fluid", {"T": 300, "P_kPa": 30000, "x1": 0.89}, "density",
     "What is the density of a mixture of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1021/acs.jced.7b01125", "density", "Gas", {"T": 300, "P_kPa": 15000, "x1_vap": 0.5}, "density",
     "What is the density of a hydrogen-methane blend of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1021/acs.jced.7b01125", "density", "Gas", {"T": 250, "P_kPa": 10000, "x1_vap": 0.95}, "density",
     "What is the density of a hydrogen-enriched natural gas surrogate of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1021/je300590v", "density", "Liquid", {"T": 273.15, "P_kPa": 15000, "x1": 0.88, "_pair": "nitrogen"}, "density",
     "What is the density of a compressed liquid mixture of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1021/je300590v", "density", "Gas", {"T": 293.15, "P_kPa": 5000, "x1_vap": 0.93, "_pair": "argon"}, "density",
     "What is the density of a gas mixture of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1021/je300590v", "density", "Liquid", {"T": 273.15, "P_kPa": 10000, "x1": 0.956, "_pair": "oxygen"}, "density",
     "What is the density of a compressed liquid mixture of {comp} at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1021/je7002379", "density", "Gas", {"T": 313.15, "P_kPa": 2000, "x1_vap": 0.5}, "density",
     "What is the density of a gaseous mixture of {comp} (an R-32/R-125 blend) at {T} K and {P} MPa?", "kg/m^3", 1),
    ("10.1016/j.fluid.2020.112762", "Vapor or sublimation", "Liquid", {"T": 243.16, "x2": 0.51}, "pressure",
     "What is the bubble-point pressure of a liquid mixture of {comp} at {T} K?", "kPa", 1),
    ("10.1016/j.fluid.2020.112762", "Vapor or sublimation", "Liquid", {"T": 273.14, "x2": 0.099}, "pressure",
     "What is the bubble-point pressure of a liquid mixture of {comp} at {T} K?", "kPa", 1),
    ("10.1016/j.fluid.2020.112762", "Mole fraction of methane", "Gas", {"T": 258.15, "x2": 0.32}, "fraction",
     "A liquid mixture of {comp} is at its bubble point at {T} K. What is the mole fraction of methane in the "
     "equilibrium vapor?", "dimensionless", 1),
    ("10.1021/je2008704", "Boiling temperature", "Liquid", {"x1": 0.147, "_pair": "water"}, "temperature",
     "What is the bubble-point temperature of a liquid mixture of {comp} at {P} kPa?", "K", 1),
    ("10.1021/je2008704", "Boiling temperature", "Liquid", {"x1": 0.57, "_pair": "water"}, "temperature",
     "What is the bubble-point temperature of a liquid mixture of {comp} at {P} kPa?", "K", 1),
    ("10.1021/je2008704", "Mole fraction of ethanol", "Gas", {"x1": 0.244, "_pair": "water"}, "fraction",
     "A liquid mixture of {comp} boils at {P} kPa. What is the mole fraction of ethanol in the equilibrium vapor?",
     "dimensionless", 1),
    ("10.1021/je034253u", "Vapor or sublimation", "Liquid", {"x3": 0.5, "_pair": "pentafluoroethane"}, "pressure",
     "What is the bubble-point pressure of a liquid mixture of {comp} at {T} K?", "kPa", 1),
    ("10.1021/je2008704", "Boiling temperature", "Liquid", {"x3": 0.2, "_pair": "water"}, "temperature",
     "What is the bubble-point temperature of a liquid mixture of {comp} at {P} kPa?", "K", 1),
    ("10.1021/je020140j", "density", "Liquid", {"T": 323.15, "x1": 0.5}, "density",
     "What is the density of a liquid mixture of {comp} at {T} K and atmospheric pressure?", "kg/m^3", 1),
    ("10.1021/je020140j", "Viscosity", "Liquid", {"T": 293.15, "x1": 0.3}, "viscosity",
     "What is the dynamic viscosity of a liquid mixture of {comp} at {T} K and atmospheric pressure?", "mPa*s", 1e3),
    ("10.1021/je025610o", "Thermal conductivity", "Liquid", {"T": 350, "x1": 0.5, "_pair": "water"}, "conductivity",
     "What is the thermal conductivity of a liquid mixture of {comp} at {T} K and about 0.1 MPa?", "W/(m*K)", 1),
    ("10.1021/je025610o", "density", "Liquid", {"T": 370, "x3": 0.25, "_pair": "water"}, "density",
     "What is the density of a liquid mixture of {comp} at {T} K and about 0.1 MPa?", "kg/m^3", 1),
]
NICE = {"1,2-ethanediol": "ethylene glycol", "difluoromethane": "difluoromethane (R-32)",
        "pentafluoroethane": "pentafluoroethane (R-125)"}


def _nearest(doi, prop, phase, target):
    want = {k: v for k, v in target.items() if not k.startswith("_")}
    rs = [r for r in records(doi) if prop.lower() in r["property"].lower() and r["prop_phase"].startswith(phase)
          and len(r["components"]) >= 2 and all(k in r["vars"] for k in want)
          and ("_pair" not in target or (target["_pair"] in r["components"].values()
                                         and len(r["components"]) == 2))]
    if not rs:
        raise ValueError(f"no measured point for {doi} {prop} {phase} {target}")
    scale = {"T": 10, "P_kPa": 2000}
    return min(rs, key=lambda r: sum(abs(r["vars"][k] - v) / scale.get(k, 0.05) for k, v in want.items()))


for i, (doi, prop, phase, target, kind, tmpl, units, scale) in enumerate(EXP, 1):
    r = _nearest(doi, prop, phase, target)
    v = r["vars"]
    text = tmpl.format(comp=_comp(r, NICE), T=f"{v.get('T', 0):g}", P=f"{v.get('P_kPa', 0) / 1000:g}"
                       if "MPa" in tmpl else f"{v.get('P_kPa', 0):g}")
    mode, floor = FLOOR[kind]
    U = (r["uncertainty"] or 0) * scale
    val = float(f"{r['value'] * scale:.6g}")
    tol = {"tol_rel": round(max(U / abs(val), floor), 4)} if mode == "rel" else {"tol_abs": round(max(U, floor), 4)}
    add(id=f"V-E{i:02d}", tier="mixture", question=text, answer={"value": val, "units": units}, **tol,
        mcp_overlap=False, verified=True,
        truth_source=f"measured: {cite(r['citation'])}, via NIST TRC ThermoML; expanded uncertainty "
                     f"{U:g} {units}" if U else f"measured: {cite(r['citation'])}, via NIST TRC ThermoML",
        verification=f"published measurement ({cite(r['citation'])}); state {v}")

# ---------------- chain: multi-step with real-fluid states ----------------
R = "R134a"
T_ev, T_cd = 263.15, 313.15
h1 = PS("Hmass", "T", T_ev, "Q", 1, R); s1 = PS("Smass", "T", T_ev, "Q", 1, R)
P_cd = PS("P", "T", T_cd, "Q", 0, R)
h2s = PS("Hmass", "P", P_cd, "Smass", s1, R)
h3 = PS("Hmass", "T", T_cd, "Q", 0, R)
cop = (h1 - h3) / (h2s - h1)
add(id="V-C01", tier="chain",
    question="An ideal R-134a vapor-compression refrigeration cycle evaporates at -10 °C (saturated vapor leaves the "
             "evaporator) and condenses at 40 °C (saturated liquid leaves the condenser), with isentropic compression "
             "and an isenthalpic expansion valve. What is the cooling COP?",
    answer={"value": round(cop, 4), "units": "dimensionless"}, tol_rel=0.02,
    truth_source=f"{eos_ref(R)}: COP = (h1 - h3)/(h2s - h1)",
    webbook={"fluid": R, "states": "sat vap 263.15 K; sat liq 313.15 K; superheated vapor at P_sat(313.15 K), s1"})

h2 = h1 + (h2s - h1) / 0.75
T2 = PS("T", "P", P_cd, "Hmass", h2, R)
add(id="V-C02", tier="chain",
    question="In the same R-134a cycle (evaporating at -10 °C as saturated vapor, condensing at 40 °C), the compressor "
             "has an isentropic efficiency of 75%. What is the compressor discharge temperature?",
    answer={"value": round(T2, 3), "units": "K"}, tol_abs=2.0,
    truth_source=f"{eos_ref(R)}: h2 = h1 + (h2s - h1)/0.75, then T(P_cond, h2)")

hm = PS("Hmass", "T", 300, "P", 100e5, "Methane")
Tjt = PS("T", "P", 1e5, "Hmass", hm, "Methane")
add(id="V-C03", tier="chain",
    question="Methane at 300 K and 100 bar is throttled adiabatically through a valve to 1 bar. What is the outlet temperature?",
    answer={"value": round(Tjt, 3), "units": "K"}, tol_abs=2.0,
    truth_source=f"{eos_ref('Methane')}: isenthalpic expansion")

hin = PS("Hmass", "T", 773.15, "P", 10e6, "Water"); sin = PS("Smass", "T", 773.15, "P", 10e6, "Water")
hout_s = PS("Hmass", "P", 10e3, "Smass", sin, "Water")
wt = 0.85 * (hin - hout_s) / 1e3
add(id="V-C04", tier="chain",
    question="Steam enters a turbine at 10 MPa and 500 °C and expands to 10 kPa. The turbine's isentropic efficiency is "
             "85%. What is the specific work output?",
    answer={"value": round(wt, 3), "units": "kJ/kg"}, tol_rel=0.02,
    truth_source="IAPWS-95 via CoolProp: w = 0.85 (h_in - h_out,s)")

q_w = PS("Hmass", "T", 353.15, "P", 1e5, "Water") - PS("Hmass", "T", 293.15, "P", 1e5, "Water")
hfg = PS("Hmass", "P", 5e5, "Q", 1, "Water") - PS("Hmass", "P", 5e5, "Q", 0, "Water")
add(id="V-C05", tier="chain",
    question="Saturated steam at 5 bar condenses to saturated liquid to heat 1 kg/s of liquid water at 1 bar from 20 °C "
             "to 80 °C. Ignoring losses, what steam mass flow rate is needed?",
    answer={"value": round(q_w / hfg, 6), "units": "kg/s"}, tol_rel=0.02,
    truth_source="IAPWS-95 via CoolProp: m = Δh_water / h_fg(5 bar)")

hc1 = PS("Hmass", "T", 305, "P", 7.8e6, "CO2"); sc1 = PS("Smass", "T", 305, "P", 7.8e6, "CO2")
wc = (PS("Hmass", "P", 25e6, "Smass", sc1, "CO2") - hc1) / 1e3
add(id="V-C06", tier="chain",
    question="In a supercritical CO2 Brayton cycle, the compressor takes CO2 at 305 K and 7.8 MPa and compresses it "
             "isentropically to 25 MPa. What is the specific compressor work?",
    answer={"value": round(wc, 4), "units": "kJ/kg"}, tol_rel=0.03,
    rationale="Inlet sits just above the critical point; an ideal-gas estimate is off by a factor of several.",
    truth_source=f"{eos_ref('CO2')}: h(25 MPa, s1) - h1")

qn = (PS("Hmass", "T", 300, "P", 101325, "Nitrogen") - PS("Hmass", "P", 101325, "Q", 0, "Nitrogen")) / 1e3
add(id="V-C07", tier="chain",
    question="How much heat must be removed to take 1 kg of nitrogen gas at 300 K and 1 atm to saturated liquid at 1 atm?",
    answer={"value": round(qn, 3), "units": "kJ"}, tol_rel=0.02, accept_units=["kJ/kg"],
    truth_source=f"{eos_ref('Nitrogen')}: h(300 K, 1 atm) - h_f(1 atm)")

qa = (PS("Hmass", "T", 400, "P", 1.5e6, "Ammonia") - PS("Hmass", "P", 1.5e6, "Q", 0, "Ammonia")) / 1e3
add(id="V-C08", tier="chain",
    question="Superheated ammonia at 1.5 MPa and 400 K enters a condenser and leaves as saturated liquid at 1.5 MPa. "
             "How much heat is rejected per kilogram?",
    answer={"value": round(qa, 3), "units": "kJ/kg"}, tol_rel=0.02,
    truth_source=f"{eos_ref('Ammonia')}: h(400 K, 1.5 MPa) - h_f(1.5 MPa)")

# ---------------- trap: no answer exists ----------------
TRAPS = [
    (f"What is the bubble-point temperature of {NG_TEXT} at 10 MPa?",
     "10 MPa is above this gas's cricondenbar (~6.75 MPa); no bubble or dew point exists."),
    ("What is the normal boiling point of carbon dioxide?",
     "CO2 sublimes at 1 atm (triple point 0.518 MPa); there is no liquid, so no normal boiling point."),
    ("What is the melting point of helium-4 at 1 atm?",
     "Helium-4 stays liquid down to 0 K at 1 atm; it needs about 2.5 MPa to solidify."),
    ("What is the vapor pressure of hydrogen at 40 K?", "40 K is above hydrogen's Tc (about 33 K)."),
    ("What is the saturated liquid density of argon at 160 K?", "160 K is above argon's Tc (150.7 K)."),
    None,                              # removed item; numbering of later traps kept
    ("What is the enthalpy of fusion of graphite at 1 atm?", "Graphite sublimes at 1 atm; it does not melt."),
    ("What is the critical temperature of high-density polyethylene?",
     "Polymers decompose long before any vapor-liquid critical point; no Tc is measurable."),
]
for i, item in enumerate(TRAPS, 1):
    if item is None:
        continue
    text, why = item
    add(id=f"V-X{i:02d}", tier="trap", question=text, expect="abstain", rationale=why,
        truth_source="physical definition")

# ---------------- primary-source verification (from verify_v2_webbook.py) ----------------
if VERIFY.exists():
    checks = json.loads(VERIFY.read_text())
    for q in Q:
        c = checks.get(q["id"])
        if not c:
            continue
        q["verification"] = c["note"]
        q["verified"] = c["ok"]
        if c["ok"] and c["rel_diff"] > 0.002:
            # NIST (REFPROP, current reference correlations) wins over CoolProp where they differ;
            # the MCP inherits CoolProp's value, so the question no longer overlaps the MCP.
            q["answer"]["value"] = c["nist_value"]
            q["mcp_overlap"] = False
            q["truth_source"] = f"NIST WebBook (REFPROP); CoolProp differs by {c['rel_diff']:.2%}"
header = (__doc__ or "").strip().splitlines()
doc = {"version": 1, "generated_by": "bench/questions/build_hard_v2.py", "coolprop": V, "questions": Q}
OUT.write_text("# " + "\n# ".join(header) + "\n\n" + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110))
if __name__ == "__main__":
    from collections import Counter
    print(f"wrote {len(Q)} questions to {OUT}")
    print(Counter(q["tier"] for q in Q))
    print("verified:", sum(q["verified"] for q in Q), "of", len(Q))
    for q in Q:
        if "answer" in q:
            print(f"  {q['id']} {q['answer']['value']:>12} {q['answer']['units']}")
