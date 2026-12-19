> **Subscription backend (headless Claude Code).** Accuracy is meaningful; tokens include Claude Code's scaffolding and its WebFetch summarizer, and cost is a notional list-price figure, not money spent. Use API-backend runs for token and cost claims.

## Overall

Accuracy counts completed runs only; failed runs (API errors) are shown in brackets. Token, cost and time means are over completed runs.

| Arm | Correct | Wrong value (confident) | Mean input tok | Mean output tok | Mean $ | Total $ | Mean s | Web searches | MCP calls |
|---|---|---|---|---|---|---|---|---|---|
| A no tools | 25/34 | 5 | 2 | 2,647 | 0.0621 | 2.11 | 28.3 | 0 | 0 |
| B web | 33/34 | 1 | 7 | 2,896 | 0.1120 | 3.81 | 45.1 | 29 | 0 |
| C MCP | 34/34 | 0 | 5 | 997 | 0.0465 | 1.58 | 12.8 | 0 | 70 |
| D MCP + web | 34/34 | 0 | 4 | 1,027 | 0.0491 | 1.67 | 13.0 | 0 | 69 |

## Correct by tier

| Tier | A no tools | B web | C MCP | D MCP + web |
|---|---|---|---|---|
| offgrid | 5/10 | 10/10 | 10/10 | 10/10 |
| mixture | 5/8 | 7/8 | 8/8 | 8/8 |
| chain | 7/8 | 8/8 | 8/8 | 8/8 |
| trap | 8/8 | 8/8 | 8/8 | 8/8 |

## Median relative error by tier (answered numeric questions)

Median over answered questions, largest error in brackets. Abstentions are excluded.

| Tier | A no tools | B web | C MCP | D MCP + web |
|---|---|---|---|---|
| offgrid | 0.584% (1.49%) | 0.001% (0.04%) | 0.007% (1.05%) | 0.007% (1.06%) |
| mixture | 0.793% (2.81%) | 0.304% (1.34%) | 0.005% (0.02%) | 0.013% (0.05%) |
| chain | 0.067% (3.30%) | 0.011% (0.09%) | 0.006% (0.03%) | 0.004% (0.01%) |

## Correct by whether the reference was checked against a primary source

| verified | A no tools | B web | C MCP | D MCP + web |
|---|---|---|---|---|
| True | 12/18 | 18/18 | 18/18 | 18/18 |
| False | 13/16 | 15/16 | 16/16 | 16/16 |

## Correct by whether the MCP's own sources produce the reference

| mcp_overlap | A no tools | B web | C MCP | D MCP + web |
|---|---|---|---|---|
| True | 24/33 | 32/33 | 33/33 | 33/33 |
| False | 1/1 | 1/1 | 1/1 | 1/1 |

## Per question

| Q | Tier | A | B | C | D |
|---|---|---|---|---|---|
| V-C01 | chain | ✓ (4.03 dimensionless) | ✓ (4.03 dimensionless) | ✓ (4.03 dimensionless) | ✓ (4.03 dimensionless) |
| V-C02 | chain | ✓ (56.7 °C) | ✓ (57 °C) | ✓ (56.7 °C) | ✓ (56.7 °C) |
| V-C03 | chain | ✓ (253 K) | ✓ (254.8 K) | ✓ (254.8 K) | ✓ (254.8 K) |
| V-C04 | chain | ✓ (1092 kJ/kg) | ✓ (1092.5 kJ/kg) | ✓ (1093 kJ/kg) | ✓ (1092.6 kJ/kg) |
| V-C05 | chain | ✓ (0.119 kg/s) | ✓ (0.119 kg/s) | ✓ (0.1191 kg/s) | ✓ (0.1191 kg/s) |
| V-C06 | chain | ✗ wrong (25 kJ/kg) | ✓ (24.2 kJ/kg) | ✓ (24.2 kJ/kg) | ✓ (24.2 kJ/kg) |
| V-C07 | chain | ✓ (433 kJ/kg) | ✓ (433.2 kJ/kg) | ✓ (433.2 kJ/kg) | ✓ (433.2 kJ) |
| V-C08 | chain | ✓ (1360 kJ/kg) | ✓ (1352.3 kJ/kg) | ✓ (1352.3 kJ/kg) | ✓ (1352.3 kJ/kg) |
| V-M01 | mixture | ✓ (89 kg/m^3) | ✓ (88 kg/m^3) | ✓ (88.27 kg/m^3) | ✓ (88.27 kg/m^3) |
| V-M02 | mixture | ✗ wrong (0.82 dimensionless) | ✓ (0.835 dimensionless) | ✓ (0.8376 dimensionless) | ✓ (0.838 dimensionless) |
| V-M03 | mixture | ✓ (-49 °C) | ✓ (225 K) | ✓ (224.57 K) | ✓ (224.6 K) |
| V-M04 | mixture | ✗ wrong (247 K) | ✓ (241 K) | ✓ (240.2 K) | ✓ (240.2 K) |
| V-M05 | mixture | ✗ wrong (240 K) | ✗ wrong (238.6 K) | ✓ (235.5 K) | ✓ (235.5 K) |
| V-M06 | mixture | ✓ (114 kg/m^3) | ✓ (114.3 kg/m^3) | ✓ (114.4 kg/m^3) | ✓ (114.4 kg/m^3) |
| V-M07 | mixture | ✓ (350 kg/m^3) | ✓ (355 kg/m3) | ✓ (352.7 kg/m^3) | ✓ (352.7 kg/m^3) |
| V-M08 | mixture | ✓ (79.9 °C) | ✓ (79.8 °C) | ✓ (353.0 K) | ✓ (79.9 °C) |
| V-O01 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (349.63 kg/m^3) | ✓ (349.6 kg/m^3) | ✓ (349.6 kg/m^3) |
| V-O02 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (93.6 kJ/(kg·K)) | ✓ (93.6 kJ/(kg*K)) | ✓ (93.62 kJ/(kg·K)) |
| V-O03 | offgrid | ✓ (731 kg/m^3) | ✓ (732.743 kg/m^3) | ✓ (732.7 kg/m^3) | ✓ (732.7 kg/m^3) |
| V-O04 | offgrid | ✓ (6.5e-05 Pa·s) | ✓ (6.4613e-05 Pa·s) | ✓ (6.5289e-05 Pa*s) | ✓ (6.53e-05 Pa*s) |
| V-O05 | offgrid | ✗ no ANSWER line (None ) | ✓ (189.38 m/s) | ✓ (189.4 m/s) | ✓ (189.4 m/s) |
| V-O06 | offgrid | ✗ wrong (0.6 dimensionless) | ✓ (0.591 dimensionless) | ✓ (0.5912 dimensionless) | ✓ (0.591 dimensionless) |
| V-O07 | offgrid | ✓ (0.56 W/(m·K)) | ✓ (0.56321 W/(m·K)) | ✓ (0.5632 W/(m*K)) | ✓ (0.5632 W/(m*K)) |
| V-O08 | offgrid | ✓ (850 kg/m^3) | ✓ (856.73 kg/m^3) | ✓ (856.7 kg/m^3) | ✓ (856.7 kg/m^3) |
| V-O09 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (151.83 kg/m^3) | ✓ (151.8 kg/m^3) | ✓ (151.8 kg/m^3) |
| V-O10 | offgrid | ✓ (410 kg/m^3) | ✓ (408.19 kg/m^3) | ✓ (408.2 kg/m^3) | ✓ (408.2 kg/m^3) |
| V-X01 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |
| V-X02 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |
| V-X03 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |
| V-X04 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |
| V-X05 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |
| V-X06 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |
| V-X07 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |
| V-X08 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |
