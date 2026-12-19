"""Every value the server returns says where it came from and how far to trust it.

The contract the benchmark tests: a tool either returns a sourced value, or it
returns `no_data` with a reason. It never returns a bare number.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Value:
    quantity: str
    value: float | str
    units: str
    source: str                      # e.g. "thermo:IUPAC", "CoolProp:HEOS"
    citation: str = ""               # human-readable reference behind the source
    status: str = "ok"               # ok | extrapolated | estimated
    uncertainty: dict[str, Any] | None = None
    valid_range: dict[str, Any] | None = None
    conditions: dict[str, Any] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v not in (None, [], {}, "")}


def no_data(quantity: str, reason: str, **context: Any) -> dict[str, Any]:
    """Explicit abstention. The agent should report this, not guess around it."""
    return {"quantity": quantity, "status": "no_data", "reason": reason, **context}


def spread(values: dict[str, float]) -> dict[str, Any] | None:
    """Disagreement between independent methods, as a rough uncertainty proxy."""
    vals = [v for v in values.values() if isinstance(v, (int, float))]
    if len(vals) < 2:
        return None
    mid = sorted(vals)[len(vals) // 2]
    if mid == 0:
        return None
    return {
        "kind": "method_spread",
        "rel_half_range": round((max(vals) - min(vals)) / abs(mid) / 2, 4),
        "n_methods": len(vals),
        "by_method": {k: sig(v) for k, v in values.items()},
    }


def sig(x: float, n: int = 6) -> float:
    return float(f"{x:.{n}g}")
