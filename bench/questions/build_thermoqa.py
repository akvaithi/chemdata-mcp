"""Convert ThermoQA (olivenet/thermoqa, CC-BY-4.0) into this benchmark's question format.

ThermoQA: 293 engineering-thermodynamics problems (110 property lookups, 101 components,
82 cycles) for water, R-134a and air, with CoolProp 7.2.0 ground truth. Source files are in
bench/external/thermoqa/ (downloaded 2026-11-17 from huggingface.co/datasets/olivenet/thermoqa).

Each ThermoQA problem asks for several values; our harness grades one. We keep the problem
text, drop its multi-line answer template, and ask for a single target: the problem's last
numeric step (its headline result: turbine work, second-law efficiency, net power ...),
skipping phase names and ThermoQA's internal energy-balance check.

Deviations from ThermoQA's own scoring, on purpose:
  * tolerance is 2% relative only. ThermoQA also accepts an absolute 0.5 in the answer's
    units, which passes any answer for small quantities (specific volume ~0.001 m^3/kg);
  * vapor quality keeps ThermoQA's absolute 0.03.

References overlap the MCP by construction (CoolProp), so every question is mcp_overlap: true.
Their value is that we did not write them.

    uv run python bench/questions/build_thermoqa.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import yaml

SRC = Path(__file__).parents[1] / "external" / "thermoqa"
OUT = Path(__file__).with_name("thermoqa_v1.yaml")
TIERS = {"tier1_properties": "tq_property", "tier2_components": "tq_component", "tier3_cycles": "tq_cycle"}
SKIP = re.compile(r"^(phase_name|energy_balance_error.*)$")
TEMPLATE = re.compile(r"\n\s*(Report your answers as|Present your final answers in the following format)\s*:?.*$", re.S)
UNITS = {"m3/kg": "m^3/kg", "kg/m3": "kg/m^3", "°C": "degC", "C": "degC", "": "dimensionless", "-": "dimensionless",
         "kJ/(kg*K)": "kJ/(kg*K)", "kW/K": "kW/K"}


def template_labels(text: str) -> list[str]:
    m = TEMPLATE.search(text)
    if not m:
        return []
    return [ln.split("=")[0].strip() for ln in m.group(0).splitlines() if "= ___" in ln]


def convert() -> list[dict]:
    out = []
    for fname, tier in TIERS.items():
        for line in (SRC / f"{fname}.jsonl").read_text().splitlines():
            p = json.loads(line)
            exp = json.loads(p["expected"])
            keys = list(exp)
            labels = template_labels(p["question"])
            numeric = [k for k in keys if not SKIP.match(k) and isinstance(exp[k].get("value"), (int, float))]
            if not numeric:
                continue
            steps = [s["id"] for s in json.loads(p.get("steps") or "[]")]
            target = next((s for s in reversed(steps) if s in numeric), numeric[-1])
            # The answer template lists the expected keys in order; take the matching label when it does.
            label = labels[keys.index(target)] if len(labels) == len(keys) else target
            unit = exp[target].get("unit", "")
            units = UNITS.get(unit, unit)
            body = TEMPLATE.sub("", p["question"]).rstrip()
            q = {"id": f"TQ-{p['id']}", "tier": tier,
                 "question": f"{body}\n\nReport only {label}" + (f" in {unit}." if units != "dimensionless" else "."),
                 "answer": {"value": float(exp[target]["value"]), "units": units},
                 "mcp_overlap": True, "verified": False,
                 "truth_source": f"ThermoQA {p['id']} (CoolProp 7.2.0), target '{target}'; "
                                 "olivenet/thermoqa, CC-BY-4.0",
                 "verification": "external benchmark; CoolProp-computed, not checked against a primary source"}
            if target == "x":
                q["tol_abs"] = 0.03
            else:
                q["tol_rel"] = 0.02
            out.append(q)
    return out


if __name__ == "__main__":
    qs = convert()
    doc = {"version": 1, "generated_by": "bench/questions/build_thermoqa.py",
           "source": "ThermoQA (huggingface.co/datasets/olivenet/thermoqa), CC-BY-4.0. Converted to one target "
                     "value per problem; see the generator for deviations from ThermoQA's scoring.",
           "questions": qs}
    OUT.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110))
    print(f"wrote {len(qs)} questions to {OUT}")
    print(Counter(q["tier"] for q in qs))
    print(Counter(q["answer"]["units"] for q in qs))
