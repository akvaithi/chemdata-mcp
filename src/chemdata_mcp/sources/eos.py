"""Cubic equations of state (Peng-Robinson, SRK) and ideal-solution mixtures via thermo.

These are models, not data: results are labelled `estimated` and carry the
critical constants that went in, so an agent can see what drove the answer.
"""
from __future__ import annotations

from typing import Any

from ..provenance import Value, no_data, sig
from . import thermo_lib


def cubic(identifier: str, T: float, P: float, model: str = "PR") -> dict[str, Any]:
    from thermo.eos import PR, SRK
    rec = thermo_lib.resolve(identifier)
    if rec is None:
        return no_data("eos", f"could not identify compound '{identifier}'")
    cas = rec["CAS"]
    Tc = thermo_lib.get_constant(cas, "critical_temperature")
    Pc = thermo_lib.get_constant(cas, "critical_pressure")
    om = thermo_lib.get_constant(cas, "acentric_factor")
    if "no_data" in (Tc.get("status"), Pc.get("status"), om.get("status")):
        return no_data("eos", "missing a critical constant or acentric factor", inputs=[Tc, Pc, om])
    cls = {"PR": PR, "SRK": SRK}.get(model.upper())
    if cls is None:
        return no_data("eos", "model must be PR or SRK")
    e = cls(Tc=Tc["value"], Pc=Pc["value"], omega=om["value"], T=T, P=P)
    src = f"thermo:{model.upper()}"
    cit = {"PR": "Peng & Robinson, Ind. Eng. Chem. Fundam. 15 (1976) 59, via thermo",
           "SRK": "Soave, Chem. Eng. Sci. 27 (1972) 1197, via thermo"}[model.upper()]
    roots = {}
    for tag in ("l", "g"):
        Z = getattr(e, f"Z_{tag}", None)
        if Z is not None:
            V = getattr(e, f"V_{tag}")
            roots["liquid" if tag == "l" else "vapor"] = {
                "Z": Value("Z", sig(Z), "dimensionless", src, cit, status="estimated").to_dict(),
                "molar_volume": Value("molar_volume", sig(V), "m^3/mol", src, cit, status="estimated").to_dict(),
                "density": Value("density", sig(rec["MW"] / 1000 / V), "kg/m^3", src, cit, status="estimated").to_dict(),
            }
    stable = "liquid" if e.phase == "l" else "vapor" if e.phase == "g" else "two roots (check fugacities)"
    return {"compound": rec["name"], "model": model.upper(), "conditions": {"T_K": T, "P_Pa": P},
            "stable_phase": stable, "roots": roots,
            "inputs": {"Tc": Tc, "Pc": Pc, "omega": om}}


def mixture(components: list[str], mole_fractions: list[float], T: float | None,
            P: float | None = None) -> dict[str, Any]:
    from thermo import Mixture
    if len(components) != len(mole_fractions):
        return no_data("mixture", "components and mole_fractions must be the same length")
    if abs(sum(mole_fractions) - 1) > 1e-6:
        return no_data("mixture", f"mole fractions sum to {sum(mole_fractions)}, not 1")
    recs = [thermo_lib.resolve(c) for c in components]
    if any(r is None for r in recs):
        bad = [c for c, r in zip(components, recs) if r is None]
        return no_data("mixture", f"could not identify: {bad}")
    if T is None and P is None:
        return no_data("mixture", "give T (for bubble/dew pressures), P (for bubble/dew temperatures), or both")
    from . import coolprop_src
    ref = coolprop_src.mixture_state([r["CAS"] for r in recs], mole_fractions, T, P)
    if ref and "error" not in ref:
        out = {"components": [r["name"] for r in recs], "mole_fractions": mole_fractions,
               "conditions": {"T_K": T, "P_Pa": P}, **ref}
        if ref.get("phase") == "liquid":
            _liquid_data(recs, mole_fractions, T, P, out["properties"])
        return out
    fallback_note = (ref or {}).get("error") or ("no reference mixture model for these components "
                                                 "(a reference EOS or binary parameters are missing)")
    # Fallback. With only P (or only T) given, report just the bubble/dew temperatures (pressures);
    # the placeholder state used to build the object doesn't affect those.
    only = "P" if T is None else "T" if P is None else None
    try:
        m = Mixture([r["CAS"] for r in recs], zs=mole_fractions,
                    T=298.15 if T is None else T, P=101325 if P is None else P)
    except Exception as e:  # noqa: BLE001
        return no_data("mixture", f"thermo could not evaluate this mixture: {e}")
    src = "thermo:Mixture"
    cit = "thermo Mixture object: default mixing rules and property methods (Bell et al.)"
    out = {"components": [r["name"] for r in recs], "mole_fractions": mole_fractions,
           "conditions": {"T_K": T, "P_Pa": P}, "phase": None if only else m.phase, "properties": {},
           "notes": ["Mixture properties use thermo default mixing rules; bubble and dew points assume an ideal solution (Raoult), so strongly "
                     "non-ideal systems (e.g. ethanol-water) can be off by several K. Mixture viscosity and thermal conductivity "
                     "from these rules can be off by tens of percent for associating liquids (glycol-water, alcohol-water). "
                     "Treat every value as an engineering estimate.",
                     f"Used this estimate because: {fallback_note}."]}
    fields = [("density", "rho", "kg/m^3"), ("cp", "Cp", "J/(kg*K)"), ("viscosity", "mu", "Pa*s"),
              ("thermal_conductivity", "k", "W/(m*K)"), ("bubble_point_T", "Tbubble", "K"), ("dew_point_T", "Tdew", "K"),
              ("bubble_point_P", "Pbubble", "Pa"), ("dew_point_P", "Pdew", "Pa")]
    if only == "P":
        fields = [f for f in fields if f[0] in ("bubble_point_T", "dew_point_T")]
    elif only == "T":
        fields = [f for f in fields if f[0] in ("bubble_point_P", "dew_point_P")]
    for name, attr, units in fields:
        try:
            v = getattr(m, attr)
        except Exception:
            v = None
        out["properties"][name] = (Value(name, sig(v), units, src, cit, status="estimated").to_dict()
                                   if isinstance(v, (int, float)) else no_data(name, "not computed"))
    if not only and m.phase == "l":
        _liquid_data(recs, mole_fractions, T, P, out["properties"])
    return out


def _liquid_data(recs: list[dict], zs: list[float], T: float, P: float, props: dict[str, Any]) -> None:
    """Measured data first, then validated estimates, for liquid binaries near ambient pressure.
    Replaces default-rule values in place; leaves everything else alone."""
    if len(recs) != 2 or T is None or P is None or P > 1e6:
        return
    from thermo import ThermalConductivityLiquid, ViscosityLiquid
    from . import mixture_data
    cas = [r["CAS"] for r in recs]
    for prop in ("density", "viscosity", "thermal_conductivity"):
        m = mixture_data.measured(cas, zs, T, prop)
        if m and "outside" not in m:
            props[prop] = m
            continue
        if prop == "density":
            continue
        try:
            cls = ViscosityLiquid if prop == "viscosity" else ThermalConductivityLiquid
            pure = [cls(CASRN=c).T_dependent_property(T) for c in cas]
        except Exception:
            continue
        if not all(pure):
            continue
        est = mixture_data.estimate(cas, zs, [r["MW"] for r in recs], prop, pure)
        if est is None:
            continue
        if m and "outside" in m:
            est.setdefault("notes", []).append(f"Measured data for this binary covers {m['outside']}; this state "
                                               "is outside it, so an estimate is given instead.")
        props[prop] = est
