"""Pure-component properties from Caleb Bell's `thermo` / `chemicals` (MIT).

These libraries bundle many tabulated sources (IUPAC, CRC, NIST WebBook, Yaws,
Perry's DIPPR correlations, CoolProp fits, ...). We pick thermo's ranked method,
report the spread across the other *data* methods as an uncertainty proxy, and
refuse to answer outside a correlation's fitted temperature range unless the
caller explicitly allows extrapolation.
"""
from __future__ import annotations

import warnings
from functools import lru_cache
from typing import Any

import chemicals
from chemicals import critical, phase_change, acentric, reaction
from chemicals.identifiers import search_chemical

from ..provenance import Value, no_data, sig, spread

warnings.filterwarnings("ignore")

# Method codes that are *estimates* (group contribution / corresponding states),
# not measured or evaluated data. Reported, but flagged and kept out of the spread.
ESTIMATES = {
    "JOBACK", "WILSON_JASPERSON", "ACENTRIC_DEFINITION", "PSRK", "LEE_KESLER_PSAT",
    "AMBROSE_WALTON", "SANJARI", "EDALAT", "BOILING_CRITICAL", "EOS",
    "DUTT_PRASAD", "LETSOU_STIEL", "PRZEDZIECKI_SRIDHAR", "LUCAS_GAS", "STIEL_THODOS",
    "GHARAGHEIZI", "GHARAGHEIZI_L", "GHARAGHEIZI_G", "BAHADORI_L", "BAHADORI_G",
    "LAKSHMI_PRASAD", "NICOLA", "NICOLA_ORIGINAL", "SATO_RIEDEL", "SHEFFY_JOHNSON",
    "CHUNG", "ELI_HANLEY", "BHIRUD_NORMAL", "CAMPBELL_THODOS", "YEN_WOODS_SAT",
    "RACKETT", "YAMADA_GUNN", "TOWNSEND_HALES", "HTCOSTALD", "COSTALD",
    "DADGOSTAR_SHAW", "ROWLINSON_BONDI", "ROWLINSON_POLING", "LASTOVKA_SHAW",
    "ALIBAKHSHI", "CHEN", "CLAPEYRON", "LIU", "MORGAN_KOBAYASHI", "PITZER", "RIEDEL",
    "VELASCO", "VETERE", "SIVARAMAN_MAGEE_KOBAYASHI", "BROCK_BIRD", "PITZER_SIGMA",
    "SASTRI_RAO", "ZUO_STENBY", "HAKIM_STEINBERG_STIEL", "MIQUEU", "Aleem",
    "MMSNM0", "BENSON", "POLING_CONST", "TRC_CONSTANT", "DIPPR_9B", "GHARAGHEIZI_G",
}

CITATIONS = {
    "IUPAC": "IUPAC critical-property evaluations (Ambrose, Young et al.), via chemicals",
    "CRC": "CRC Handbook of Chemistry and Physics, via chemicals",
    "CRC_ORG": "CRC Handbook (organic compounds), via chemicals",
    "HEOS": "CoolProp Helmholtz-energy reference equation of state, via chemicals",
    "HEOS_FIT": "Fit to CoolProp reference EOS, via thermo",
    "REFPROP_FIT": "Fit to NIST REFPROP output, via thermo",
    "COOLPROP": "CoolProp reference EOS, via thermo",
    "WEBBOOK": "NIST Chemistry WebBook (SRD 69), via chemicals",
    "ANTOINE_WEBBOOK": "NIST WebBook Antoine coefficients, via thermo",
    "YAWS": "Yaws' Handbook of Thermodynamic and Physical Properties, via chemicals",
    "PSRK": "PSRK parameter table (Horstmann et al. 2005), via chemicals",
    "PINAMARTINES": "Pina-Martins et al. critical property compilation, via chemicals",
    "DIPPR_PERRY_8E": "Perry's Chemical Engineers' Handbook 8th ed. (DIPPR correlations), via thermo",
    "VDI_PPDS": "VDI Heat Atlas PPDS correlations, via thermo",
    "VDI_TABULAR": "VDI Heat Atlas tabulated data, via thermo",
    "WAGNER_MCGARRY": "Wagner equation, McGarry coefficients, via thermo",
    "WAGNER_POLING": "Wagner equation, Poling et al. (Properties of Gases and Liquids), via thermo",
    "ANTOINE_POLING": "Antoine equation, Poling et al., via thermo",
    "LANDOLT": "Landolt-Börnstein Antoine data, via thermo",
    "ATCT_G": "Active Thermochemical Tables (ATcT), via chemicals",
    "API_TDB_G": "API Technical Data Book, via chemicals",
    "TRC": "TRC Thermodynamic Tables, via chemicals",
    "COMMON_CHEMISTRY": "CAS Common Chemistry, via chemicals",
    "WIKIDATA": "Wikidata, via chemicals",
    "OPEN_NTBKM": "Open Notebook Science melting point data, via chemicals",
    "CRCSTD": "CRC Handbook standard-state value, via thermo",
    "JASPER": "Jasper (1972) surface tension correlations, via thermo",
    "REFPROP": "NIST REFPROP surface tension correlation, via thermo",
    "JOBACK": "Joback group-contribution ESTIMATE",
}


def cite(method: str) -> str:
    base = CITATIONS.get(method, f"thermo/chemicals method {method}")
    return base + (" (estimation method)" if method in ESTIMATES and "ESTIMATE" not in base else "")


# ---------------------------------------------------------------------------
# Identifiers
# ---------------------------------------------------------------------------

@lru_cache(maxsize=2048)
def resolve(identifier: str) -> dict[str, Any] | None:
    """Name, CAS, SMILES, InChI or formula -> canonical record (offline database)."""
    try:
        r = search_chemical(identifier.strip())
    except Exception:
        return None
    return {
        "name": r.common_name,
        "iupac_name": r.iupac_name,
        "CAS": r.CASs,
        "formula": r.formula,
        "smiles": r.smiles,
        "InChIKey": r.InChI_key,
        "MW": r.MW,
        "source": "chemicals:identifiers",
        "citation": "chemicals identifier database (PubChem-derived), Bell et al.",
    }


@lru_cache(maxsize=512)
def _chemical(cas: str):
    from thermo import Chemical
    return Chemical(cas)


# ---------------------------------------------------------------------------
# Constants (temperature-independent)
# ---------------------------------------------------------------------------

CONSTANTS: dict[str, tuple[Any, Any, str]] = {
    "critical_temperature": (critical.Tc, critical.Tc_methods, "K"),
    "critical_pressure": (critical.Pc, critical.Pc_methods, "Pa"),
    "critical_volume": (critical.Vc, critical.Vc_methods, "m^3/mol"),
    "acentric_factor": (acentric.omega, acentric.omega_methods, "dimensionless"),
    "normal_boiling_point": (phase_change.Tb, phase_change.Tb_methods, "K"),
    "melting_point": (phase_change.Tm, phase_change.Tm_methods, "K"),
    "enthalpy_of_formation_gas": (reaction.Hfg, reaction.Hfg_methods, "J/mol"),
}

# (thermo Chemical attribute, SI units, saturation-type property bounded by Tc?)
T_DEPENDENT: dict[str, tuple[str, str, bool]] = {
    "vapor_pressure": ("VaporPressure", "Pa", True),
    "enthalpy_of_vaporization": ("EnthalpyVaporization", "J/mol", True),
    "surface_tension": ("SurfaceTension", "N/m", True),
    "heat_capacity_gas": ("HeatCapacityGas", "J/(mol*K)", False),
    "heat_capacity_liquid": ("HeatCapacityLiquid", "J/(mol*K)", False),
    "viscosity_liquid": ("ViscosityLiquid", "Pa*s", False),
    "viscosity_gas": ("ViscosityGas", "Pa*s", False),
    "thermal_conductivity_liquid": ("ThermalConductivityLiquid", "W/(m*K)", False),
    "thermal_conductivity_gas": ("ThermalConductivityGas", "W/(m*K)", False),
    "molar_volume_liquid": ("VolumeLiquid", "m^3/mol", False),
}

ALIASES = {
    "tc": "critical_temperature", "pc": "critical_pressure", "vc": "critical_volume",
    "omega": "acentric_factor", "tb": "normal_boiling_point", "boiling_point": "normal_boiling_point",
    "tm": "melting_point", "hf": "enthalpy_of_formation_gas", "psat": "vapor_pressure",
    "hvap": "enthalpy_of_vaporization", "cp_gas": "heat_capacity_gas", "cpg": "heat_capacity_gas",
    "cp_liquid": "heat_capacity_liquid", "cpl": "heat_capacity_liquid",
    "mu_liquid": "viscosity_liquid", "mul": "viscosity_liquid", "mu_gas": "viscosity_gas",
    "k_liquid": "thermal_conductivity_liquid", "k_gas": "thermal_conductivity_gas",
    "sigma": "surface_tension", "vl": "molar_volume_liquid", "density_liquid": "density_liquid",
    "mw": "molecular_weight", "molar_mass": "molecular_weight",
}

PROPERTIES = sorted(set(CONSTANTS) | set(T_DEPENDENT) | {"density_liquid", "molecular_weight"})


def canonical(prop: str) -> str:
    p = prop.strip().lower().replace(" ", "_").replace("-", "_")
    return ALIASES.get(p, p)


def get_constant(cas: str, prop: str, method: str | None = None) -> dict[str, Any]:
    fn, methods_fn, units = CONSTANTS[prop]
    methods = list(methods_fn(cas) or [])
    if not methods:
        return no_data(prop, "no tabulated or estimated value in thermo/chemicals for this compound", CAS=cas)
    chosen = method if method in methods else methods[0]
    val = fn(cas, method=chosen)
    if val is None:
        return no_data(prop, f"method {chosen} returned nothing", CAS=cas)
    data_vals = {}
    for m in methods:
        if m in ESTIMATES:
            continue
        try:
            v = fn(cas, method=m)
        except Exception:
            v = None
        if v is not None:
            data_vals[m] = v
    out = Value(
        quantity=prop, value=sig(val), units=units, source=f"thermo:{chosen}",
        citation=cite(chosen), status="estimated" if chosen in ESTIMATES else "ok",
        uncertainty=spread(data_vals), conditions={"CAS": cas},
    )
    if chosen in ESTIMATES:
        out.notes.append("No measured/evaluated value available; this is a group-contribution or correlation estimate.")
    return out.to_dict()


def get_t_dependent(cas: str, prop: str, T: float, method: str | None = None,
                    allow_extrapolation: bool = False) -> dict[str, Any]:
    attr, units, saturation = T_DEPENDENT[prop]
    chem = _chemical(cas)
    obj = getattr(chem, attr)
    ranked = list(getattr(obj, "ranked_methods", None) or sorted(obj.all_methods))
    ranked = [m for m in ranked if m in obj.all_methods]
    if not ranked:
        return no_data(prop, "no correlation available for this compound", CAS=cas)
    if saturation and chem.Tc and T >= chem.Tc:
        return no_data(prop, f"T = {T:.2f} K is at or above the critical temperature "
                             f"({chem.Tc:.2f} K); a saturation property does not exist there.",
                       CAS=cas, T_K=T, Tc_K=chem.Tc)
    candidates = [method] if method else ranked
    chosen, val, status = None, None, "ok"
    for m in candidates:
        if m not in obj.all_methods:
            continue
        if obj.test_method_validity(T, m):
            chosen = m
            break
    if chosen is None:
        m = candidates[0] if candidates[0] in obj.all_methods else ranked[0]
        lims = obj.T_limits.get(m)
        if not allow_extrapolation:
            return no_data(prop, f"T = {T:.2f} K is outside every available correlation's fitted range",
                           CAS=cas, T_K=T, nearest_method=m,
                           valid_range={"T_min": lims[0], "T_max": lims[1], "units": "K"} if lims else None)
        chosen, status = m, "extrapolated"
    val = obj.calculate(T, chosen)
    if val is None:
        return no_data(prop, f"method {chosen} returned nothing at T = {T} K", CAS=cas)
    data_vals = {}
    for m in obj.all_methods:
        if m in ESTIMATES or not obj.test_method_validity(T, m):
            continue
        try:
            v = obj.calculate(T, m)
        except Exception:
            v = None
        if v is not None and v > 0:
            data_vals[m] = v
    lims = obj.T_limits.get(chosen)
    out = Value(
        quantity=prop, value=sig(val), units=units, source=f"thermo:{chosen}",
        citation=cite(chosen),
        status=status if status != "ok" else ("estimated" if chosen in ESTIMATES else "ok"),
        uncertainty=spread(data_vals),
        valid_range={"T_min": round(lims[0], 3), "T_max": round(lims[1], 3), "units": "K"} if lims else None,
        conditions={"CAS": cas, "T_K": T},
    )
    if attr in ("ViscosityLiquid", "ViscosityGas", "ThermalConductivityLiquid",
                "ThermalConductivityGas", "VolumeLiquid"):
        out.notes.append("Low-pressure (saturation or ~1 bar) value; use state_properties for a T,P state.")
    if status == "extrapolated":
        out.notes.append("Extrapolated beyond the correlation's fitted range; treat as unreliable.")
    return out.to_dict()


def get_property(identifier: str, prop: str, T: float | None = None,
                 method: str | None = None, allow_extrapolation: bool = False) -> dict[str, Any]:
    rec = resolve(identifier)
    if rec is None:
        return no_data(prop, f"could not identify compound '{identifier}'")
    cas = rec["CAS"]
    p = canonical(prop)
    if p == "molecular_weight":
        return Value(p, sig(rec["MW"]), "g/mol", "chemicals:identifiers",
                     "Computed from formula with IUPAC atomic weights, via chemicals",
                     conditions={"CAS": cas}).to_dict()
    if p in CONSTANTS:
        r = get_constant(cas, p, method)
    elif p in T_DEPENDENT or p == "density_liquid":
        if T is None:
            return no_data(p, "temperature-dependent property: supply T", CAS=cas)
        if p == "density_liquid":
            r = get_t_dependent(cas, "molar_volume_liquid", T, method, allow_extrapolation)
            if r.get("status") != "no_data":
                mw = rec["MW"] / 1000.0
                r["quantity"] = "density_liquid"
                r["value"] = sig(mw / r["value"])
                r["units"] = "kg/m^3"
                if "uncertainty" in r:
                    r["uncertainty"]["by_method"] = {k: sig(mw / v) for k, v in r["uncertainty"]["by_method"].items()}
        else:
            r = get_t_dependent(cas, p, T, method, allow_extrapolation)
    else:
        return no_data(prop, "unknown property", known_properties=PROPERTIES)
    r["compound"] = rec["name"]
    return r


def available_methods(identifier: str, prop: str) -> dict[str, Any]:
    rec = resolve(identifier)
    if rec is None:
        return no_data(prop, f"could not identify compound '{identifier}'")
    p = canonical(prop)
    if p in CONSTANTS:
        methods = list(CONSTANTS[p][1](rec["CAS"]) or [])
        return {"property": p, "methods": [{"method": m, "estimate": m in ESTIMATES, "citation": cite(m)} for m in methods]}
    if p in T_DEPENDENT:
        obj = getattr(_chemical(rec["CAS"]), T_DEPENDENT[p][0])
        return {"property": p, "methods": [
            {"method": m, "estimate": m in ESTIMATES, "citation": cite(m),
             "T_range_K": [round(x, 2) for x in obj.T_limits[m]] if m in obj.T_limits else None}
            for m in (obj.ranked_methods or sorted(obj.all_methods)) if m in obj.all_methods]}
    return no_data(prop, "unknown property", known_properties=PROPERTIES)
