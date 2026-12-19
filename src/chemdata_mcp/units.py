"""Unit handling (pint). Internally everything is SI, as thermo and CoolProp use."""
from __future__ import annotations

import pint

ureg = pint.UnitRegistry()
Q_ = ureg.Quantity

_ALIASES = {"°C": "degC", "C": "degC", "°F": "degF", "F": "degF", "R": "degR"}


def _norm(u: str) -> str:
    return _ALIASES.get(u.strip(), u.strip())


def convert(value: float, from_units: str, to_units: str) -> float:
    return Q_(value, _norm(from_units)).to(_norm(to_units)).magnitude


def to_K(value: float, units: str = "K") -> float:
    return convert(value, units, "K")


def to_Pa(value: float, units: str = "Pa") -> float:
    return convert(value, units, "Pa")
