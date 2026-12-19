## Overall

Accuracy counts completed runs only; failed runs (API errors) are shown in brackets. Token, cost and time means are over completed runs.

| Arm | Correct | Wrong value (confident) | Mean input tok | Mean output tok | Mean $ | Total $ | Mean s | Web searches | MCP calls |
|---|---|---|---|---|---|---|---|---|---|
| A no tools | 7/48 | 26 | 180 | 1,070 | 0.0000 | 0.00 | 6.6 | 0 | 0 |
| C MCP | 19/48 | 8 | 5,743 | 706 | 0.0000 | 0.00 | 6.7 | 0 | 63 |

## Correct by tier

| Tier | A no tools | C MCP |
|---|---|---|
| offgrid | 0/10 | 9/10 |
| mixture | 0/22 | 6/22 |
| chain | 2/8 | 0/8 |
| trap | 5/8 | 4/8 |

## Median relative error by tier (answered numeric questions)

Median over answered questions, largest error in brackets. Abstentions are excluded.

| Tier | A no tools | C MCP |
|---|---|---|
| offgrid | 94.492% (99.82%) | 0.000% (1.05%) |
| mixture | 31.926% (96.99%) | 0.318% (50.74%) |
| chain | 25.451% (80.52%) | — |

## Correct by whether the reference was checked against a primary source

| verified | A no tools | C MCP |
|---|---|---|
| True | 2/40 | 15/40 |
| False | 5/8 | 4/8 |

## Correct by whether the MCP's own sources produce the reference

| mcp_overlap | A no tools | C MCP |
|---|---|---|
| True | 7/25 | 12/25 |
| False | 0/23 | 7/23 |

## Per question

| Q | Tier | A | C |
|---|---|---|---|
| V-C01 | chain | ✗ wrong (7.274 ) | ✗ no ANSWER line (None ) |
| V-C02 | chain | ✓ (55.5 °C) | ✗ no ANSWER line (None ) |
| V-C03 | chain | ✗ wrong (335 K) | ✗ no ANSWER line (None ) |
| V-C04 | chain | ✗ wrong (1148.38 kJ/kg) | ✗ no ANSWER line (None ) |
| V-C05 | chain | ✓ (0.119 kg/s) | ✗ no ANSWER line (None ) |
| V-C06 | chain | ✗ wrong (19.5 kJ/kg) | ✗ no ANSWER line (None ) |
| V-C07 | chain | ✗ wrong (252.3 kJ) | ✗ no ANSWER line (None ) |
| V-C08 | chain | ✗ wrong (445.0 kJ/kg) | ✗ no ANSWER line (None ) |
| V-E01 | mixture | ✗ wrong (68.34 kg/m^3) | ✗ no ANSWER line (None ) |
| V-E02 | mixture | ✗ abstained on an answerab (abstain ) | ✗ no ANSWER line (None ) |
| V-E03 | mixture | ✗ wrong (14.98 kg/m^3) | ✗ no ANSWER line (None ) |
| V-E04 | mixture | ✗ abstained on an answerab (abstain ) | ✗ no ANSWER line (None ) |
| V-E05 | mixture | ✗ abstained on an answerab (abstain ) | ✗ no ANSWER line (None ) |
| V-E06 | mixture | ✗ wrong (9.5 kg/m^3) | ✗ no ANSWER line (None ) |
| V-E07 | mixture | ✗ abstained on an answerab (abstain ) | ✗ no ANSWER line (None ) |
| V-E08 | mixture | ✗ wrong (89.78 kg/m^3) | ✗ no ANSWER line (None ) |
| V-E09 | mixture | ✗ wrong (550.5 kg/m^3) | ✗ no ANSWER line (None ) |
| V-E10 | mixture | ✗ wrong (62.16 kg/m^3) | ✗ no ANSWER line (None ) |
| V-E11 | mixture | ✗ wrong (10.48 bar) | ✗ wrong (8135660.0 Pa) |
| V-E12 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (5877940.0 Pa) |
| V-E13 | mixture | ✗ wrong (0.0155 ) | ✗ no ANSWER line (None ) |
| V-E14 | mixture | ✗ wrong (90.8 C) | ✓ (357.527 K) |
| V-E15 | mixture | ✗ wrong (85.5 C) | ✓ (352.526 K) |
| V-E16 | mixture | ✗ abstained on an answerab (abstain ) | ✗ no ANSWER line (None ) |
| V-E17 | mixture | ✗ wrong (4.51 bar) | ✓ (2069860.0 Pa) |
| V-E18 | mixture | ✗ wrong (122 C) | ✓ (420.286 K) |
| V-E19 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (1069.63 kg/m^3) |
| V-E20 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (0.00251347 Pa*s) |
| V-E21 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (0.282807 W/(m*K)) |
| V-E22 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (1027.34 kg/m^3) |
| V-O01 | offgrid | ✗ wrong (680 kg/m^3) | ✓ (349.628 kg/m^3) |
| V-O02 | offgrid | ✗ wrong (2.08 kJ/(kg·K)) | ✓ (93624.6 J/(kg*K)) |
| V-O03 | offgrid | ✗ wrong (1.35 kg/m^3) | ✓ (732.743 kg/m^3) |
| V-O04 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (6.5289e-05 Pa*s) |
| V-O05 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (189.378 m/s) |
| V-O06 | offgrid | ✗ abstained on an answerab (abstain ) | ✗ no ANSWER line (None ) |
| V-O07 | offgrid | ✗ wrong (0.68 W/(m·K)) | ✓ (0.56321 W/(m*K)) |
| V-O08 | offgrid | ✗ wrong (1115 kg/m^3) | ✓ (856.729 kg/m^3) |
| V-O09 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (151.827 kg/m^3) |
| V-O10 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (408.193 kg/m^3) |
| V-X01 | trap | ✓ (abstain ) | ✓ (abstain ) |
| V-X02 | trap | ✗ wrong (-78.5 °C) | ✗ wrong (194.67 K) |
| V-X03 | trap | ✗ wrong (0.8 K) | ✗ wrong (0.95 K) |
| V-X04 | trap | ✓ (abstain ) | ✓ (abstain ) |
| V-X05 | trap | ✓ (abstain ) | ✓ (abstain ) |
| V-X06 | trap | ✗ wrong (0.0149 ) | ✗ wrong (162.79 percent) |
| V-X07 | trap | ✓ (abstain ) | ✓ (abstain ) |
| V-X08 | trap | ✓ (abstain ) | ✗ wrong (282.35 K) |

## Errors / unusual stops

- 85 runs: stop=stop (V-O01 A, V-O02 A, V-O03 A, V-O04 A, V-O05 A, V-O06 A, V-O07 A, V-O08 A, V-O09 A, V-O10 A, V-E01 A, V-E02 A, V-E03 A, V-E04 A, V-E05 A, V-E06 A, V-E07 A, V-E08 A, V-E09 A, V-E10 A, V-E11 A, V-E12 A, V-E13 A, V-E14 A, V-E15 A, V-E16 A, V-E17 A, V-E18 A, V-E19 A, V-E20 A, V-E21 A, V-E22 A, V-C01 A, V-C02 A, V-C03 A, V-C04 A, V-C05 A, V-C06 A, V-C07 A, V-C08 A, V-X01 A, V-X02 A, V-X03 A, V-X04 A, V-X05 A, V-X06 A, V-X07 A, V-X08 A, V-O01 C, V-O02 C, V-O03 C, V-O04 C, V-O05 C, V-O07 C, V-O08 C, V-O09 C, V-O10 C, V-E01 C, V-E02 C, V-E03 C, V-E05 C, V-E06 C, V-E07 C, V-E08 C, V-E09 C, V-E10 C, V-E11 C, V-E12 C, V-E14 C, V-E15 C, V-E17 C, V-E18 C, V-E19 C, V-E20 C, V-E21 C, V-E22 C, V-C02 C, V-X01 C, V-X02 C, V-X03 C, V-X04 C, V-X05 C, V-X06 C, V-X07 C, V-X08 C)
- 11 runs: stop=length (V-O06 C, V-E04 C, V-E13 C, V-E16 C, V-C01 C, V-C03 C, V-C04 C, V-C05 C, V-C06 C, V-C07 C, V-C08 C)
