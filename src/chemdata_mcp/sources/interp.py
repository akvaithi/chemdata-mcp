"""Interpolation in tables the user supplies (a textbook steam table, a vendor sheet, lab data).

The point is reproducibility, not new data: homework and design checks often must use a
specific table's values, and hand interpolation from a PDF is where errors creep in. Every
result reports the bracketing entries it used, and nothing is extrapolated unless asked.
"""
from __future__ import annotations

import math
from typing import Any

from ..provenance import Value, no_data, sig

SRC = "interpolation:user-table"


def _bracket(xs: list[float], x: float) -> int | None:
    """Index i with xs[i] <= x <= xs[i+1] (xs ascending), or None if x is outside."""
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            return i
    return None


def _sorted_pairs(xs: list[float], ys: list[Any]) -> tuple[list[float], list[Any]] | None:
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    pairs = sorted(zip(xs, ys), key=lambda p: p[0])
    if any(a[0] == b[0] for a, b in zip(pairs, pairs[1:])):
        return None
    return [p[0] for p in pairs], [p[1] for p in pairs]


def interpolate_1d(x_values: list[float], y_values: list[float], x: float, method: str = "linear",
                   allow_extrapolation: bool = False) -> dict[str, Any]:
    """Linear (textbook) interpolation; 'log' interpolates ln(y) linearly (vapor pressure vs T is
    closer to that); 'cubic' uses a natural cubic spline through all points."""
    sp = _sorted_pairs(x_values, y_values)
    if sp is None:
        return no_data("interpolation", "need at least two points, equal-length lists and distinct x values")
    xs, ys = sp
    i = _bracket(xs, x)
    extrap = i is None
    if extrap and not allow_extrapolation:
        return no_data("interpolation", f"x = {x} is outside the table ({xs[0]} to {xs[-1]}); pass "
                                        "allow_extrapolation=true to extrapolate anyway", table_range=[xs[0], xs[-1]])
    if i is None:
        i = 0 if x < xs[0] else len(xs) - 2
    x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
    f = (x - x0) / (x1 - x0)
    if method == "linear":
        y = y0 + f * (y1 - y0)
    elif method == "log":
        if y0 <= 0 or y1 <= 0:
            return no_data("interpolation", "log interpolation needs positive y values")
        y = math.exp(math.log(y0) + f * (math.log(y1) - math.log(y0)))
    elif method == "cubic":
        from scipy.interpolate import CubicSpline
        y = float(CubicSpline(xs, ys, bc_type="natural", extrapolate=True)(x))
    else:
        return no_data("interpolation", "method must be linear, log or cubic")
    v = Value("interpolated", sig(y, 8), "same as y_values", SRC,
              "user-supplied table", status="extrapolated" if extrap else "ok",
              conditions={"x": x, "method": method},
              notes=[f"bracket: ({x0}, {y0}) and ({x1}, {y1}); fraction {f:.6g}"])
    return v.to_dict()


def interpolate_2d(row_values: list[float], col_values: list[float], table: list[list[float | None]],
                   row: float, col: float) -> dict[str, Any]:
    """Double (bilinear) interpolation, as for a superheated-vapor table: table[i][j] is the value
    at row_values[i] (e.g. T) and col_values[j] (e.g. P). Missing cells (None) are allowed, but
    the four corners around the query must exist."""
    if len(table) != len(row_values) or any(len(r) != len(col_values) for r in table):
        return no_data("interpolation", "table must have one row per row value and one column per column value")
    ri = sorted(range(len(row_values)), key=lambda k: row_values[k])
    ci = sorted(range(len(col_values)), key=lambda k: col_values[k])
    rv = [row_values[k] for k in ri]
    cv = [col_values[k] for k in ci]
    t = [[table[a][b] for b in ci] for a in ri]
    i, j = _bracket(rv, row), _bracket(cv, col)
    if i is None or j is None:
        return no_data("interpolation", "query is outside the table", row_range=[rv[0], rv[-1]],
                       col_range=[cv[0], cv[-1]])
    q = [t[i][j], t[i][j + 1], t[i + 1][j], t[i + 1][j + 1]]
    if any(c is None for c in q):
        return no_data("interpolation", "a bracketing cell is empty (the state may cross a phase boundary)",
                       corners={"rows": [rv[i], rv[i + 1]], "cols": [cv[j], cv[j + 1]], "values": q})
    fr = (row - rv[i]) / (rv[i + 1] - rv[i])
    fc = (col - cv[j]) / (cv[j + 1] - cv[j])
    a = q[0] + fc * (q[1] - q[0])
    b = q[2] + fc * (q[3] - q[2])
    y = a + fr * (b - a)
    return Value("interpolated", sig(y, 8), "same as table", SRC, "user-supplied table",
                 conditions={"row": row, "col": col, "method": "bilinear"},
                 notes=[f"corners: rows {rv[i]}, {rv[i + 1]}; cols {cv[j]}, {cv[j + 1]}; values {q}; "
                        f"first along columns at each row ({a:.6g}, {b:.6g}), then along rows"]).to_dict()
