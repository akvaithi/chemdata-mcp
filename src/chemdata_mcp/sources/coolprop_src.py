"""State properties at (T, P) from CoolProp's reference equations of state (MIT).

CoolProp covers ~120 pure fluids with high-accuracy Helmholtz EOS, the same
models NIST REFPROP uses for most of them. Outside that set we return no_data
rather than falling back to something weaker without saying so.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import CoolProp.CoolProp as CP

from ..provenance import Value, no_data, sig

OUTPUTS = {
    "density": ("Dmass", "kg/m^3"),
    "molar_density": ("Dmolar", "mol/m^3"),
    "enthalpy": ("Hmass", "J/kg"),
    "entropy": ("Smass", "J/(kg*K)"),
    "cp": ("Cpmass", "J/(kg*K)"),
    "cv": ("Cvmass", "J/(kg*K)"),
    "viscosity": ("viscosity", "Pa*s"),
    "thermal_conductivity": ("conductivity", "W/(m*K)"),
    "speed_of_sound": ("speed_of_sound", "m/s"),
    "compressibility_factor": ("Z", "dimensionless"),
    "prandtl": ("Prandtl", "dimensionless"),
}


@lru_cache(maxsize=1)
def _cas_map() -> dict[str, str]:
    out = {}
    for f in CP.get_global_param_string("FluidsList").split(","):
        try:
            out[CP.get_fluid_param_string(f, "CAS")] = f
        except Exception:
            pass
    return out


def fluid_for(cas: str) -> str | None:
    return _cas_map().get(cas)


def _norm(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum() or ch in "()")


@lru_cache(maxsize=1)
def _alias_map() -> dict[str, str]:
    """Normalized CoolProp fluid name / alias -> CAS. Catches short trade names
    ("D4", "MDM", "R-1233zd(E)", "Novec649") that general databases miss or misread."""
    out: dict[str, str] = {}
    for f in CP.get_global_param_string("FluidsList").split(","):
        try:
            cas = CP.get_fluid_param_string(f, "CAS")
            names = [f] + CP.get_fluid_param_string(f, "aliases").split(",")
        except Exception:
            continue
        for n in names:
            if n.strip():
                out.setdefault(_norm(n), cas)
    return out


def cas_for_name(name: str) -> str | None:
    return _alias_map().get(_norm(name))


def _eos_ref(fluid: str) -> str:
    try:
        return CP.get_fluid_param_string(fluid, "BibTeX-EOS")
    except Exception:
        return ""


def _transport_ref(fluid: str, output: str) -> str:
    key = {"viscosity": "BibTeX-VISCOSITY", "thermal_conductivity": "BibTeX-CONDUCTIVITY",
           "prandtl": "BibTeX-CONDUCTIVITY"}.get(output)
    if not key:
        return ""
    try:
        return CP.get_fluid_param_string(fluid, key)
    except Exception:
        return ""


def _year(ref: str) -> int | None:
    import re
    m = re.search(r"(19|20)\d{2}", ref)
    return int(m.group(0)) if m else None


def state(cas: str, name: str, T: float, P: float | None = None, quality: float | None = None,
          outputs: list[str] | None = None) -> dict[str, Any]:
    fluid = fluid_for(cas)
    if fluid is None:
        return no_data("state", "no CoolProp reference EOS for this compound; "
                                "use get_property for low-pressure correlations", CAS=cas)
    if (P is None) == (quality is None):
        return no_data("state", "give exactly one of P or quality alongside T")
    spec = ("P", P) if P is not None else ("Q", quality)
    try:
        phase = CP.PhaseSI("T", T, spec[0], spec[1], fluid)
    except Exception as e:  # noqa: BLE001
        return no_data("state", f"CoolProp could not evaluate this state: {e}", fluid=fluid)
    tmin = CP.PropsSI("Tmin", fluid)
    tmax = CP.PropsSI("Tmax", fluid)
    pmax = CP.PropsSI("pmax", fluid)
    if T < tmin or T > tmax or (P is not None and P > pmax):
        return no_data("state", "state is outside the EOS validity range", fluid=fluid,
                       valid_range={"T_min": tmin, "T_max": tmax, "P_max": pmax, "units": "K, Pa"})
    citation = f"CoolProp {CP.get_global_param_string('version')} reference EOS for {fluid}"
    ref = _eos_ref(fluid)
    if ref:
        citation += f" ({ref})"
    results = {}
    for o in outputs or list(OUTPUTS):
        if o not in OUTPUTS:
            results[o] = no_data(o, "unknown output", known=list(OUTPUTS))
            continue
        key, units = OUTPUTS[o]
        try:
            v = CP.PropsSI(key, "T", T, spec[0], spec[1], fluid)
            cit = citation
            corr = _transport_ref(fluid, o)
            if corr:
                cit = f"{citation}; {o} correlation: {corr}"
            val = Value(o, sig(v), units, f"CoolProp:HEOS:{fluid}", cit)
            if corr and _year(corr) and _year(corr) < 2010:
                val.notes.append(f"Transport correlation dates from {_year(corr)}; newer reference "
                                 "correlations (as used by NIST REFPROP) may differ by several percent.")
            results[o] = val.to_dict()
        except Exception as e:  # noqa: BLE001
            results[o] = no_data(o, f"not available for this fluid/state ({str(e)[:120]})")
    return {
        "compound": name, "fluid": fluid, "phase": phase,
        "conditions": {"T_K": T, "P_Pa": P, "quality": quality},
        "valid_range": {"T_min": tmin, "T_max": tmax, "P_max": pmax, "units": "K, Pa"},
        "properties": results,
    }


MIX_OUTPUTS = {
    "density": (lambda a: a.rhomass(), "kg/m^3"),
    "compressibility_factor": (lambda a: a.keyed_output(CP.iZ), "dimensionless"),
    "enthalpy": (lambda a: a.hmass(), "J/kg"),
    "entropy": (lambda a: a.smass(), "J/(kg*K)"),
    "cp": (lambda a: a.cpmass(), "J/(kg*K)"),
    "speed_of_sound": (lambda a: a.speed_sound(), "m/s"),
    "molar_mass": (lambda a: a.molar_mass(), "kg/mol"),
}
_PHASES = {0: "liquid", 1: "supercritical", 2: "supercritical_gas", 3: "supercritical_liquid",
           5: "gas", 6: "twophase"}


def _pair_ref(c1: str, c2: str) -> str | None:
    """Citation for the binary interaction parameters, or None if CoolProp has none."""
    for a, b in ((c1, c2), (c2, c1)):
        try:
            ref = CP.get_mixture_binary_pair_data(a, b, "BibTeX")
            if ref:
                return ref
        except Exception:
            continue
    return None


VLE_NOTE = ("Phase-equilibrium results from the multi-fluid model are less accurate than its densities: for "
            "well-fitted binaries (e.g. GERG-2008 natural-gas pairs) bubble and dew pressures typically agree with "
            "measurements within 1-3%, and worse near critical lines or for sparsely measured pairs.")


def _mixstate(fluids: list[str], zs: list[float]):
    A = CP.AbstractState("HEOS", "&".join(fluids))
    A.set_mole_fractions(zs)
    return A


def _envelope(fluids: list[str], zs: list[float]) -> dict[str, Any] | None:
    """Cricondenbar and cricondentherm, or {"traced": False} when the tracer runs away
    (it can report e.g. 84 GPa at 3500 K for CO2/CH4), or None when it fails outright."""
    try:
        E = _mixstate(fluids, zs)
        E.build_phase_envelope("")
        d = E.get_phase_envelope_data()
        i = max(range(len(d.p)), key=lambda k: d.p[k])
        env = {"cricondenbar_Pa": sig(d.p[i]), "cricondenbar_T_K": sig(d.T[i]), "cricondentherm_K": sig(max(d.T))}
    except Exception:
        return None
    pc = max(CP.PropsSI("pcrit", f) for f in fluids)
    tc = max(CP.PropsSI("Tcrit", f) for f in fluids)
    if env["cricondenbar_Pa"] > 3 * pc or env["cricondentherm_K"] > 1.5 * tc:
        return {"traced": False}
    return env


def _vle(fluids, zs, env, src, cit, *, T=None, P=None) -> dict[str, Any]:
    """Bubble and dew points at fixed P (-> T) or fixed T (-> P), each with the composition of the
    incipient other phase. Abstains outside the phase envelope instead of trusting the flash."""
    out: dict[str, Any] = {}
    fixed, unk, units = (("P", "T", "K") if P is not None else ("T", "P", "Pa"))
    for kind, q in (("bubble", 0), ("dew", 1)):
        key = f"{kind}_point_{unk}"
        comp_key = f"{'vapor' if q == 0 else 'liquid'}_composition_at_{kind}_point_{unk}"
        if env is None:
            out[key] = no_data(key, "could not build the phase envelope to check this flash")
            continue
        if env.get("traced") is not False:
            if P is not None and P > env["cricondenbar_Pa"]:
                out[key] = no_data(key, "pressure is above the mixture's cricondenbar: no bubble or dew point "
                                        "exists", phase_envelope=env)
                continue
            if T is not None and T > env["cricondentherm_K"]:
                out[key] = no_data(key, "temperature is above the mixture's cricondentherm: no bubble or dew "
                                        "point exists", phase_envelope=env)
                continue
        try:
            B = _mixstate(fluids, zs)
            B.update(CP.PQ_INPUTS, P, q) if P is not None else B.update(CP.QT_INPUTS, q, T)
            v = B.T() if P is not None else B.p()
            other = B.mole_fractions_vapor() if q == 0 else B.mole_fractions_liquid()
        except Exception as e:  # noqa: BLE001
            out[key] = no_data(key, f"flash did not converge ({str(e)[:100]})")
            continue
        cond = {"P_Pa": P} if P is not None else {"T_K": T}
        val = Value(key, sig(v), units, src, cit, conditions=cond, notes=[VLE_NOTE])
        if env.get("traced") is False:
            val.status = "estimated"
            val.notes.append("The phase envelope could not be traced reliably, so this flash is unchecked: the "
                             "state may be outside the two-phase region, or a solid may form first.")
        if P is not None:                                  # bubble/dew T below a triple point: freeze-out
            frozen = [f for f in fluids if v < CP.PropsSI("Ttriple", f)]
            if frozen:
                val.notes.append(f"Lies below the triple point of {', '.join(frozen)}: that component may freeze "
                                 "out, so the vapor-liquid result can be metastable.")
        out[key] = val.to_dict()
        out[comp_key] = Value(comp_key, {f: sig(y, 5) for f, y in zip(fluids, other)}, "mole fraction",
                              src, cit, status=val.status, conditions=cond).to_dict()
    return out


def mixture_state(cas_list: list[str], zs: list[float], T: float | None, P: float | None) -> dict[str, Any] | None:
    """Multi-fluid Helmholtz mixture model (GERG-2008 / Kunz-Wagner style) when every component
    has a reference EOS and every pair has fitted binary parameters. Returns None otherwise,
    so the caller falls back to a labelled estimate rather than CoolProp's guessed mixing rules.

    With T and P: single-phase properties plus bubble/dew temperatures at P. With T alone:
    bubble/dew pressures at T. Either way, the incipient-phase compositions."""
    fluids = [fluid_for(c) for c in cas_list]
    if any(f is None for f in fluids):
        return None
    pairs = {}
    for i in range(len(cas_list)):
        for j in range(i + 1, len(cas_list)):
            ref = _pair_ref(cas_list[i], cas_list[j])
            if ref is None:
                return None
            pairs[f"{fluids[i]}-{fluids[j]}"] = ref
    src = "CoolProp:HEOS-mixture:" + "&".join(fluids)
    cit = (f"CoolProp {CP.get_global_param_string('version')} multi-fluid Helmholtz mixture model; "
           "binary parameters: " + "; ".join(f"{k} ({v})" for k, v in pairs.items()))
    env = _envelope(fluids, zs)
    props: dict[str, Any] = {}
    phase = None
    if P is not None and T is not None:
        try:
            AS = _mixstate(fluids, zs)
            AS.update(CP.PT_INPUTS, P, T)
        except Exception as e:  # noqa: BLE001
            return {"error": f"CoolProp mixture model could not evaluate this state: {str(e)[:160]}"}
        for o, (fn, units) in MIX_OUTPUTS.items():
            try:
                props[o] = Value(o, sig(fn(AS)), units, src, cit).to_dict()
            except Exception as e:  # noqa: BLE001
                props[o] = no_data(o, f"not available ({str(e)[:100]})")
        try:
            phase = _PHASES.get(AS.phase(), str(AS.phase()))
        except Exception:
            phase = "unknown"
    if P is not None:
        props.update(_vle(fluids, zs, env, src, cit, P=P))
    if T is not None:
        props.update(_vle(fluids, zs, env, src, cit, T=T))
    for o in ("viscosity", "thermal_conductivity"):
        props[o] = no_data(o, "the reference mixture model gives thermodynamic properties only; transport "
                              "properties of mixtures are not provided")
    return {"model": "multi-fluid Helmholtz (reference mixture model)", "fluids": fluids, "phase": phase,
            "properties": props, "binary_parameters": pairs, "phase_envelope": env,
            "notes": ["Densities for well-fitted pairs (GERG-2008 natural-gas components) are typically within "
                      "about 0.1%; other pairs are usually fitted to fewer data.", VLE_NOTE]}


def saturation(cas: str, name: str, T: float | None = None, P: float | None = None) -> dict[str, Any]:
    fluid = fluid_for(cas)
    if fluid is None:
        return no_data("saturation", "no CoolProp reference EOS for this compound", CAS=cas)
    Tc = CP.PropsSI("Tcrit", fluid)
    try:
        if T is not None:
            if T >= Tc:
                return no_data("saturation", f"T is at/above Tc = {Tc:.3f} K", fluid=fluid)
            Psat = CP.PropsSI("P", "T", T, "Q", 0, fluid)
            Tsat = T
        elif P is not None:
            Tsat = CP.PropsSI("T", "P", P, "Q", 0, fluid)
            Psat = P
        else:
            return no_data("saturation", "give T or P")
        hl = CP.PropsSI("Hmass", "T", Tsat, "Q", 0, fluid)
        hv = CP.PropsSI("Hmass", "T", Tsat, "Q", 1, fluid)
        rl = CP.PropsSI("Dmass", "T", Tsat, "Q", 0, fluid)
        rv = CP.PropsSI("Dmass", "T", Tsat, "Q", 1, fluid)
    except Exception as e:  # noqa: BLE001
        return no_data("saturation", f"CoolProp could not evaluate: {e}", fluid=fluid)
    src = f"CoolProp:HEOS:{fluid}"
    cit = f"CoolProp reference EOS for {fluid} ({_eos_ref(fluid)})"
    return {
        "compound": name, "fluid": fluid,
        "T_sat": Value("T_sat", sig(Tsat), "K", src, cit).to_dict(),
        "P_sat": Value("P_sat", sig(Psat), "Pa", src, cit).to_dict(),
        "enthalpy_of_vaporization": Value("enthalpy_of_vaporization", sig(hv - hl), "J/kg", src, cit).to_dict(),
        "density_liquid": Value("density_liquid", sig(rl), "kg/m^3", src, cit).to_dict(),
        "density_vapor": Value("density_vapor", sig(rv), "kg/m^3", src, cit).to_dict(),
    }
