# chemdata-mcp

Sourced chemical-engineering property data for LLM agents, as an MCP server, plus a
benchmark that measures whether those tools beat general web search, a textbook PDF, or no
tools on **accuracy, error size, confident wrong answers, tokens, cost and latency**. Runs with
Claude or with a local open model (Ollama), fully offline if you want.

Plan and prior work: [docs/PLAN.md](docs/PLAN.md) · pre-registered analysis:
[docs/ANALYSIS_PLAN.md](docs/ANALYSIS_PLAN.md) · paper draft: [paper/main.tex](paper/main.tex)

## The server

Every value comes back with units, source, citation, status (`ok`, `estimated`,
`extrapolated`) and, where it exists, a method spread and a validity range. When the data
isn't there, the answer is `no_data` with a reason, never a guess.

| Tool | What |
|---|---|
| `resolve_compound` | name / CAS / SMILES / formula / refrigerant name to a canonical record |
| `get_property` | pure-component constants and T-dependent correlations ([thermo](https://github.com/CalebBell/thermo)) |
| `list_methods` | every source available for a property, with citations and T ranges |
| `state_properties` | properties at (T, P) or (T, quality) from CoolProp reference equations of state |
| `saturation_properties` | Psat / Tsat, enthalpy of vaporization, saturated densities |
| `cubic_eos` | Peng-Robinson / SRK, labelled as estimates |
| `mixture_properties` | multi-fluid reference mixture model (GERG-2008-type binaries) with bubble/dew points and phase compositions, guarded by the phase envelope; measured liquid-mixture data (NIST TRC ThermoML) with interpolation; validated estimates otherwise, or `no_data` |
| `interpolate_table`, `interpolate_table_2d` | linear / log / cubic and double interpolation in a table you supply (a textbook steam table, a vendor sheet), showing the bracketing entries |
| `convert_units` | pint |
| `list_sources` | what the server draws on, and licences |

```bash
uv sync
uv run chemdata-mcp                                   # stdio server
claude mcp add chemdata -- uv --directory ~/Developer/chemdata-mcp run chemdata-mcp
CHEMDATA_OFFLINE=1 uv run chemdata-mcp                # no network calls at all
```

`CHEMDATA_OFFLINE=1` turns off the only outbound call (PubChem name lookup), so a local model
plus this server keeps every query on your machine.

## The benchmark

`bench/questions/final_v1.yaml` is the locked set (194 questions; SHA-256 in
`final_v1.manifest.json`, enforced by a test). It is drawn from:

| Set | What | Reference |
|---|---|---|
| hard_v1, hard_v2 | reference-EOS states at awkward conditions, process chains, contested constants, traps | checked against NIST WebBook / IAPWS where WebBook has the fluid |
| mixtures_v1 | 137 published mixture measurements from 17 papers | measurements via NIST TRC ThermoML; none of these papers is in the server's data |
| textbook_v1 | 20 questions answered from an attached steam-table PDF | linear interpolation in that table |
| ThermoQA (converted) | external engineering-thermodynamics problems | CoolProp 7.2 (theirs) |

Arms: **A** no tools · **B** web search + fetch · **C** MCP · **D** MCP + web · **P** textbook
PDF · **Q** PDF + MCP. Every question records `verified` and `mcp_overlap`, and results are
reported split by both.

```bash
uv run python -m bench.harness.estimate --split core --arms A,B,C,P,Q    # cost estimate, no calls
uv run python -m bench.harness.run --questions bench/questions/final_v1.yaml --split core --dry-run
```

### Backends

- `--backend api`: the Messages API, billed. The paper's token, cost and latency numbers.
  Prompt caching on; prices confirmed 2026-11-17.
- `--backend cc`: headless Claude Code on a subscription, for accuracy at scale. Isolated with
  `--setting-sources project` in an empty folder, a replaced system prompt and no API key; a
  preflight checks that nothing personal leaks in and that the MCP tools loaded. Tokens and cost
  include Claude Code's scaffolding and are not comparable.
- `--backend ollama`: a local open model (arms A and C), free. `CHEMDATA_OLLAMA_URL` sets the
  endpoint.

Every record carries the server version and git commit, the answer, tokens, tool calls, latency
and list-price cost. Model fallbacks are off on purpose, so a refusal is recorded rather than
silently answered by another model.

## Data and licences

- Code: MIT (see `LICENSE`).
- [thermo / chemicals](https://github.com/CalebBell/thermo) and [CoolProp](http://www.coolprop.org): MIT.
- Measured mixture data (server and benchmark): from the NIST TRC ThermoML archive
  (trc.nist.gov/ThermoML); every value cites its original paper.
- [ThermoQA](https://huggingface.co/datasets/olivenet/thermoqa) (bench/external/thermoqa): CC-BY-4.0.
  We converted each problem to a single target value and changed the tolerance rule; see
  `bench/questions/build_thermoqa.py`.
- NIST Chemistry WebBook values used for verification are cited per question; NIST SRD 69.
- The steam-table PDF is our own typesetting of IAPWS-95 values computed with CoolProp.
- Handbook tables are not redistributed.

## Tests

```bash
uv run pytest
```

No API calls: reference values, the abstention contract, an MCP stdio round trip, grading,
the held-out rule for measured data, the frozen final set, and the dry run.
