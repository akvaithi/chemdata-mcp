"""Reference checks: values against well-established literature numbers, plus the
abstention contract (no_data instead of a guess)."""
import pytest

from chemdata_mcp import server as s


def rel(a, b):
    return abs(a - b) / abs(b)


# --- values -----------------------------------------------------------------

def test_ethanol_critical_temperature():
    r = s.get_property("ethanol", "critical_temperature")
    assert r["units"] == "K" and rel(r["value"], 514.7) < 0.005
    assert r["source"].startswith("thermo:") and r["citation"]
    assert r["uncertainty"]["n_methods"] >= 3


def test_ethanol_vapor_pressure_at_normal_boiling_point():
    r = s.get_property("ethanol", "vapor_pressure", T=78.37, T_units="degC")
    assert rel(r["value"], 101325) < 0.01
    assert r["valid_range"]["T_max"] > 350


def test_aliases_and_cas_input():
    a = s.get_property("64-17-5", "Tc")
    b = s.get_property("ethanol", "critical temperature")
    assert a["value"] == b["value"]


def test_water_saturation_one_atm():
    r = s.saturation_properties("water", P=1, P_units="atm")
    assert abs(r["T_sat"]["value"] - 373.124) < 0.01
    assert rel(r["enthalpy_of_vaporization"]["value"], 2256.4e3) < 0.002
    assert "Wagner" in r["T_sat"]["citation"]


def test_water_state_liquid():
    r = s.state_properties("water", T=400, P=10, P_units="bar", outputs=["density"])
    assert r["phase"] == "liquid"
    assert rel(r["properties"]["density"]["value"], 937.5) < 0.002


def test_cubic_eos_marked_estimated():
    r = s.cubic_eos("nitrogen", T=300, P=1, P_units="bar")
    z = r["roots"]["vapor"]["Z"]
    assert z["status"] == "estimated" and abs(z["value"] - 1) < 0.01


def test_unit_conversion():
    assert rel(s.convert_units(100, "psi", "kPa")["value"], 689.476) < 1e-5
    assert abs(s.convert_units(25, "degC", "K")["value"] - 298.15) < 1e-9


# --- abstention contract ----------------------------------------------------

def test_saturation_property_above_tc_is_no_data():
    r = s.get_property("ethanol", "vapor_pressure", T=600)
    assert r["status"] == "no_data" and "critical" in r["reason"]


def test_out_of_range_needs_explicit_extrapolation():
    r = s.get_property("ethanol", "viscosity_liquid", T=100)
    assert r["status"] == "no_data"
    r2 = s.get_property("ethanol", "viscosity_liquid", T=100, allow_extrapolation=True)
    assert r2["status"] == "extrapolated" and r2["notes"]


def test_unknown_compound_is_no_data():
    assert s.get_property("unobtainium-9000", "critical_temperature")["status"] == "no_data"


def test_t_dependent_without_t_is_no_data():
    assert s.get_property("ethanol", "vapor_pressure")["status"] == "no_data"


def test_every_ok_value_has_source_and_citation():
    for r in (s.get_property("water", "critical_pressure"),
              s.get_property("benzene", "heat_capacity_gas", T=400)):
        assert r["source"] and r["citation"] and "units" in r


@pytest.mark.parametrize("name,fluid", [("D4", "D4"), ("MDM", "MDM"), ("R-1233zd(E)", "R1233zd(E)"),
                                        ("Novec 649", "Novec649"), ("R-1234ze(E)", "R1234ze(E)")])
def test_trade_names_resolve_to_the_right_fluid(name, fluid):
    from chemdata_mcp.sources import coolprop_src
    rec = s.resolve_compound(name)
    assert coolprop_src.fluid_for(rec["CAS"]) == fluid


def test_d4_is_the_siloxane():
    assert s.resolve_compound("D4")["CAS"] == "556-67-2"
    r = s.saturation_properties("D4", T=400)
    assert abs(r["P_sat"]["value"] - 23970) / 23970 < 0.01


def test_transport_values_cite_their_correlation():
    r = s.state_properties("ammonia", T=250, P=10, P_units="bar", outputs=["thermal_conductivity", "density"])
    k = r["properties"]["thermal_conductivity"]
    assert "Tufeu" in k["citation"] and any("1984" in n for n in k.get("notes", []))
    assert "correlation" not in r["properties"]["density"]["citation"]


def test_interpolation_tools():
    from chemdata_mcp.sources import interp
    r = interp.interpolate_1d([100, 120], [2675.6, 2706.0], 110)             # steam h_g, textbook style
    assert abs(r["value"] - 2690.8) < 1e-6 and "bracket" in r["notes"][0]
    assert interp.interpolate_1d([100, 120], [1, 2], 130)["status"] == "no_data"
    assert interp.interpolate_1d([100, 120], [1, 2], 130, allow_extrapolation=True)["status"] == "extrapolated"
    t = [[3000.0, 2950.0], [3100.0, 3060.0]]
    r = interp.interpolate_2d([300, 350], [1.0, 2.0], t, 325, 1.5)
    assert abs(r["value"] - (3000 + 2950 + 3100 + 3060) / 4) < 1e-9
    assert interp.interpolate_2d([300, 350], [1.0, 2.0], [[3000.0, None], [3100.0, 3060.0]], 325, 1.5)["status"] == "no_data"


def test_measured_mixture_data_is_held_out_and_used():
    import json
    from pathlib import Path
    import sys
    sys.path.insert(0, "bench/questions")
    from build_mixtures_v1 import DOIS
    doc = json.loads(Path("src/chemdata_mcp/data/mixtures_measured.json").read_text())
    used = {s["doi"] for t in doc["tables"] for s in t["sources"]}
    assert not used & set(DOIS), "benchmark papers leaked into the MCP's measured data"
    from chemdata_mcp.sources import eos
    r = eos.mixture(["ethylene glycol", "water"], [0.3031, 0.6969], 293.15, 1e5)
    assert r["properties"]["viscosity"]["source"] == "measured:ThermoML"
    r = eos.mixture(["glycerol", "water"], [0.3, 0.7], 350, 1e5)
    assert r["properties"]["viscosity"]["status"] == "no_data"              # no reliable rule: abstain


def test_offline_mode_makes_no_pubchem_call(monkeypatch):
    from chemdata_mcp.sources import pubchem
    monkeypatch.setenv("CHEMDATA_OFFLINE", "1")
    def boom(*a, **k):
        raise AssertionError("network call in offline mode")
    monkeypatch.setattr(pubchem._client, "get", boom)
    assert pubchem.lookup("some unknown compound xyz") is None
