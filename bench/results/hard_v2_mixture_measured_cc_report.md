> **Subscription backend (headless Claude Code).** Accuracy is meaningful; tokens include Claude Code's scaffolding and its WebFetch summarizer, and cost is a notional list-price figure, not money spent. Use API-backend runs for token and cost claims.

## Overall

Accuracy counts completed runs only; failed runs (API errors) are shown in brackets. Token, cost and time means are over completed runs.

| Arm | Correct | Wrong value (confident) | Mean input tok | Mean output tok | Mean $ | Total $ | Mean s | Web searches | MCP calls |
|---|---|---|---|---|---|---|---|---|---|
| A no tools | 11/21 (1 failed) | 8 | 2 | 2,805 | 0.0654 | 1.37 | 30.3 | 0 | 0 |
| B web | 17/22 | 2 | 16 | 3,245 | 0.1961 | 4.31 | 77.0 | 65 | 0 |
| C MCP | 17/22 | 5 | 5 | 1,250 | 0.0594 | 1.31 | 16.1 | 0 | 36 |
| D MCP + web | 20/22 | 2 | 6 | 1,325 | 0.0782 | 1.72 | 30.8 | 6 | 26 |

## Correct by tier

| Tier | A no tools | B web | C MCP | D MCP + web |
|---|---|---|---|---|
| mixture | 11/21 (1 failed) | 17/22 | 17/22 | 20/22 |

## Median relative error by tier (answered numeric questions)

Median over answered questions, largest error in brackets. Abstentions are excluded.

| Tier | A no tools | B web | C MCP | D MCP + web |
|---|---|---|---|---|
| mixture | 0.962% (18.23%) | 0.000% (5.14%) | 0.225% (8.95%) | 0.104% (3.27%) |

## Correct by whether the reference was checked against a primary source

| verified | A no tools | B web | C MCP | D MCP + web |
|---|---|---|---|---|
| True | 11/21 (1 failed) | 17/22 | 17/22 | 20/22 |
| False | — | — | — | — |

## Correct by whether the MCP's own sources produce the reference

| mcp_overlap | A no tools | B web | C MCP | D MCP + web |
|---|---|---|---|---|
| True | — | — | — | — |
| False | 11/21 (1 failed) | 17/22 | 17/22 | 20/22 |

## Per question

| Q | Tier | A | B | C | D |
|---|---|---|---|---|---|
| V-E01 | mixture | ✓ (99.8 kg/m^3) | ✓ (100.228 kg/m^3) | ✓ (100.09 kg/m^3) | ✓ (100.09 kg/m^3) |
| V-E02 | mixture | ✗ wrong (233 kg/m^3) | ✓ (225.81 kg/m^3) | ✓ (225.63 kg/m^3) | ✓ (225.63 kg/m^3) |
| V-E03 | mixture | ✓ (16.6 kg/m^3) | ✓ (16.6251 kg/m^3) | ✓ (16.64 kg/m^3) | ✓ (16.64 kg/m^3) |
| V-E04 | mixture | ✗ no ANSWER line (None ) | ✓ (255.66 kg/m^3) | ✓ (255.4 kg/m^3) | ✓ (255.4 kg/m^3) |
| V-E05 | mixture | ✓ (48.6 kg/m^3) | ✓ (48.72 kg/m^3) | ✓ (48.7 kg/m^3) | ✓ (48.7 kg/m^3) |
| V-E06 | mixture | ✗ wrong (92.36 kg/m^3) | ✓ (101.135 kg/m^3) | ✓ (101.19 kg/m^3) | ✓ (101.19 kg/m^3) |
| V-E07 | mixture | ✗ wrong (977.0 kg/m^3) | ✓ (873.4 kg/m^3) | ✗ wrong (861.8 kg/m^3) | ✗ wrong (861.8 kg/m^3) |
| V-E08 | mixture | ✗ wrong (132 kg/m^3) | ✓ (128.2 kg/m^3) | ✓ (128.5 kg/m^3) | ✓ (128.49 kg/m^3) |
| V-E09 | mixture | ✗ wrong (945 kg/m^3) | ✓ (936 kg/m^3) | ✓ (932.06 kg/m^3) | ✓ (932.1 kg/m^3) |
| V-E10 | mixture | ✗ wrong (91 kg/m^3) | ✓ (91.461 kg/m^3) | ✓ (91.46 kg/m^3) | ✓ (91.46 kg/m^3) |
| V-E11 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (7881.9 kPa) | ✗ wrong (8.136 MPa) | ✗ wrong (8.14 MPa) |
| V-E12 | mixture | ✗ wrong (4.8 MPa) | ✗ abstained on an answerab (abstain ) | ✓ (5.88 MPa) | ✓ (5.88 MPa) |
| V-E13 | mixture | not run (API error) | ✓ (0.5156 mole fraction) | ✓ (0.525 mole fraction) | ✓ (0.525 mole fraction) |
| V-E14 | mixture | ✓ (84.6 °C) | ✓ (84.6 °C) | ✓ (84.4 °C) | ✓ (84.5 °C) |
| V-E15 | mixture | ✓ (79.3 °C) | ✓ (79.3 °C) | ✓ (352.5 K) | ✓ (79.4 °C) |
| V-E16 | mixture | ✓ (0.55 mole fraction) | ✓ (0.55 mole fraction ethanol in vapor) | ✓ (0.55 mole fraction) | ✓ (0.55 mole fraction) |
| V-E17 | mixture | ✓ (2.08 MPa) | ✗ abstained on an answerab (abstain ) | ✓ (2.07 MPa) | ✓ (2.07 MPa) |
| V-E18 | mixture | ✓ (150 °C) | ✗ wrong (145.8 °C) | ✓ (420.3 K) | ✓ (422.03 K) |
| V-E19 | mixture | ✗ wrong (1079 kg/m^3) | ✓ (1068 kg/m^3) | ✗ wrong (1079 kg/m^3) | ✓ (1068.0 kg/m^3) |
| V-E20 | mixture | ✓ (5.3 mPa·s) | ✗ wrong (4.84 mPa·s) | ✓ (5.02 mPa*s) | ✓ (5.02 mPa·s) |
| V-E21 | mixture | ✓ (0.31 W/(m·K)) | ✗ abstained on an answerab (abstain ) | ✗ wrong (0.295 W/(m*K)) | ✓ (0.324 W/(m·K)) |
| V-E22 | mixture | ✓ (1041 kg/m3) | ✓ (1040 kg/m^3) | ✗ wrong (1030 kg/m^3) | ✓ (1039 kg/m^3) |

## Errors / unusual stops

- 1 runs: timeout after 600s (V-E13 A)
