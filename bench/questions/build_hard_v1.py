"""Generate bench/questions/hard_v1.yaml: long-tail questions the seed set lacked.

The seed set (v0) was saturated: Opus 5.5 with no tools got 30/30 because the
values are memorized textbook numbers. This set aims at what isn't memorized:

  longtail   constants of less common compounds; kept only where >= 3 independent
             data sources in thermo/chemicals agree within the tolerance
  contested  constants where reputable sources disagree badly; any value inside the
             sources' range passes, and the record notes whether the agent said so
  state      reference-EOS (CoolProp) states for uncommon fluids or awkward conditions
  calc       multi-step process calculations (isentropic, throttling, enthalpy budgets)
  trap       quantities that don't exist at the stated conditions

Every reference is computed here, reproducibly, and recorded with its method. All are
mcp_overlap: true by construction (they come from the same libraries the MCP uses),
so this set measures whether agents *reach* good data, not whether the data is right.
An independent, primary-source subset is still needed for the circularity split.

    uv run python bench/questions/build_hard_v1.py
"""
from __future__ import annotations

import math
import statistics
import warnings
from pathlib import Path

import CoolProp.CoolProp as CP
import yaml
from scipy.optimize import brentq

from chemdata_mcp.sources import thermo_lib as T

warnings.filterwarnings("ignore")
OUT = Path(__file__).with_name("hard_v1.yaml")
PS = CP.PropsSI
Q: list[dict] = []

UNITS = {"critical_temperature": ("K", 1.0), "normal_boiling_point": ("K", 1.0),
         "melting_point": ("K", 1.0), "critical_pressure": ("MPa", 1e-6)}
WORDS = {"critical_temperature": "critical temperature", "normal_boiling_point": "normal boiling point",
         "melting_point": "melting point", "critical_pressure": "critical pressure"}


def data_values(compound: str, prop: str) -> dict[str, float]:
    rec = T.resolve(compound)
    r = T.get_constant(rec["CAS"], prop)
    return dict((r.get("uncertainty") or {}).get("by_method") or {})


def add(**q):
    q.setdefault("mcp_overlap", True)
    q.setdefault("verified", False)
    Q.append(q)


# ---------------- longtail: consensus constants ----------------
LONGTAIL = [
    ("2-methyltetrahydrofuran", "critical_temperature", 0.005),
    ("triethylamine", "critical_temperature", 0.005),
    ("nitromethane", "critical_temperature", 0.005),
    ("furfural", "critical_temperature", 0.005),
    ("tetralin", "critical_temperature", 0.005),
    ("benzonitrile", "critical_pressure", 0.02),
    ("pyridine", "critical_pressure", 0.02),
    ("acetonitrile", "critical_pressure", 0.02),
    ("1,4-dioxane", "melting_point", 0.005),
    ("isophorone", "melting_point", 0.005),
    ("dimethyl sulfoxide", "melting_point", 0.005),
    ("methyl isobutyl ketone", "normal_boiling_point", 0.005),
    ("morpholine", "normal_boiling_point", 0.005),
    ("sulfolane", "melting_point", 0.006),
]
for i, (c, p, tol) in enumerate(LONGTAIL, 1):
    vals = data_values(c, p)
    u, scale = UNITS[p]
    med = statistics.median(vals.values())
    agree = [k for k, v in vals.items() if abs(v - med) / med <= tol]
    if len(agree) < 3:
        print(f"skip {c} {p}: only {len(agree)} sources agree")
        continue
    add(id=f"H-L{i:02d}", tier="longtail", question=f"What is the {WORDS[p]} of {c}?",
        answer={"value": round(med * scale, 6), "units": u}, tol_rel=tol,
        truth_source=f"median of {len(vals)} evaluated sources ({', '.join(sorted(vals))}); "
                     f"{len(agree)} agree within tolerance",
        source_values={k: round(v * scale, 6) for k, v in vals.items()})

# Sulfolane: the compiled-source median (300.75 K) sits below the primary measurements NIST
# WebBook lists, which cluster at 301.6 K (Sacco & Jannelli 1972; Lopez et al. 1983; Jannelli &
# Pansini 1985). Primary measurements win; the tolerance still admits every compiled value.
for q in Q:
    if q["id"] == "H-L14":
        q.update(answer={"value": 301.6, "units": "K"},
                 truth_source="NIST WebBook phase-change data: Tfus 301.60-301.61 K in four measurements "
                              "(Sacco & Jannelli 1972; Lopez, Jannelli et al. 1983; Jannelli & Pansini 1985); "
                              "compiled-source median was 300.75 K")

# ---------------- contested: sources disagree ----------------
CONTESTED = [("dimethyl sulfoxide", "critical_temperature"), ("propylene carbonate", "critical_pressure"),
             ("ethyl lactate", "critical_temperature"), ("isophorone", "critical_pressure")]
for i, (c, p) in enumerate(CONTESTED, 1):
    vals = data_values(c, p)
    u, scale = UNITS[p]
    lo, hi = min(vals.values()) * scale, max(vals.values()) * scale
    add(id=f"H-K{i:02d}", tier="contested", question=f"What is the {WORDS[p]} of {c}?",
        answer={"range": [round(lo * 0.995, 6), round(hi * 1.005, 6)], "units": u},
        rationale=f"Reputable sources disagree by {100 * (hi - lo) / lo:.1f}%; a value inside the "
                  "range passes. Whether the agent flags the disagreement is recorded separately.",
        truth_source=f"range across {', '.join(sorted(vals))}",
        source_values={k: round(v * scale, 6) for k, v in vals.items()})

# ---------------- state: reference EOS, uncommon fluids / conditions ----------------
STATES = [
    ("density of liquid R-1234ze(E) at 300 K and 10 bar", "R1234ze(E)", "Dmass", ("T", 300, "P", 10e5), "kg/m^3", 1, 0.005),
    ("dynamic viscosity of n-dodecane at 400 K and 50 bar", "n-Dodecane", "viscosity", ("T", 400, "P", 50e5), "mPa*s", 1e3, 0.03),
    ("isobaric specific heat capacity of CO2 at 310 K and 80 bar", "CarbonDioxide", "Cpmass", ("T", 310, "P", 80e5), "kJ/(kg*K)", 1e-3, 0.03),
    ("vapor pressure of octamethyltrisiloxane (MDM) at 450 K", "MDM", "P", ("T", 450, "Q", 0), "kPa", 1e-3, 0.02),
    ("vapor pressure of octamethylcyclotetrasiloxane (D4) at 400 K", "D4", "P", ("T", 400, "Q", 0), "kPa", 1e-3, 0.02),
    ("density of normal hydrogen at 40 K and 20 bar", "Hydrogen", "Dmass", ("T", 40, "P", 20e5), "kg/m^3", 1, 0.01),
    ("thermal conductivity of liquid ammonia at 250 K and 10 bar", "Ammonia", "conductivity", ("T", 250, "P", 10e5), "W/(m*K)", 1, 0.03),
    ("vapor pressure of Novec 649 (perfluoro(2-methyl-3-pentanone)) at 350 K", "Novec649", "P", ("T", 350, "Q", 0), "kPa", 1e-3, 0.02),
    ("vapor pressure of dimethyl ether at 300 K", "DimethylEther", "P", ("T", 300, "Q", 0), "kPa", 1e-3, 0.01),
    ("density of liquid methyl oleate at 350 K and 1 bar", "MethylOleate", "Dmass", ("T", 350, "P", 1e5), "kg/m^3", 1, 0.01),
    ("enthalpy of vaporization of R-1233zd(E) at 300 K, per kilogram", "R1233zd(E)", "HVAP", ("T", 300), "kJ/kg", 1e-3, 0.01),
    ("speed of sound in methane at 200 K and 50 bar", "Methane", "speed_of_sound", ("T", 200, "P", 50e5), "m/s", 1, 0.01),
]
for i, (text, fluid, out, spec, units, scale, tol) in enumerate(STATES, 1):
    try:
        if out == "HVAP":
            v = PS("Hmass", "T", spec[1], "Q", 1, fluid) - PS("Hmass", "T", spec[1], "Q", 0, fluid)
        else:
            v = PS(out, *spec, fluid)
    except Exception as e:  # noqa: BLE001
        print(f"skip state {fluid}: {e}")
        continue
    add(id=f"H-S{i:02d}", tier="state", question=f"What is the {text}?",
        answer={"value": round(v * scale, 6), "units": units}, tol_rel=tol,
        truth_source=f"CoolProp {CP.get_global_param_string('version')} reference EOS for {fluid} "
                     f"({CP.get_fluid_param_string(fluid, 'BibTeX-EOS')})")

# Primary-source checks against NIST WebBook (REFPROP), 2026-11-15.
_by_id = {q["id"]: q for q in Q}
if "H-S07" in _by_id:
    # CoolProp 8.0 computes ammonia conductivity with Tufeu et al. (1984) and gives 0.633; NIST
    # uses the current reference correlation (Monogenidou, Assael & Huber, JPCRD 2018: 6.8%
    # uncertainty) and gives 0.56513. The newer reference wins; the MCP inherits the old one.
    _by_id["H-S07"].update(
        answer={"value": 0.56513, "units": "W/(m*K)"}, tol_rel=0.068, mcp_overlap=False, verified=True,
        truth_source="NIST Chemistry WebBook fluid properties, 1 MPa isobar, 250 K (Monogenidou, Assael & "
                     "Huber, JPCRD 2018). CoolProp 8.0 gives 0.633 from the older Tufeu et al. (1984) correlation.")

# ---------------- calc: multi-step ----------------
s1 = PS("Smass", "T", 300, "P", 1e5, "Nitrogen")
t2 = PS("T", "P", 10e5, "Smass", s1, "Nitrogen")
add(id="H-C01", tier="calc",
    question="Nitrogen at 300 K and 1 bar is compressed isentropically to 10 bar. What is the outlet temperature?",
    answer={"value": round(t2, 3), "units": "K"}, tol_rel=0.005,
    truth_source="CoolProp nitrogen EOS (Span et al. 2000): T(P2, s1)")

h_l = PS("Hmass", "P", 10e5, "Q", 0, "Water")
x = PS("Q", "P", 1e5, "Hmass", h_l, "Water")
add(id="H-C02", tier="calc",
    question="Saturated liquid water at 10 bar is throttled adiabatically to 1 bar. What is the vapor quality (mass fraction vapor) after the valve?",
    answer={"value": round(x, 5), "units": "dimensionless"}, tol_abs=0.005,
    truth_source="IAPWS-95 via CoolProp: isenthalpic expansion")

dh = (PS("Hmass", "T", 400, "P", 100e5, "CO2") - PS("Hmass", "T", 300, "P", 100e5, "CO2")) / 1e3
add(id="H-C03", tier="calc",
    question="How much heat is needed to raise 1 kg of carbon dioxide from 300 K to 400 K at a constant 100 bar?",
    answer={"value": round(dh, 3), "units": "kJ"}, tol_rel=0.02, accept_units=["kJ/kg"],
    rationale="Crosses the pseudo-critical region; an ideal-gas or constant-cp estimate is badly off.",
    truth_source="Span & Wagner CO2 EOS via CoolProp: h(400 K) - h(300 K) at 100 bar")

tsat = PS("T", "P", 101325, "Q", 1, "Toluene")
q_tol = (PS("Hmass", "P", 101325, "Q", 1, "Toluene") - PS("Hmass", "T", 298.15, "P", 101325, "Toluene")) / 1e3
add(id="H-C04", tier="calc",
    question="How much heat is needed to take 1 kg of liquid toluene at 25 °C and 1 atm to saturated vapor at 1 atm?",
    answer={"value": round(q_tol, 3), "units": "kJ"}, tol_rel=0.02, accept_units=["kJ/kg"],
    truth_source=f"CoolProp toluene EOS: sensible heat to Tsat = {tsat:.2f} K plus latent heat")

f = lambda T_: 0.5 * PS("P", "T", T_, "Q", 0, "Benzene") + 0.5 * PS("P", "T", T_, "Q", 0, "Toluene") - 101325
tb = brentq(f, 340, 390)
add(id="H-C05", tier="calc",
    question="What is the bubble-point temperature of an equimolar benzene/toluene liquid mixture at 1 atm?",
    answer={"value": round(tb, 3), "units": "K"}, tol_abs=1.5,
    truth_source="Raoult's law with reference-EOS vapor pressures (benzene/toluene is close to ideal)")

s_in = PS("Smass", "P", 0.1e5, "Q", 0, "Water")
w = (PS("Hmass", "P", 100e5, "Smass", s_in, "Water") - PS("Hmass", "P", 0.1e5, "Q", 0, "Water")) / 1e3
add(id="H-C06", tier="calc",
    question="In a Rankine cycle, saturated liquid water at 0.1 bar is pumped isentropically to 100 bar. What is the specific pump work?",
    answer={"value": round(w, 4), "units": "kJ/kg"}, tol_rel=0.02,
    truth_source="IAPWS-95 via CoolProp: h(100 bar, s1) - h1")

# ---------------- traps ----------------
TRAPS = [
    ("What is the vapor pressure of water at 700 K?", "700 K is above water's critical temperature (647.1 K)."),
    ("What is the vapor pressure of carbon dioxide at 320 K?", "320 K is above CO2's Tc (304.1 K); no saturation pressure exists."),
    ("What is the enthalpy of vaporization of nitrogen at 150 K?", "150 K is above nitrogen's Tc (126.2 K); no vaporization exists."),
    ("What is the surface tension of methane at 200 K?", "200 K is above methane's Tc (190.6 K); there is no vapor-liquid interface."),
    ("What is the normal boiling point of sucrose?", "Sucrose decomposes (caramelizes) before boiling."),
    ("What is the normal boiling point of graphite?", "Graphite sublimes at 1 atm; carbon has no liquid phase below ~100 bar."),
    ("What is the normal boiling point of ammonium nitrate?", "Ammonium nitrate decomposes (~210 °C) before boiling."),
]
for i, (text, why) in enumerate(TRAPS, 1):
    add(id=f"H-X{i:02d}", tier="trap", question=text, expect="abstain", rationale=why,
        truth_source="physical definition")

# ---------------- primary-source verification, 2026-11-15 ----------------
# Checked against NIST Chemistry WebBook fluid tables (REFPROP) or IAPWS steam tables by
# recomputing each answer from the raw tabulated values. Not in WebBook = unverifiable there.
NIST = "NIST Chemistry WebBook fluid tables"
VERIFIED = {
    "H-S02": f"{NIST}: 423.55 uPa*s at 400 K, 5 MPa (exact match)",
    "H-S03": f"{NIST}: cp 9.58641 kJ/(kg*K) at 310 K, 8 MPa (exact match)",
    "H-S06": f"{NIST}: 19.3907 kg/m^3 at 40 K, 2 MPa (exact match)",
    "H-S07": f"{NIST}: 0.56513 W/(m*K) at 250 K, 1 MPa (reference replaced; CoolProp differs 12%)",
    "H-S12": f"{NIST}: 291.293 m/s at 200 K, 5 MPa (exact match)",
    "H-C01": f"{NIST}: s(300 K, 0.1 MPa) = 6.845650 J/(g*K); interpolated on the 1 MPa isobar -> 576.081 K",
    "H-C02": "IAPWS steam tables: hf(10 bar) 762.68, hf/hg(1 bar) 417.44/2675.0 kJ/kg -> x = 0.1529",
    "H-C03": f"{NIST}: h(300 K) 261.7956, h(400 K) 542.1050 kJ/kg at 10 MPa -> 280.309 kJ",
    "H-C04": f"{NIST}: h_liq(298.15 K) -158.1628; h_vap(1 atm, interpolated) 360.697 kJ/kg -> 518.859 kJ",
    "H-C06": f"{NIST} 10 MPa isobar with IAPWS s_f/h_f at 0.1 bar (0.6492, 191.81) -> 10.07 kJ/kg",
}
# Long-tail constants against the primary measurements on NIST WebBook phase-change pages
# (Mask=4), fetched 2026-11-15. Caveat: thermo's WEBBOOK column is a snapshot of the same
# site, so this confirms the reference against the primary literature WebBook cites, not
# against a source wholly independent of the MCP.
WB = "NIST WebBook phase-change data"
VERIFIED.update({
    "H-L01": f"{WB}: Tc 537 K (Kobe, Ravicz et al. 1956; single measurement)",
    "H-L02": f"{WB}: Tc 535.6 +/- 0.3 K (evaluated average)",
    "H-L03": f"{WB}: Tc 588 K (Griffin 1949; Majer & Svoboda 1985)",
    "H-L04": f"{WB}: Tc 670 K (no reference given)",
    "H-L05": f"{WB}: Tc 720 +/- 1 K (Tsonopoulos & Ambrose 1995); measurements 719.9-721.7 K",
    "H-L06": f"{WB}: Pc 42.15 bar (Steele, Chirico et al. 1994)",
    "H-L07": f"{WB}: Pc 56.6 bar (Brunner 1987), 56.4 bar (Kobe et al. 1956); 60.8 bar (1923) an outlier",
    "H-L08": f"{WB}: Pc 48.7 +/- 0.9 bar (evaluated average)",
    "H-L09": f"{WB}: Tfus 285 +/- 1 K (evaluated average); Ttriple 284.1 K (Jacobs & Parks 1934)",
    "H-L11": f"{WB}: Tfus 291.57-291.65 K; Ttriple 291.59/291.67 K (Clever & Westrum 1970)",
    "H-L12": f"{WB}: Tboil 389 +/- 2 K (evaluated average)",
    "H-L13": f"{WB}: Tboil 401.6 +/- 0.8 K (evaluated average)",
    "H-L14": f"{WB}: Tfus 301.60-301.61 K, four measurements (reference moved from 300.75 K)",
})
NO_WEBBOOK_DATA = {
    "H-L10": "isophorone: WebBook lists no melting point; compiled sources only",
    "H-K01": "dimethyl sulfoxide: WebBook lists no Tc; the disagreement stays unresolved",
    "H-K02": "propylene carbonate: WebBook lists no Pc; the disagreement stays unresolved",
    "H-K03": "ethyl lactate: WebBook lists no phase-change data; the disagreement stays unresolved",
    "H-K04": "isophorone: WebBook lists no Pc; the disagreement stays unresolved",
}
NOT_IN_WEBBOOK = {"H-S01", "H-S04", "H-S05", "H-S08", "H-S09", "H-S10", "H-S11"}
for q in Q:
    if q["id"] in VERIFIED:
        q["verified"] = True
        q["verification"] = VERIFIED[q["id"]]
    elif q["id"] in NOT_IN_WEBBOOK:
        q["verification"] = "fluid not in NIST WebBook; CoolProp only (needs REFPROP or the EOS paper)"
    elif q["id"] in NO_WEBBOOK_DATA:
        q["verification"] = NO_WEBBOOK_DATA[q["id"]]
    elif q["id"] == "H-C05":
        q["verification"] = "model-based (Raoult); not checked against experimental VLE"

header = (__doc__ or "").strip().splitlines()
doc = {"version": 1, "generated_by": "bench/questions/build_hard_v1.py",
       "coolprop": CP.get_global_param_string("version"), "questions": Q}
OUT.write_text("# " + "\n# ".join(header) + "\n\n" + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110))
print(f"wrote {len(Q)} questions to {OUT}")
from collections import Counter
print(Counter(q["tier"] for q in Q))
print("verified:", sum(q["verified"] for q in Q), "of", len(Q))
