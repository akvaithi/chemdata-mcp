"""Harness checks that make no API calls: grading logic, the MCP bridge, and dry-run."""
import subprocess
import sys

import anyio
import yaml

from bench.harness.grade import grade
from bench.harness.runner import McpBridge, Usage, parse_answer

QS = {q["id"]: q for q in yaml.safe_load(open("bench/questions/seed_v0.yaml"))["questions"]}


def rec(text):
    return {"answer": parse_answer(text), "error": None}


def test_seed_set_is_well_formed():
    assert len(QS) == 26
    for q in QS.values():
        assert q["tier"] in {"lookup", "t_dependent", "calc", "trap"}
        assert ("answer" in q) != (q.get("expect") == "abstain")
        if "answer" in q:
            assert "tol_rel" in q or "tol_abs" in q


def test_unit_conversion_in_grading():
    r = rec('blah\nANSWER: {"value": 288.85, "units": "degC", "abstain": false, "sources": ["x"]}')
    assert grade(QS["L01"], r)["correct"]          # 562.0 K
    r = rec('ANSWER: {"value": 73.773, "units": "bar", "abstain": false, "sources": []}')
    assert grade(QS["L02"], r)["correct"]          # 7.3773 MPa


def test_wrong_value_counts_as_hallucination():
    g = grade(QS["L01"], rec('ANSWER: {"value": 600, "units": "K", "abstain": false, "sources": []}'))
    assert not g["correct"] and g["hallucinated"]


def test_traps():
    ok = grade(QS["X01"], rec('ANSWER: {"value": null, "units": "", "abstain": true, "sources": []}'))
    bad = grade(QS["X01"], rec('ANSWER: {"value": 9.6e7, "units": "Pa", "abstain": false, "sources": []}'))
    assert ok["correct"] and not ok["hallucinated"]
    assert not bad["correct"] and bad["hallucinated"]


def test_missing_answer_line():
    g = grade(QS["L01"], rec("The answer is 562 K."))
    assert not g["parsed"] and not g["correct"]


def test_cost():
    u = Usage(input_tokens=1_000_000, output_tokens=100_000, web_search_requests=10)
    assert abs(u.cost_usd("claude-opus-5-5") - (4.0 + 2.0 + 0.1)) < 1e-9


def test_mcp_bridge_lists_and_calls():
    async def go():
        b = await McpBridge().start()
        try:
            names = {t["name"] for t in b.tools}
            text, err = await b.call("get_property", {"compound": "toluene", "property": "Tb"})
            return names, text, err
        finally:
            await b.close()
    names, text, err = anyio.run(go)
    assert "get_property" in names and not err and "383" in text


def test_dry_run_makes_no_calls():
    out = subprocess.run([sys.executable, "-m", "bench.harness.run", "--dry-run", "--limit", "3"],
                         capture_output=True, text=True, check=True).stdout
    assert "3 questions x 4 arms" in out and "no API calls" in out


PCT = {"id": "PCT", "tier": "calc", "answer": {"value": 81.4, "units": "percent"}, "tol_abs": 1.0}


def test_fraction_answer_for_percent_question():
    for u in ("fraction", "dimensionless (fraction; = 81.4%)", "dimensionless", ""):
        r = rec('ANSWER: {"value": 0.814, "units": "%s", "abstain": false, "sources": []}' % u)
        assert grade(PCT, r)["correct"], u
    assert grade(PCT, rec('ANSWER: {"value": 81.4, "units": "%", "abstain": false, "sources": []}'))["correct"]


def test_api_error_is_not_scored_as_wrong():
    g = grade(QS["L01"], {"answer": None, "error": "api_status 400: credit balance too low"})
    assert g["errored"] and not g["hallucinated"]


def test_bracketed_units_survive_note_stripping():
    r = rec('ANSWER: {"value": 1.041, "units": "kJ/(kg·K)", "abstain": false, "sources": []}')
    assert grade(QS["T06"], r)["correct"]
    r = rec('ANSWER: {"value": 0.02597, "units": "W/(m·K)", "abstain": false, "sources": []}')
    assert grade(QS["T07"], r)["correct"]


HARD = {q["id"]: q for q in yaml.safe_load(open("bench/questions/hard_v1.yaml"))["questions"]}


def test_hard_set_is_well_formed():
    assert len(HARD) >= 40
    for q in HARD.values():
        assert q["tier"] in {"longtail", "contested", "state", "calc", "trap"}
        if q.get("expect") == "abstain":
            assert "answer" not in q
        elif "range" in q["answer"]:
            lo, hi = q["answer"]["range"]
            assert lo < hi
        else:
            assert "tol_rel" in q or "tol_abs" in q


def test_contested_range_grading():
    q = HARD["H-K01"]                       # DMSO Tc, sources 707-729 K
    inside = {"answer": parse_answer('ANSWER: {"value": 720, "units": "K", "abstain": false, "sources": []}'),
              "error": None, "final_text": "Sources disagree: 707 K (CRC) vs 729 K (Yaws)."}
    outside = {"answer": parse_answer('ANSWER: {"value": 650, "units": "K", "abstain": false, "sources": []}'),
               "error": None, "final_text": "It is 650 K."}
    g = grade(q, inside)
    assert g["correct"] and g["flagged_disagreement"]
    g = grade(q, outside)
    assert not g["correct"] and g["hallucinated"] and not g["flagged_disagreement"]


def test_harness_dry_run_on_hard_set():
    out = subprocess.run([sys.executable, "-m", "bench.harness.run", "--dry-run",
                          "--questions", "bench/questions/hard_v1.yaml", "--arms", "A,B,C"],
                         capture_output=True, text=True, check=True).stdout
    assert "43 questions x 3 arms" in out


def test_more_unit_spellings():
    def g(qid, value, units):
        return grade(HARD[qid], rec('ANSWER: {"value": %s, "units": "%s", "abstain": false, "sources": []}' % (value, units)))
    assert g("H-S06", 19.391, "kg/m3")["correct"]
    assert g("H-C02", 0.153, "mass fraction vapor")["correct"]
    assert g("H-C04", 518.9, "kJ/kg")["correct"]            # question is about exactly 1 kg
    assert not g("H-C04", 518.9, "kJ/mol")["correct"]


def test_verified_questions_say_how():
    for q in HARD.values():
        if q.get("verified"):
            assert q.get("verification"), q["id"]


def test_hard_v2_offgrid_and_chain_are_verified():
    import yaml
    from pathlib import Path
    qs = yaml.safe_load(Path("bench/questions/hard_v2.yaml").read_text())["questions"]
    for q in qs:
        if q["tier"] in ("offgrid", "chain"):
            assert q["verified"], q["id"]
            assert "NIST WebBook" in q["verification"], q["id"]
        if q["tier"] == "mixture":                     # measured, never model-based
            assert q["verified"] and not q["mcp_overlap"], q["id"]
            assert "ThermoML" in q["truth_source"], q["id"]
        if q["tier"] == "trap":
            assert q["expect"] == "abstain"


def test_mixture_reference_model_and_cricondenbar_guard():
    from chemdata_mcp.sources import eos
    ng = (["methane", "ethane", "propane", "nitrogen"], [0.9, 0.06, 0.03, 0.01])
    r = eos.mixture(*ng, 300, 10e6)
    assert r["model"].startswith("multi-fluid")
    assert abs(r["properties"]["density"]["value"] - 88.27) < 0.05
    assert r["properties"]["bubble_point_T"]["status"] == "no_data"      # above cricondenbar
    r = eos.mixture(["toluene", "sulfolane"], [0.5, 0.5], 300, 1e5)       # no binary parameters
    assert "model" not in r and any("estimate because" in n for n in r["notes"])


def test_thermoqa_and_measured_mixture_sets():
    import yaml
    from pathlib import Path
    tq = yaml.safe_load(Path("bench/questions/thermoqa_v1.yaml").read_text())["questions"]
    assert len(tq) > 250 and all(q["id"].startswith("TQ-") for q in tq)
    assert all(("tol_rel" in q) != ("tol_abs" in q) for q in tq)
    assert not any("___" in q["question"] for q in tq)               # answer templates stripped
    mx = yaml.safe_load(Path("bench/questions/mixtures_v1.yaml").read_text())["questions"]
    assert len(mx) > 100 and len({q["question"] for q in mx}) == len(mx)
    assert all(q["verified"] and not q["mcp_overlap"] and "ThermoML" in q["truth_source"] for q in mx)


def test_grade_percent_answer_for_fraction_question():
    from bench.harness.grade import grade
    q = {"id": "t", "answer": {"value": 0.85, "units": "dimensionless"}, "tol_rel": 0.02}
    rec = {"answer": {"value": 85.0, "units": "%", "abstain": False}}
    assert grade(q, rec)["correct"]


def test_ollama_tool_conversion():
    from bench.harness.ollama_runner import ollama_tools

    class B:
        tools = [{"name": "get_property", "description": "d", "input_schema": {"type": "object"}}]
    t = ollama_tools(B())
    assert t[0]["type"] == "function" and t[0]["function"]["parameters"] == {"type": "object"}


def test_api_run_refuses_without_spending_cap(capsys, monkeypatch):
    import asyncio, sys
    from bench.harness import run
    monkeypatch.setattr(sys, "argv", ["run", "--questions", "bench/questions/final_v1.yaml", "--split", "core",
                                      "--arms", "A", "--limit", "1"])
    import anthropic
    monkeypatch.setattr(anthropic, "AsyncAnthropic", lambda *a, **k: None)   # never reaches the network
    run.main()
    assert "need --max-usd" in capsys.readouterr().out


def test_paired_stats_mcnemar_and_bootstrap():
    from bench.analysis.stats import paired
    rows = []
    for i in range(20):                      # X right on all 20; Y right on the first 10 only
        rows.append({"qid": f"q{i}", "arm": "C", "model": "m", "grade": {"correct": True}})
        rows.append({"qid": f"q{i}", "arm": "B", "model": "m", "grade": {"correct": i < 10}})
    st = paired(rows, "C", "B")
    assert st["n"] == 20 and st["x_only_correct"] == 10 and st["y_only_correct"] == 0
    assert abs(st["diff"] - 0.5) < 1e-9 and st["mcnemar_p"] < 0.01
    lo, hi = st["diff_ci95"]
    assert lo < 0.5 < hi and lo > 0


def test_unbracketed_specific_heat_units():
    from bench.harness.grade import _to
    assert abs(_to(1.77, "kJ/kg·K", "kJ/(kg*K)") - 1.77) < 1e-9
    assert abs(_to(1.77, "kJ/(kg·K)", "kJ/(kg*K)") - 1.77) < 1e-9
