"""Build the textbook-PDF test: a steam-table appendix as a PDF, plus questions that need
reading values off it and interpolating, as in ChE homework.

  bench/questions/textbook/steam_tables.pdf   our own typesetting of IAPWS-95 values
                                               (CoolProp), in the usual textbook layout:
                                               A-1 saturated (temperature), A-2 saturated
                                               (pressure), A-3 superheated vapor
  bench/questions/textbook_v1.yaml             questions; "attach_pdf" marks them

The correct answer is what linear interpolation in the printed (rounded) table gives, which is
what a homework grader expects. Each question also records the exact IAPWS-95 value; the
tolerance admits both (the larger of 0.5% and 1.5x the gap between them), so an agent that
computes the state directly isn't penalised for being more exact than the table.

    uv run python bench/questions/build_textbook.py
"""
from __future__ import annotations

from pathlib import Path

import CoolProp.CoolProp as CP
import yaml

HERE = Path(__file__).parent
PDF = HERE / "textbook" / "steam_tables.pdf"
OUT = HERE / "textbook_v1.yaml"
PS = CP.PropsSI
W = "Water"

# ---------------- tables (values rounded the way a textbook prints them) ----------------
T_SAT = [0.01] + list(range(5, 101, 5)) + list(range(110, 371, 10))
P_SAT = [1, 2, 5, 10, 20, 50, 75, 100, 125, 150, 200, 300, 400, 500, 600, 800, 1000, 1500, 2000, 3000,
         4000, 5000, 6000, 8000, 10000]                                                         # kPa
P_SUP = [0.1, 0.2, 0.5, 1.0, 2.0, 4.0, 6.0, 10.0]                                               # MPa
T_SUP = [100, 150, 200, 250, 300, 350, 400, 500, 600, 700]                                      # °C


def sat_row(T_K=None, P_Pa=None):
    k = ("T", T_K) if T_K is not None else ("P", P_Pa)
    f = lambda o, q: PS(o, k[0], k[1], "Q", q, W)
    Tc = (f("T", 0) - 273.15)
    P = f("P", 0) / 1e3
    vf, vg = 1 / f("D", 0), 1 / f("D", 1)
    hf, hg = f("H", 0) / 1e3, f("H", 1) / 1e3
    sf, sg = f("S", 0) / 1e3, f("S", 1) / 1e3
    return {"T": round(Tc, 2), "P": float(f"{P:.5g}"), "vf": round(vf, 6), "vg": float(f"{vg:.5g}"),
            "hf": round(hf, 2), "hfg": round(hg - hf, 1), "hg": round(hg, 1),
            "sf": round(sf, 4), "sfg": round(sg - sf, 4), "sg": round(sg, 4)}


SAT_T = [sat_row(T_K=t + 273.15) for t in T_SAT]
SAT_P = [sat_row(P_Pa=p * 1e3) for p in P_SAT]
SUP: dict[float, list[dict]] = {}
for p in P_SUP:
    tsat = PS("T", "P", p * 1e6, "Q", 1, W) - 273.15
    rows = [{"T": "Sat.", "Tnum": round(tsat, 2), "v": float(f"{1 / PS('D', 'P', p * 1e6, 'Q', 1, W):.5g}"),
             "h": round(PS("H", "P", p * 1e6, "Q", 1, W) / 1e3, 1), "s": round(PS("S", "P", p * 1e6, "Q", 1, W) / 1e3, 4)}]
    for t in T_SUP:
        if t <= tsat:
            continue
        T = t + 273.15
        rows.append({"T": t, "Tnum": t, "v": float(f"{1 / PS('D', 'T', T, 'P', p * 1e6, W):.5g}"),
                     "h": round(PS("H", "T", T, "P", p * 1e6, W) / 1e3, 1), "s": round(PS("S", "T", T, "P", p * 1e6, W) / 1e3, 4)})
    SUP[p] = rows


# ---------------- interpolation exactly as on paper ----------------
def lin(x0, x1, y0, y1, x):
    return y0 + (x - x0) / (x1 - x0) * (y1 - y0)


def interp_col(rows, key_x, x, key_y):
    for a, b in zip(rows, rows[1:]):
        if a[key_x] <= x <= b[key_x]:
            return lin(a[key_x], b[key_x], a[key_y], b[key_y], x)
    raise ValueError(f"{x} outside table")


def sup(p, t, key):
    return interp_col(SUP[p], "Tnum", t, key)


def sup_2d(p, t, key):
    lo = max(q for q in P_SUP if q <= p)
    hi = min(q for q in P_SUP if q >= p)
    a, b = sup(lo, t, key), sup(hi, t, key)
    return a if lo == hi else lin(lo, hi, a, b, p)


def sup_inv(p, key, val, out="Tnum"):
    return interp_col(SUP[p], key, val, out)


# ---------------- questions ----------------
Q: list[dict] = []


def add(text, value, units, exact, kind="rel"):
    gap = abs(exact - value)
    if kind == "abs":
        tol = {"tol_abs": round(max(0.01, 1.5 * gap), 4)}
    else:
        tol = {"tol_rel": round(max(0.005, 1.5 * gap / abs(value)), 4)}
    Q.append({"id": f"TB-{len(Q) + 1:02d}", "tier": "textbook", "attach_pdf": "textbook/steam_tables.pdf",
              "question": "Using the attached steam tables (interpolate as needed), " + text,
              "question_plain": text[0].upper() + text[1:],
              "answer": {"value": round(value, 6), "units": units}, **tol,
              "exact_iapws95": round(exact, 6), "mcp_overlap": True, "verified": True,
              "truth_source": "linear interpolation in the attached tables (IAPWS-95 values, rounded as printed)",
              "verification": f"table interpolation {value:.6g}; exact IAPWS-95 {exact:.6g}"})


def ex(o, *spec):
    return PS(o, *spec, W)


add("what is the saturation pressure of water at 37 °C?", interp_col(SAT_T, "T", 37, "P"), "kPa",
    ex("P", "T", 310.15, "Q", 0) / 1e3)
add("what is the enthalpy of saturated water vapor at 37 °C?", interp_col(SAT_T, "T", 37, "hg"), "kJ/kg",
    ex("H", "T", 310.15, "Q", 1) / 1e3)
add("what is the entropy of saturated liquid water at 143 °C?", interp_col(SAT_T, "T", 143, "sf"), "kJ/(kg*K)",
    ex("S", "T", 416.15, "Q", 0) / 1e3)
add("what is the saturation temperature of water at 175 kPa?", interp_col(SAT_P, "P", 175, "T"), "degC",
    ex("T", "P", 175e3, "Q", 0) - 273.15)
add("what is the enthalpy of vaporization of water at 350 kPa?", interp_col(SAT_P, "P", 350, "hfg"), "kJ/kg",
    (ex("H", "P", 350e3, "Q", 1) - ex("H", "P", 350e3, "Q", 0)) / 1e3)
add("what is the specific volume of saturated water vapor at 82 °C?", interp_col(SAT_T, "T", 82, "vg"), "m^3/kg",
    1 / ex("D", "T", 355.15, "Q", 1))
add("what is the enthalpy of saturated liquid water at 4500 kPa?", interp_col(SAT_P, "P", 4500, "hf"), "kJ/kg",
    ex("H", "P", 4.5e6, "Q", 0) / 1e3)
sf, sfg = interp_col(SAT_P, "P", 250, "sf"), interp_col(SAT_P, "P", 250, "sfg")
add("a wet steam mixture at 250 kPa has an entropy of 6.2 kJ/(kg·K). What is its quality?", (6.2 - sf) / sfg,
    "dimensionless", ex("Q", "P", 250e3, "S", 6200), kind="abs")
hf, hfg = interp_col(SAT_T, "T", 123, "hf"), interp_col(SAT_T, "T", 123, "hfg")
add("what is the enthalpy of a wet steam mixture at 123 °C with quality 0.85?", hf + 0.85 * hfg, "kJ/kg",
    ex("H", "T", 396.15, "Q", 0.85) / 1e3)
add("what is the enthalpy of superheated steam at 0.5 MPa and 275 °C?", sup(0.5, 275, "h"), "kJ/kg",
    ex("H", "T", 548.15, "P", 0.5e6) / 1e3)
add("what is the specific volume of superheated steam at 1.0 MPa and 320 °C?", sup(1.0, 320, "v"), "m^3/kg",
    1 / ex("D", "T", 593.15, "P", 1e6))
add("what is the entropy of superheated steam at 3.0 MPa and 375 °C?", sup_2d(3.0, 375, "s"), "kJ/(kg*K)",
    ex("S", "T", 648.15, "P", 3e6) / 1e3)
add("what is the enthalpy of superheated steam at 1.4 MPa and 260 °C?", sup_2d(1.4, 260, "h"), "kJ/kg",
    ex("H", "T", 533.15, "P", 1.4e6) / 1e3)
add("superheated steam at 2.0 MPa has an enthalpy of 3100 kJ/kg. What is its temperature?",
    sup_inv(2.0, "h", 3100), "degC", ex("T", "P", 2e6, "H", 3.1e6) - 273.15)
add("superheated steam at 0.5 MPa has an entropy of 7.4 kJ/(kg·K). What is its temperature?",
    sup_inv(0.5, "s", 7.4), "degC", ex("T", "P", 0.5e6, "S", 7400) - 273.15)
add("what is the specific volume of superheated steam at 0.2 MPa and 165 °C?", sup(0.2, 165, "v"), "m^3/kg",
    1 / ex("D", "T", 438.15, "P", 0.2e6))
s1, h1 = sup(4.0, 450, "s"), sup(4.0, 450, "h")
r = next(x for x in SAT_P if x["P"] == 200)
x2 = (s1 - r["sf"]) / r["sfg"]
s_ex = ex("S", "T", 723.15, "P", 4e6)
add("steam at 4 MPa and 450 °C expands isentropically to 0.2 MPa. What is the enthalpy at the exit?",
    r["hf"] + x2 * r["hfg"], "kJ/kg", ex("H", "P", 0.2e6, "S", s_ex) / 1e3)
r1 = next(x for x in SAT_P if x["P"] == 1500)
r2 = next(x for x in SAT_P if x["P"] == 150)
add("saturated liquid water at 1500 kPa is throttled to 150 kPa. What is the quality after the valve?",
    (r1["hf"] - r2["hf"]) / r2["hfg"], "dimensionless",
    ex("Q", "P", 150e3, "H", ex("H", "P", 1.5e6, "Q", 0)), kind="abs")
h_in, s_in = sup(6.0, 525, "h"), sup(6.0, 525, "s")
r3 = next(x for x in SAT_P if x["P"] == 10)
hs = r3["hf"] + (s_in - r3["sf"]) / r3["sfg"] * r3["hfg"]
s6 = ex("S", "T", 798.15, "P", 6e6)
add("steam enters a turbine at 6 MPa and 525 °C and leaves at 10 kPa; the isentropic efficiency is 85%. "
    "What is the specific work output?", 0.85 * (h_in - hs), "kJ/kg",
    0.85 * (ex("H", "T", 798.15, "P", 6e6) - ex("H", "P", 1e4, "S", s6)) / 1e3)
add("what is the saturation temperature of water at 2500 kPa?", interp_col(SAT_P, "P", 2500, "T"), "degC",
    ex("T", "P", 2.5e6, "Q", 0) - 273.15)


# ---------------- PDF ----------------
def build_pdf() -> None:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    PDF.parent.mkdir(parents=True, exist_ok=True)
    st = getSampleStyleSheet()
    style = TableStyle([("FONTSIZE", (0, 0), (-1, -1), 7), ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                        ("BACKGROUND", (0, 0), (-1, 1), colors.whitesmoke), ("ALIGN", (0, 0), (-1, -1), "RIGHT")])
    els = [Paragraph("Appendix A. Properties of Water", st["Title"]),
           Paragraph("Values from the IAPWS-95 formulation. Reference state: u = 0 and s = 0 for saturated liquid "
                     "at the triple point.", st["Normal"]), Spacer(1, 8)]

    def sat_table(title, rows, first):
        hdr = [first, "Sat. press." if first.startswith("Temp") else "Sat. temp.", "v_f", "v_g", "h_f", "h_fg", "h_g",
               "s_f", "s_fg", "s_g"]
        units = ["°C" if first.startswith("Temp") else "kPa", "kPa" if first.startswith("Temp") else "°C",
                 "m³/kg", "m³/kg", "kJ/kg", "kJ/kg", "kJ/kg", "kJ/kg·K", "kJ/kg·K", "kJ/kg·K"]
        data = [hdr, units]
        for r in rows:
            a, b = (r["T"], r["P"]) if first.startswith("Temp") else (r["P"], r["T"])
            data.append([a, b, f"{r['vf']:.6f}", r["vg"], f"{r['hf']:.2f}", f"{r['hfg']:.1f}", f"{r['hg']:.1f}",
                         f"{r['sf']:.4f}", f"{r['sfg']:.4f}", f"{r['sg']:.4f}"])
        return [Paragraph(title, st["Heading2"]), Table(data, repeatRows=2, style=style)]

    els += sat_table("Table A-1. Saturated water: temperature table", SAT_T, "Temp.")
    els += [PageBreak()] + sat_table("Table A-2. Saturated water: pressure table", SAT_P, "Press.")
    els += [PageBreak(), Paragraph("Table A-3. Superheated water vapor", st["Heading2"])]
    for i in range(0, len(P_SUP), 2):
        pair = P_SUP[i:i + 2]
        hdr = []
        unit = []
        for p in pair:
            tsat = SUP[p][0]["Tnum"]
            hdr += [f"P = {p:g} MPa (Tsat = {tsat:.2f} °C)", "", "", ""]
            unit += ["T, °C", "v, m³/kg", "h, kJ/kg", "s, kJ/kg·K"]
        n = max(len(SUP[p]) for p in pair)
        data = [hdr, unit]
        for k in range(n):
            row = []
            for p in pair:
                r = SUP[p][k] if k < len(SUP[p]) else None
                row += [r["T"], r["v"], f"{r['h']:.1f}", f"{r['s']:.4f}"] if r else ["", "", "", ""]
            data.append(row)
        t = Table(data, style=style)
        t.setStyle(TableStyle([("SPAN", (0, 0), (3, 0)), ("SPAN", (4, 0), (7, 0)) if len(pair) == 2 else ("SPAN", (0, 0), (3, 0))]))
        els += [t, Spacer(1, 10)]
    SimpleDocTemplate(str(PDF), pagesize=letter, title="Appendix A. Properties of Water").build(els)


if __name__ == "__main__":
    build_pdf()
    OUT.write_text(yaml.safe_dump({"version": 1, "generated_by": "bench/questions/build_textbook.py",
                                   "questions": Q}, sort_keys=False, allow_unicode=True, width=110))
    print(f"wrote {PDF} ({PDF.stat().st_size // 1024} KB) and {len(Q)} questions to {OUT}")
    for q in Q:
        print(f"  {q['id']} {q['answer']['value']:>12.6g} {q['answer']['units']:10} exact {q['exact_iapws95']:<12.6g} "
              f"{q.get('tol_rel') or ('abs', q.get('tol_abs'))}")
