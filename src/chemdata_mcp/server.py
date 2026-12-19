"""chemdata-mcp server.

Every tool returns values with units, source, citation and (where it exists) an
uncertainty and validity range. When the data isn't there, tools say `no_data`
with a reason. Agents should report that rather than estimate around it.
"""
from __future__ import annotations

import os
from typing import Any

from mcp.server.mcpserver import MCPServer

from . import units
from .provenance import no_data
from .sources import coolprop_src, eos, interp, pubchem, thermo_lib

mcp = MCPServer(
    "chemdata",
    instructions=(
        "Sourced chemical-engineering property data. Every value carries units, source and "
        "citation. If a tool returns status 'no_data', report that the value is unavailable "
        "instead of guessing. 'estimated' means a model or group-contribution method, not "
        "measured data. 'extrapolated' means outside a correlation's fitted range. Quote the "
        "source when you use a value. Temperatures default to K and pressures to Pa; pass "
        "T_units / P_units (e.g. 'degC', 'bar', 'psi') to use others."
    ),
)



def _resolve(identifier: str) -> dict[str, Any] | None:
    # CoolProp's own fluid names/aliases first: short trade names like "D4" or "MDM"
    # are otherwise missed, or worse, matched to an unrelated compound.
    cas = coolprop_src.cas_for_name(identifier)
    if cas:
        rec = thermo_lib.resolve(cas)
        if rec:
            return {**rec, "matched_via": f"CoolProp fluid name '{coolprop_src.fluid_for(cas)}'"}
    return thermo_lib.resolve(identifier) or pubchem.lookup(identifier)


def _T(T: float | None, T_units: str) -> float | None:
    return None if T is None else units.to_K(T, T_units)


def _P(P: float | None, P_units: str) -> float | None:
    return None if P is None else units.to_Pa(P, P_units)


@mcp.tool()
def resolve_compound(identifier: str) -> dict[str, Any]:
    """Identify a compound from a name, CAS number, SMILES, InChI or formula.

    Returns the canonical name, CAS, formula, SMILES, InChIKey and molecular weight.
    Uses an offline database first, then PubChem.
    """
    rec = _resolve(identifier)
    return rec if rec else no_data("compound", f"could not identify '{identifier}'")


@mcp.tool()
def get_property(compound: str, property: str, T: float | None = None, T_units: str = "K",
                 method: str | None = None, allow_extrapolation: bool = False) -> dict[str, Any]:
    """Get one pure-component property, with source, citation and method spread.

    Constants: critical_temperature, critical_pressure, critical_volume, acentric_factor,
    normal_boiling_point, melting_point, enthalpy_of_formation_gas, molecular_weight.
    T-dependent (need T): vapor_pressure, enthalpy_of_vaporization, surface_tension,
    heat_capacity_gas, heat_capacity_liquid, viscosity_liquid, viscosity_gas,
    thermal_conductivity_liquid, thermal_conductivity_gas, molar_volume_liquid, density_liquid.
    Values are SI. Outside a correlation's fitted range the tool returns no_data unless
    allow_extrapolation is true. `uncertainty.by_method` lists what other sources say.
    """
    rec = _resolve(compound)
    if rec and rec.get("CAS"):
        compound = rec["CAS"]
    if rec is None:
        pc = pubchem.lookup(compound)
        if pc and pc.get("CAS"):
            compound = pc["CAS"]
    return thermo_lib.get_property(compound, property, _T(T, T_units), method, allow_extrapolation)


@mcp.tool()
def list_methods(compound: str, property: str) -> dict[str, Any]:
    """List every data source/method available for a compound's property, with citations
    and fitted temperature ranges. Use it to pick a specific `method` in get_property."""
    return thermo_lib.available_methods(compound, property)


@mcp.tool()
def state_properties(compound: str, T: float, P: float | None = None, quality: float | None = None,
                     T_units: str = "K", P_units: str = "Pa",
                     outputs: list[str] | None = None) -> dict[str, Any]:
    """Thermodynamic and transport properties at a state (T and P, or T and vapor quality 0-1)
    from CoolProp reference equations of state (high accuracy, ~120 fluids).

    outputs (default all): density, molar_density, enthalpy, entropy, cp, cv, viscosity,
    thermal_conductivity, speed_of_sound, compressibility_factor, prandtl. Mass-based SI.
    Enthalpy/entropy use CoolProp's default reference state for the fluid.
    """
    rec = _resolve(compound)
    if rec is None or not rec.get("CAS"):
        return no_data("state", f"could not identify '{compound}'")
    return coolprop_src.state(rec["CAS"], rec["name"], _T(T, T_units), _P(P, P_units), quality, outputs)


@mcp.tool()
def saturation_properties(compound: str, T: float | None = None, P: float | None = None,
                          T_units: str = "K", P_units: str = "Pa") -> dict[str, Any]:
    """Saturation state from a CoolProp reference EOS: give T (get Psat) or P (get Tsat).
    Also returns enthalpy of vaporization (J/kg) and saturated liquid/vapor densities."""
    rec = _resolve(compound)
    if rec is None or not rec.get("CAS"):
        return no_data("saturation", f"could not identify '{compound}'")
    return coolprop_src.saturation(rec["CAS"], rec["name"], _T(T, T_units), _P(P, P_units))


@mcp.tool()
def cubic_eos(compound: str, T: float, P: float, model: str = "PR",
              T_units: str = "K", P_units: str = "Pa") -> dict[str, Any]:
    """Peng-Robinson or SRK for a pure compound: compressibility factor, molar volume and
    density for each real root, with the critical constants used. A model estimate."""
    return eos.cubic(compound, _T(T, T_units), _P(P, P_units), model)


@mcp.tool()
def mixture_properties(components: list[str], mole_fractions: list[float], T: float | None = None,
                       P: float | None = None, T_units: str = "K", P_units: str = "Pa") -> dict[str, Any]:
    """Mixture properties and phase equilibrium. When every component has a reference EOS and every
    pair has fitted binary parameters (natural-gas components under GERG-2008, many refrigerant,
    CO2 and alcohol-water pairs), uses the multi-fluid Helmholtz reference model:
      T and P: density, Z, enthalpy, entropy, cp, speed of sound, plus bubble/dew temperatures at P;
      T only:  bubble/dew pressures at T;
    each bubble/dew point with the composition of the incipient phase (e.g. the vapor in
    equilibrium with the liquid at its bubble point). Outside the phase envelope it abstains.
    Otherwise falls back to thermo's default mixing rules with ideal-solution phase equilibrium,
    labelled 'estimated' (needs T and P)."""
    return eos.mixture(components, mole_fractions, _T(T, T_units), _P(P, P_units))


@mcp.tool()
def convert_units(value: float, from_units: str, to_units: str) -> dict[str, Any]:
    """Convert a value between units (pint), e.g. 'psi'->'kPa', 'BTU/lb'->'kJ/kg', 'degF'->'K'."""
    try:
        return {"value": units.convert(value, from_units, to_units), "units": to_units,
                "source": "pint", "from": {"value": value, "units": from_units}}
    except Exception as e:  # noqa: BLE001
        return no_data("conversion", f"cannot convert {from_units} to {to_units}: {e}")


@mcp.tool()
def interpolate_table(x_values: list[float], y_values: list[float], x: float, method: str = "linear",
                      allow_extrapolation: bool = False) -> dict[str, Any]:
    """Interpolate in a table you supply, e.g. a column of a textbook saturation table: y at x.
    method: 'linear' (what textbooks and homework expect), 'log' (linear in ln y; better for vapor
    pressure), or 'cubic' (natural spline). Reports the bracketing entries; refuses to extrapolate
    unless allow_extrapolation is true. Use this when an answer must come from a specific table;
    for a property at an arbitrary state, state_properties computes it directly."""
    return interp.interpolate_1d(x_values, y_values, x, method, allow_extrapolation)


@mcp.tool()
def interpolate_table_2d(row_values: list[float], col_values: list[float],
                         table: list[list[float | None]], row: float, col: float) -> dict[str, Any]:
    """Double (bilinear) interpolation in a table you supply, e.g. a superheated-steam table with
    temperatures as rows and pressures as columns: table[i][j] is the value at row_values[i],
    col_values[j]. Empty cells may be null, but the four cells around the query must exist.
    Reports the corner values used."""
    return interp.interpolate_2d(row_values, col_values, table, row, col)


@mcp.tool()
def list_sources() -> dict[str, Any]:
    """What this server draws on, and its licences."""
    return {
        "sources": [
            {"id": "thermo", "what": "Pure-component constants and T-dependent correlations, "
             "bundling IUPAC, CRC, NIST WebBook, Yaws, Perry's DIPPR, VDI, CoolProp fits",
             "licence": "MIT", "ref": "Bell, C. et al., thermo / chemicals, https://github.com/CalebBell/thermo"},
            {"id": "CoolProp", "what": "Reference Helmholtz EOS for ~120 fluids", "licence": "MIT",
             "ref": "Bell, I.H. et al., Ind. Eng. Chem. Res. 53 (2014) 2498"},
            {"id": "PubChem", "what": "Identifier resolution only", "licence": "public domain (NCBI)",
             "ref": "https://pubchem.ncbi.nlm.nih.gov"},
        ],
        "properties": thermo_lib.PROPERTIES,
        "state_outputs": list(coolprop_src.OUTPUTS),
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
