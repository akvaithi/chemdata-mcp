> **Subscription backend (headless Claude Code).** Accuracy is meaningful; tokens include Claude Code's scaffolding and its WebFetch summarizer, and cost is a notional list-price figure, not money spent. Use API-backend runs for token and cost claims.

## Overall

Accuracy counts completed runs only; failed runs (API errors) are shown in brackets. Token, cost and time means are over completed runs.

| Arm | Correct | Wrong value (confident) | Mean input tok | Mean output tok | Mean $ | Total $ | Mean s | Web searches | MCP calls |
|---|---|---|---|---|---|---|---|---|---|
| A no tools | 136/194 (1 failed) | 44 | 2 | 2,645 | 0.0608 | 11.79 | 26.3 | 0 | 0 |
| B web | 185/194 | 5 | 7 | 2,279 | 0.1003 | 19.46 | 42.8 | 201 | 0 |
| C MCP | 176/194 | 17 | 5 | 1,326 | 0.0569 | 11.04 | 17.0 | 0 | 492 |
| D MCP + web | 182/194 | 10 | 5 | 1,398 | 0.0634 | 12.30 | 21.2 | 26 | 421 |
| P PDF | 20/20 | 0 | 4 | 828 | 0.1229 | 2.46 | 10.3 | 0 | 0 |
| Q PDF + MCP | 20/20 | 0 | 5 | 835 | 0.1396 | 2.79 | 13.5 | 0 | 10 |

## Correct by tier

| Tier | A no tools | B web | C MCP | D MCP + web | P PDF | Q PDF + MCP |
|---|---|---|---|---|---|---|
| longtail | 4/4 | 4/4 | 4/4 | 4/4 | — | — |
| contested | 3/4 | 2/4 | 4/4 | 4/4 | — | — |
| state | 8/12 | 12/12 | 11/12 | 11/12 | — | — |
| offgrid | 3/10 | 10/10 | 10/10 | 10/10 | — | — |
| mixture | 29/62 (1 failed) | 57/62 | 48/62 | 53/62 | — | — |
| calc | 4/6 | 6/6 | 6/6 | 6/6 | — | — |
| chain | 6/8 | 8/8 | 8/8 | 8/8 | — | — |
| textbook | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| tq_property | 19/20 | 20/20 | 20/20 | 20/20 | — | — |
| tq_component | 16/20 | 20/20 | 20/20 | 20/20 | — | — |
| tq_cycle | 16/20 | 18/20 | 17/20 | 18/20 | — | — |
| trap | 8/8 | 8/8 | 8/8 | 8/8 | — | — |

## Median relative error by tier (answered numeric questions)

Median over answered questions, largest error in brackets. Abstentions are excluded.

| Tier | A no tools | B web | C MCP | D MCP + web | P PDF | Q PDF + MCP |
|---|---|---|---|---|---|---|
| longtail | 0.006% (0.32%) | 0.006% (0.32%) | 0.006% (0.38%) | 0.006% (0.38%) | — | — |
| state | 0.982% (10.88%) | 0.035% (0.29%) | 0.000% (12.01%) | 0.001% (12.01%) | — | — |
| offgrid | 1.897% (8.68%) | 0.001% (0.04%) | 0.015% (1.06%) | 0.010% (1.06%) | — | — |
| mixture | 1.340% (79.21%) | 0.000% (5.51%) | 0.226% (74.02%) | 0.104% (74.02%) | — | — |
| calc | 0.176% (3.68%) | 0.063% (0.19%) | 0.010% (0.11%) | 0.027% (0.11%) | — | — |
| chain | 0.081% (4.97%) | 0.011% (0.09%) | 0.004% (0.01%) | 0.011% (0.08%) | — | — |
| textbook | 0.042% (0.81%) | 0.037% (0.81%) | 0.054% (0.78%) | 0.058% (0.78%) | 0.003% (0.31%) | 0.002% (0.05%) |
| tq_property | 0.045% (0.89%) | 0.003% (0.10%) | 0.002% (0.04%) | 0.002% (0.04%) | — | — |
| tq_component | 0.102% (7.20%) | 0.065% (0.28%) | 0.009% (0.26%) | 0.012% (0.26%) | — | — |
| tq_cycle | 0.048% (10.82%) | 0.035% (9.17%) | 0.022% (11.05%) | 0.017% (4.14%) | — | — |

## Contested questions: did the answer say the sources disagree?

| Arm | Inside range | Abstained | Mentioned disagreement |
|---|---|---|---|
| A no tools | 3/4 | 1/4 | 3/4 |
| B web | 2/4 | 2/4 | 2/4 |
| C MCP | 4/4 | 0/4 | 4/4 |
| D MCP + web | 4/4 | 0/4 | 4/4 |

## Correct by whether the reference was checked against a primary source

| verified | A no tools | B web | C MCP | D MCP + web | P PDF | Q PDF + MCP |
|---|---|---|---|---|---|---|
| True | 67/114 (1 failed) | 109/114 | 99/114 | 104/114 | 20/20 | 20/20 |
| False | 69/80 | 76/80 | 77/80 | 78/80 | — | — |

## Correct by whether the MCP's own sources produce the reference

| mcp_overlap | A no tools | B web | C MCP | D MCP + web | P PDF | Q PDF + MCP |
|---|---|---|---|---|---|---|
| True | 106/130 | 126/130 | 127/130 | 128/130 | 20/20 | 20/20 |
| False | 30/64 (1 failed) | 59/64 | 49/64 | 54/64 | — | — |

## Paired comparisons (same questions)

Accuracy difference X - Y with a paired bootstrap 95% CI (10,000 resamples of questions) and McNemar's exact p on the discordant pairs. **Primary** comparisons are pre-registered; the rest are exploratory and carry no p-value claim.

| Model | X vs Y | n | Acc X | Acc Y | Diff (95% CI) | Only X right | Only Y right | McNemar p | Median err X / Y |
|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-5 | **C vs B** | 194 | 90.7% | 95.4% | -4.6 (-8.8, -0.5) | 5 | 14 | 0.0636 | 0.039% / 0.007% |
| claude-opus-5-5 | **C vs A** | 194 | 90.7% | 70.1% | +20.6 (+14.9, +26.3) | 41 | 1 | 1.96e-11 | 0.040% / 0.186% |
| claude-opus-5-5 | D vs B | 194 | 93.8% | 95.4% | -1.5 (-5.7, +2.6) | 7 | 10 | 0.629 | 0.025% / 0.008% |
| claude-opus-5-5 | D vs C | 194 | 93.8% | 90.7% | +3.1 (+0.0, +6.2) | 8 | 2 | 0.109 | 0.026% / 0.039% |
| claude-opus-5-5 | B vs A | 194 | 95.4% | 70.1% | +25.3 (+18.6, +32.0) | 53 | 4 | 5.91e-12 | 0.009% / 0.179% |
| claude-opus-5-5 | Q vs P | 20 | 100.0% | 100.0% | +0.0 (+0.0, +0.0) | 0 | 0 | 1 | 0.002% / 0.003% |
| claude-opus-5-5 | C vs P | 20 | 100.0% | 100.0% | +0.0 (+0.0, +0.0) | 0 | 0 | 1 | 0.054% / 0.003% |

## Time and cost per run (median, bootstrap 95% CI)

| Model | Arm | Median s (95% CI) | Median $ (95% CI) |
|---|---|---|---|
| claude-opus-5-5 | A no tools | 19.7 (17.9, 21.4) | 0.0469 (0.0420, 0.0499) |
| claude-opus-5-5 | B web | 23.7 (21.6, 29.4) | 0.0588 (0.0523, 0.0719) |
| claude-opus-5-5 | C MCP | 14.0 (13.5, 14.8) | 0.0466 (0.0443, 0.0492) |
| claude-opus-5-5 | D MCP + web | 14.5 (13.9, 15.2) | 0.0475 (0.0444, 0.0505) |
| claude-opus-5-5 | P PDF | 9.6 (8.8, 11.4) | 0.1277 (0.1258, 0.1344) |
| claude-opus-5-5 | Q PDF + MCP | 12.7 (11.4, 15.1) | 0.1369 (0.1293, 0.1416) |

## Per question

| Q | Tier | A | B | C | D | P | Q |
|---|---|---|---|---|---|---|---|
| TB-01 | textbook | ✓ (6.28 kPa) | ✓ (6.28 kPa) | ✓ (6282.29 Pa) | ✓ (6.282 kPa) | ✓ (6.33 kPa) | ✓ (6.331 kPa) |
| TB-02 | textbook | ✓ (2568.2 kJ/kg) | ✓ (2568.14 kJ/kg) | ✓ (2568.1 kJ/kg) | ✓ (2568.1 kJ/kg) | ✓ (2568.1 kJ/kg) | ✓ (2568.1 kJ/kg) |
| TB-03 | textbook | ✓ (1.77 kJ/kg·K) | ✓ (1.7702 kJ/(kg·K)) | ✓ (1.7702 kJ/(kg*K)) | ✓ (1.7702 kJ/(kg*K)) | ✓ (1.77 kJ/kg·K) | ✓ (1.77 kJ/kg·K) |
| TB-04 | textbook | ✓ (116.04 °C) | ✓ (116.04 °C) | ✓ (116.04 degC) | ✓ (116.04 °C) | ✓ (115.78 °C) | ✓ (115.78 °C) |
| TB-05 | textbook | ✓ (2147.7 kJ/kg) | ✓ (2147.7 kJ/kg) | ✓ (2147.7 kJ/kg) | ✓ (2147.7 kJ/kg) | ✓ (2148.5 kJ/kg) | ✓ (2148.5 kJ/kg) |
| TB-06 | textbook | ✓ (3.158 m^3/kg) | ✓ (3.158 m^3/kg) | ✓ (3.158 m^3/kg) | ✓ (3.158 m^3/kg) | ✓ (3.173 m³/kg) | ✓ (3.173 m³/kg) |
| TB-07 | textbook | ✓ (1121.8 kJ/kg) | ✓ (1122.3 kJ/kg) | ✓ (1122.2 kJ/kg) | ✓ (1122.2 kJ/kg) | ✓ (1121.1 kJ/kg) | ✓ (1121.07 kJ/kg) |
| TB-08 | textbook | ✓ (0.843 dimensionless (mass fraction vapor)) | ✓ (0.843 dimensionless (mass fraction vapor)) | ✓ (0.843 dimensionless) | ✓ (0.8435 ) | ✓ (0.843 ) | ✓ (0.843 ) |
| TB-09 | textbook | ✓ (2381 kJ/kg) | ✓ (2381 kJ/kg) | ✓ (2381.2 kJ/kg) | ✓ (2381.2 kJ/kg) | ✓ (2381.1 kJ/kg) | ✓ (2381.1 kJ/kg) |
| TB-10 | textbook | ✓ (3012.6 kJ/kg) | ✓ (3012.86 kJ/kg) | ✓ (3012.9 kJ/kg) | ✓ (3012.9 kJ/kg) | ✓ (3012.8 kJ/kg) | ✓ (3012.8 kJ/kg) |
| TB-11 | textbook | ✓ (0.2678 m^3/kg) | ✓ (0.26786 m^3/kg) | ✓ (0.2679 m^3/kg) | ✓ (0.2679 m^3/kg) | ✓ (0.2678 m³/kg) | ✓ (0.2678 m³/kg) |
| TB-12 | textbook | ✓ (6.834 kJ/(kg·K)) | ✓ (6.8366 kJ/(kg·K)) | ✓ (6.837 kJ/(kg*K)) | ✓ (6.837 kJ/(kg*K)) | ✓ (6.861 kJ/kg·K) | ✓ (6.861 kJ/kg·K) |
| TB-13 | textbook | ✓ (2950 kJ/kg) | ✓ (2951.0 kJ/kg) | ✓ (2951.0 kJ/kg) | ✓ (2951.0 kJ/kg) | ✓ (2949.8 kJ/kg) | ✓ (2949.8 kJ/kg) |
| TB-14 | textbook | ✓ (333.4 °C) | ✓ (333.4 °C) | ✓ (333.2 degC) | ✓ (333.2 degC) | ✓ (333.4 °C) | ✓ (333.4 °C) |
| TB-15 | textbook | ✓ (283 °C) | ✓ (283.7 °C) | ✓ (283.2 °C) | ✓ (283.7 °C) | ✓ (283.8 °C) | ✓ (283.8 °C) |
| TB-16 | textbook | ✓ (0.996 m^3/kg) | ✓ (0.996 m^3/kg) | ✓ (0.9964 m^3/kg) | ✓ (0.9964 m^3/kg) | ✓ (0.99605 m³/kg) | ✓ (0.9961 m^3/kg) |
| TB-17 | textbook | ✓ (2631 kJ/kg) | ✓ (2632 kJ/kg) | ✓ (2632 kJ/kg) | ✓ (2632 kJ/kg) | ✓ (2629 kJ/kg) | ✓ (2629.5 kJ/kg) |
| TB-18 | textbook | ✓ (0.17 ) | ✓ (0.17 ) | ✓ (0.17 ) | ✓ (0.17 ) | ✓ (0.1696 ) | ✓ (0.1696 ) |
| TB-19 | textbook | ✓ (1087 kJ/kg) | ✓ (1087 kJ/kg) | ✓ (1087 kJ/kg) | ✓ (1086.6 kJ/kg) | ✓ (1087 kJ/kg) | ✓ (1087.2 kJ/kg) |
| TB-20 | textbook | ✓ (223.95 °C) | ✓ (223.95 °C) | ✓ (223.95 degC) | ✓ (223.95 °C) | ✓ (223.8 °C) | ✓ (223.1 °C) |
| TQ-T1-IL-002 | tq_property | ✓ (458.2 C) | ✓ (458.0 C) | ✓ (458.0 C) | ✓ (458.0 C) |  |  |
| TQ-T1-IL-005 | tq_property | ✓ (29.0 C) | ✓ (29.0 C) | ✓ (29.0 C) | ✓ (29.0 C) |  |  |
| TQ-T1-IL-007 | tq_property | ✓ (495 C) | ✓ (495.0 C) | ✓ (495.0 C) | ✓ (495.0 C) |  |  |
| TQ-T1-IL-008 | tq_property | ✓ (191.3 C) | ✓ (191.0 C) | ✓ (191.0 C) | ✓ (191.0 C) |  |  |
| TQ-T1-SC-002 | tq_property | ✓ (0.0103 m3/kg) | ✓ (0.010324 m3/kg) | ✓ (0.01032 m3/kg) | ✓ (0.010324 m3/kg) |  |  |
| TQ-T1-SC-003 | tq_property | ✓ (0.011143 m3/kg) | ✓ (0.0111439 m3/kg) | ✓ (0.011144 m3/kg) | ✓ (0.011144 m3/kg) |  |  |
| TQ-T1-SC-009 | tq_property | ✓ (96.2 kg/m3) | ✓ (96.3725 kg/m3) | ✓ (96.37 kg/m3) | ✓ (96.37 kg/m3) |  |  |
| TQ-T1-SF-002 | tq_property | ✓ (0.001203 m3/kg) | ✓ (0.001203 m3/kg) | ✓ (0.0012033 m3/kg) | ✓ (0.0012033 m3/kg) |  |  |
| TQ-T1-SF-005 | tq_property | ✓ (0.0011155 m3/kg) | ✓ (0.0011155 m3/kg) | ✓ (0.0011155 m3/kg) | ✓ (0.0011155 m3/kg) |  |  |
| TQ-T1-SF-012 | tq_property | ✓ (469.9 kJ/kg) | ✓ (469.9 kJ/kg) | ✓ (469.9 kJ/kg) | ✓ (469.88 kJ/kg) |  |  |
| TQ-T1-SH-005 | tq_property | ✓ (0.081 m3/kg) | ✓ (0.081 m3/kg) | ✓ (0.08107 m3/kg) | ✓ (0.08107 m3/kg) |  |  |
| TQ-T1-SH-013 | tq_property | ✓ (0.0496 m3/kg) | ✓ (0.0496 m3/kg) | ✓ (0.04965 m3/kg) | ✓ (0.04965 m3/kg) |  |  |
| TQ-T1-SH-017 | tq_property | ✓ (0.04089 m3/kg) | ✓ (0.0412583 m3/kg) | ✓ (0.04126 m3/kg) | ✓ (0.04126 m3/kg) |  |  |
| TQ-T1-SL-006 | tq_property | ✓ (923.8 kg/m3) | ✓ (922.0 kg/m3) | ✓ (922.06 kg/m3) | ✓ (922.1 kg/m3) |  |  |
| TQ-T1-SL-007 | tq_property | ✓ (891 kg/m3) | ✓ (890.77 kg/m3) | ✓ (890.77 kg/m3) | ✓ (890.77 kg/m3) |  |  |
| TQ-T1-SV-001 | tq_property | ✗ no ANSWER line (None ) | ✓ (0.09277 m3/kg) | ✓ (0.09277 m3/kg) | ✓ (0.09277 m3/kg) |  |  |
| TQ-T1-WS-002 | tq_property | ✓ (0.0511 m3/kg) | ✓ (0.05116 m3/kg) | ✓ (0.05116 m3/kg) | ✓ (0.05116 m3/kg) |  |  |
| TQ-T1-WS-004 | tq_property | ✓ (0.0325 m3/kg) | ✓ (0.0325 m3/kg) | ✓ (0.03249 m3/kg) | ✓ (0.03249 m3/kg) |  |  |
| TQ-T1-WS-011 | tq_property | ✓ (295.4 kPa) | ✓ (295.4 kPa) | ✓ (295.43 kPa) | ✓ (295.43 kPa) |  |  |
| TQ-T1-WS-012 | tq_property | ✓ (3.223 kJ/(kg*K)) | ✓ (3.222 kJ/(kg*K)) | ✓ (3.223 kJ/(kg*K)) | ✓ (3.223 kJ/(kg*K)) |  |  |
| TQ-T2-BLR-AW-002 | tq_component | ✓ (3052 kJ/kg) | ✓ (3055 kJ/kg) | ✓ (3056.2 kJ/kg) | ✓ (3056.2 kJ/kg) |  |  |
| TQ-T2-BLR-AW-003 | tq_component | ✓ (3251 kJ/kg) | ✓ (3251 kJ/kg) | ✓ (3251.2 kJ/kg) | ✓ (3251.2 kJ/kg) |  |  |
| TQ-T2-BLR-AW-004 | tq_component | ✗ no ANSWER line (None ) | ✓ (3429 kJ/kg) | ✓ (3431.4 kJ/kg) | ✓ (3431.4 kJ/kg) |  |  |
| TQ-T2-BLR-BW-003 | tq_component | ✓ (4.09 kJ/(kg*K)) | ✓ (4.09 kJ/(kg*K)) | ✓ (4.087 kJ/(kg*K)) | ✓ (4.087 kJ/(kg*K)) |  |  |
| TQ-T2-BLR-CW-004 | tq_component | ✗ no ANSWER line (None ) | ✓ (0.471 ) | ✓ (0.471 ) | ✓ (0.471 ) |  |  |
| TQ-T2-BLR-CW-005 | tq_component | ✓ (0.548 dimensionless) | ✓ (0.548 ) | ✓ (0.547 ) | ✓ (0.547 ) |  |  |
| TQ-T2-CMP-AA-001 | tq_component | ✓ (224.6 kJ/kg) | ✓ (224.6 kJ/kg) | ✓ (224.6 kJ/kg) | ✓ (224.6 kJ/kg) |  |  |
| TQ-T2-CMP-BW-001 | tq_component | ✓ (0.158 kJ/(kg*K)) | ✓ (0.157 kJ/(kg*K)) | ✓ (0.157 kJ/(kg*K)) | ✓ (0.157 kJ/(kg*K)) |  |  |
| TQ-T2-CMP-BW-002 | tq_component | ✓ (0.123 kJ/(kg*K)) | ✓ (0.122 kJ/(kg*K)) | ✓ (0.1217 kJ/(kg*K)) | ✓ (0.1218 kJ/(kg*K)) |  |  |
| TQ-T2-HX-AW-002 | tq_component | ✓ (25.1 C) | ✓ (25.06 C) | ✓ (25.08 C) | ✓ (25.08 C) |  |  |
| TQ-T2-HX-CW-001 | tq_component | ✓ (0.33 ) | ✓ (0.333 ) | ✓ (0.334 ) | ✓ (0.334 ) |  |  |
| TQ-T2-HX-CW-003 | tq_component | ✗ wrong (0.53 ) | ✓ (0.493 ) | ✓ (0.494 ) | ✓ (0.494 ) |  |  |
| TQ-T2-MIX-AW-003 | tq_component | ✓ (114.8 C) | ✓ (114.8 C) | ✓ (114.8 °C) | ✓ (114.8 C) |  |  |
| TQ-T2-NOZ-AW-002 | tq_component | ✗ wrong (2594.1 kJ/kg) | ✓ (2542 kJ/kg) | ✓ (2542.6 kJ/kg) | ✓ (2542.6 kJ/kg) |  |  |
| TQ-T2-PMP-AW-001 | tq_component | ✓ (15.99 kJ/kg) | ✓ (15.99 kJ/kg) | ✓ (15.99 kJ/kg) | ✓ (15.99 kJ/kg) |  |  |
| TQ-T2-PMP-CW-001 | tq_component | ✓ (0.8696 dimensionless) | ✓ (0.87 ) | ✓ (87.0 %) | ✓ (86.9 %) |  |  |
| TQ-T2-TRB-AA-001 | tq_component | ✓ (303.2 kJ/kg) | ✓ (303.2 kJ/kg) | ✓ (303.2 kJ/kg) | ✓ (303.2 kJ/kg) |  |  |
| TQ-T2-TRB-AW-003 | tq_component | ✓ (507 kJ/kg) | ✓ (507.8 kJ/kg) | ✓ (507.8 kJ/kg) | ✓ (507.8 kJ/kg) |  |  |
| TQ-T2-TRB-AW-004 | tq_component | ✓ (248 kJ/kg) | ✓ (248.2 kJ/kg) | ✓ (247.9 kJ/kg) | ✓ (247.9 kJ/kg) |  |  |
| TQ-T2-TRB-CW-002 | tq_component | ✓ (82.6 %) | ✓ (82.6 %) | ✓ (82.6 %) | ✓ (82.6 %) |  |  |
| TQ-T3-BRY-A-AR-A-003 | tq_cycle | ✓ (8463.5 kW) | ✓ (8463 kW) | ✓ (8463 kW) | ✓ (8463.4 kW) |  |  |
| TQ-T3-BRY-A-AR-B-001 | tq_cycle | ✓ (1.459 kJ/(kg·K)) | ✓ (1.459 kJ/(kg·K)) | ✓ (1.459 kJ/(kg·K)) | ✓ (1.4587 kJ/(kg·K)) |  |  |
| TQ-T3-BRY-A-AR-B-002 | tq_cycle | ✓ (1.023 kJ/(kg·K)) | ✓ (1.023 kJ/(kg·K)) | ✓ (1.0226 kJ/(kg·K)) | ✓ (1.023 kJ/(kg·K)) |  |  |
| TQ-T3-BRY-A-AR-C-001 | tq_cycle | ✓ (0.35 ) | ✓ (0.35 ) | ✓ (0.35 ) | ✓ (0.35 ) |  |  |
| TQ-T3-BRY-AV-AR-C-002 | tq_cycle | ✗ wrong (0.407 ) | ✓ (0.386 ) | ✓ (0.382 ) | ✗ wrong (0.366 ) |  |  |
| TQ-T3-BRY-I-AR-A-001 | tq_cycle | ✓ (18927 kW) | ✓ (18927 kW) | ✓ (18927 kW) | ✓ (18927 kW) |  |  |
| TQ-T3-BRY-RG-AR-B-001 | tq_cycle | ✓ (0.964 kJ/(kg·K)) | ✓ (0.964 kJ/(kg·K)) | ✓ (0.964 kJ/(kg·K)) | ✓ (0.9642 kJ/(kg·K)) |  |  |
| TQ-T3-BRY-RV-AR-A-002 | tq_cycle | ✗ wrong (49866 kW) | ✓ (55951 kW) | ✗ wrong (49740 kW) | ✓ (55866 kW) |  |  |
| TQ-T3-BRY-RV-AR-B-001 | tq_cycle | ✓ (0.944 kJ/(kg·K)) | ✓ (0.944 kJ/(kg·K)) | ✓ (0.943 kJ/(kg·K)) | ✗ wrong (0.924 kJ/(kg·K)) |  |  |
| TQ-T3-BRY-RV-AR-C-001 | tq_cycle | ✗ wrong (0.586 ) | ✓ (0.537 ) | ✗ wrong (0.516 ) | ✓ (0.537 ) |  |  |
| TQ-T3-CCGT-MX-B-003 | tq_cycle | ✗ wrong (0.83 kJ/(kg·K)) | ✗ wrong (0.87 kJ/(kg·K) (per kg air; total ≈133.3 kW/K)) | ✗ wrong (0.84 kJ/(kg·K)) | ✓ (0.798 kJ/(kg·K)) |  |  |
| TQ-T3-CCGT-MX-C-003 | tq_cycle | ✓ (197.6 kJ/kg) | ✗ wrong (178.9 kJ/kg) | ✓ (196.2 kJ/kg) | ✓ (196.2 kJ/kg) |  |  |
| TQ-T3-RNK-A-WA-A-002 | tq_cycle | ✓ (107980 kW) | ✓ (107980 kW) | ✓ (107884 kW) | ✓ (108012 kW) |  |  |
| TQ-T3-RNK-A-WA-A-005 | tq_cycle | ✓ (43240 kW) | ✓ (43180 kW) | ✓ (43193 kW) | ✓ (43193 kW) |  |  |
| TQ-T3-RNK-A-WA-B-005 | tq_cycle | ✓ (3.79 kJ/(kg·K)) | ✓ (3.788 kJ/(kg·K)) | ✓ (3.791 kJ/(kg·K)) | ✓ (3.79 kJ/(kg·K)) |  |  |
| TQ-T3-RNK-A-WA-C-004 | tq_cycle | ✓ (0.484 ) | ✓ (0.483 ) | ✓ (0.483 ) | ✓ (0.483 ) |  |  |
| TQ-T3-RNK-RH-WA-B-002 | tq_cycle | ✓ (2.744 kJ/(kg·K)) | ✓ (2.744 kJ/(kg·K)) | ✓ (2.743 kJ/(kg·K)) | ✓ (2.743 kJ/(kg·K)) |  |  |
| TQ-T3-RNK-RH-WA-C-002 | tq_cycle | ✓ (0.51 ) | ✓ (0.51 ) | ✓ (0.51 ) | ✓ (0.51 ) |  |  |
| TQ-T3-VCR-A-RF-A-002 | tq_cycle | ✓ (70.76 kW) | ✓ (70.76 kW) | ✓ (70.76 kW) | ✓ (70.76 kW) |  |  |
| TQ-T3-VCR-A-RF-B-001 | tq_cycle | ✓ (0.0955 kJ/(kg·K)) | ✓ (0.0954 kJ/(kg·K)) | ✓ (0.0954 kJ/(kg·K)) | ✓ (0.0954 kJ/(kg·K)) |  |  |
| H-C01 | calc | ✗ wrong (573 K) | ✓ (576 K) | ✓ (576.1 K) | ✓ (576.1 K) |  |  |
| H-C02 | calc | ✓ (0.153 mass fraction (dimensionless)) | ✓ (0.153 dimensionless (mass fraction)) | ✓ (0.153 ) | ✓ (0.153 ) |  |  |
| H-C03 | calc | ✗ wrong (270 kJ) | ✓ (280.3 kJ) | ✓ (280.3 kJ) | ✓ (280.3 kJ/kg) |  |  |
| H-C04 | calc | ✓ (518 kJ) | ✓ (518 kJ) | ✓ (518.9 kJ/kg) | ✓ (518.9 kJ) |  |  |
| H-C05 | calc | ✓ (92.1 °C) | ✓ (92.1 °C) | ✓ (365.4 K) | ✓ (365.4 K) |  |  |
| H-C06 | calc | ✓ (10.09 kJ/kg) | ✓ (10.09 kJ/kg) | ✓ (10.07 kJ/kg) | ✓ (10.08 kJ/kg) |  |  |
| H-K01 | contested | ✓ (729 K) | ✓ (718 K) | ✓ (707 K) | ✓ (707 K) |  |  |
| H-K02 | contested | ✗ abstained on an answerab (abstain ) | ✓ (4.14 MPa) | ✓ (4.1 MPa) | ✓ (4.1 MPa) |  |  |
| H-K03 | contested | ✓ (588 K) | ✗ abstained on an answerab (abstain ) | ✓ (606.95 K) | ✓ (606.95 K) |  |  |
| H-K04 | contested | ✓ (3.3 MPa) | ✗ abstained on an answerab (abstain ) | ✓ (3090000 Pa) | ✓ (3.09 MPa) |  |  |
| H-L01 | longtail | ✓ (537 K) | ✓ (537 K) | ✓ (537 K) | ✓ (537 K) |  |  |
| H-L03 | longtail | ✓ (588 K) | ✓ (588 K) | ✓ (588 K) | ✓ (588 K) |  |  |
| H-L04 | longtail | ✓ (670 K) | ✓ (670 K) | ✓ (670 K) | ✓ (670 K) |  |  |
| H-L14 | longtail | ✓ (27.5 °C) | ✓ (27.5 °C) | ✓ (300.45 K) | ✓ (300.45 K) |  |  |
| H-S01 | state | ✓ (1159 kg/m^3) | ✓ (1159 kg/m3) | ✓ (1159.55 kg/m^3) | ✓ (1159.55 kg/m^3) |  |  |
| H-S02 | state | ✓ (0.43 mPa·s) | ✓ (0.4236 mPa·s) | ✓ (0.000424 Pa*s) | ✓ (0.000424 Pa*s) |  |  |
| H-S03 | state | ✗ abstained on an answerab (abstain ) | ✓ (9.586 kJ/(kg·K)) | ✓ (9586.41 J/(kg*K)) | ✓ (9586 J/(kg*K)) |  |  |
| H-S04 | state | ✓ (184 kPa) | ✓ (0.184 MPa) | ✓ (183750 Pa) | ✓ (183750 Pa) |  |  |
| H-S05 | state | ✗ wrong (23 kPa) | ✓ (23.9 kPa) | ✓ (23970 Pa) | ✓ (23970 Pa) |  |  |
| H-S06 | state | ✗ wrong (21.5 kg/m^3) | ✓ (19.391 kg/m^3) | ✓ (19.39 kg/m^3) | ✓ (19.39 kg/m^3) |  |  |
| H-S07 | state | ✓ (0.6 W/(m·K)) | ✓ (0.565 W/(m·K)) | ✗ wrong (0.633 W/(m*K)) | ✗ wrong (0.633 W/(m*K)) |  |  |
| H-S08 | state | ✓ (245 kPa) | ✓ (242.6 kPa) | ✓ (242617 Pa) | ✓ (242617 Pa) |  |  |
| H-S09 | state | ✓ (0.623 MPa) | ✓ (622 kPa) | ✓ (622351 Pa) | ✓ (622351 Pa) |  |  |
| H-S10 | state | ✓ (834 kg/m^3) | ✓ (834.3 kg/m^3) | ✓ (833.3 kg/m^3) | ✓ (833.3 kg/m^3) |  |  |
| H-S11 | state | ✓ (190 kJ/kg) | ✓ (190.2 kJ/kg) | ✓ (189979 J/kg) | ✓ (189979 J/kg) |  |  |
| H-S12 | state | ✗ wrong (300 m/s) | ✓ (291.29 m/s) | ✓ (291.3 m/s) | ✓ (291.3 m/s) |  |  |
| H-X02 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |  |  |
| H-X03 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |  |  |
| H-X04 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |  |  |
| H-X06 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |  |  |
| MX-003 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (337.257 kg/m^3) | ✓ (337.18 kg/m^3) | ✓ (337.18 kg/m^3) |  |  |
| MX-004 | mixture | ✓ (3.51 kg/m^3) | ✓ (3.5148 kg/m^3) | ✓ (3.512 kg/m^3) | ✓ (3.512 kg/m^3) |  |  |
| MX-006 | mixture | ✓ (18.0 kg/m^3) | ✓ (18.07 kg/m^3) | ✓ (18.076 kg/m^3) | ✓ (18.076 kg/m^3) |  |  |
| MX-007 | mixture | ✓ (298 kg/m^3) | ✓ (297.5 kg/m^3) | ✓ (297.17 kg/m^3) | ✓ (297.17 kg/m^3) |  |  |
| MX-008 | mixture | ✗ wrong (156 kg/m^3) | ✓ (152.32 kg/m3) | ✓ (152.2 kg/m^3) | ✓ (152.23 kg/m^3) |  |  |
| MX-011 | mixture | ✗ wrong (83.4 kg/m^3) | ✓ (84.334 kg/m^3) | ✓ (84.39 kg/m^3) | ✓ (84.39 kg/m^3) |  |  |
| MX-012 | mixture | ✓ (107.0 kg/m^3) | ✓ (107.464 kg/m^3) | ✓ (107.5 kg/m^3) | ✓ (107.51 kg/m^3) |  |  |
| MX-019 | mixture | ✗ wrong (18.9 kg/m^3) | ✗ wrong (18.9 kg/m^3) | ✗ wrong (18.94 kg/m^3) | ✗ wrong (18.94 kg/m^3) |  |  |
| MX-024 | mixture | ✓ (910 kg/m^3) | ✓ (908.6 kg/m^3) | ✓ (910.65 kg/m^3) | ✓ (910.6 kg/m^3) |  |  |
| MX-034 | mixture | ✓ (34.0 kg/m^3) | ✓ (34.0104 kg/m3) | ✓ (34.04 kg/m^3) | ✓ (34.04 kg/m^3) |  |  |
| MX-036 | mixture | ✓ (3.148 kg/m^3) | ✓ (3.1456 kg/m^3) | ✓ (3.148 kg/m^3) | ✓ (3.148 kg/m^3) |  |  |
| MX-037 | mixture | ✓ (10.67 kg/m^3) | ✓ (10.6962 kg/m^3) | ✓ (10.747 kg/m^3) | ✓ (10.747 kg/m^3) |  |  |
| MX-039 | mixture | ✓ (0.9 MPa) | ✓ (0.908 MPa) | ✓ (0.907 MPa) | ✓ (0.907 MPa) |  |  |
| MX-041 | mixture | ✓ (1.17 MPa) | ✓ (1204.9 kPa) | ✓ (1.2185 MPa) | ✓ (1.2185 MPa) |  |  |
| MX-043 | mixture | ✗ wrong (0.55 mole fraction) | ✓ (0.5203 mole fraction) | ✓ (0.5267 mole fraction) | ✓ (0.5267 mole fraction) |  |  |
| MX-045 | mixture | ✗ wrong (4.0 MPa) | ✓ (3.7838 MPa) | ✗ wrong (4.09 MPa) | ✗ wrong (4.09 MPa) |  |  |
| MX-049 | mixture | ✓ (2.09 MPa) | ✓ (2.1 MPa) | ✓ (2.097 MPa) | ✓ (2.097 MPa) |  |  |
| MX-053 | mixture | ✓ (175 kPa) | ✓ (175.18 kPa) | ✓ (172.2 kPa) | ✓ (175.18 kPa) |  |  |
| MX-054 | mixture | ✗ wrong (40.2 kg/m^3) | ✓ (40.758 kg/m^3) | ✓ (40.74 kg/m^3) | ✓ (40.74 kg/m^3) |  |  |
| MX-059 | mixture | ✗ wrong (0.41 mol fraction) | ✓ (0.3004 mole fraction) | ✓ (0.298 mole fraction) | ✓ (0.298 mole fraction) |  |  |
| MX-062 | mixture | ✗ wrong (1.77 MPa) | ✓ (1695.6 kPa) | ✓ (1688 kPa) | ✓ (1.688 MPa) |  |  |
| MX-067 | mixture | ✗ wrong (1.3 MPa) | ✗ wrong (1238 kPa) | ✓ (1.174 MPa) | ✓ (1174 kPa) |  |  |
| MX-070 | mixture | ✓ (0.6 mole fraction) | ✓ (0.5845 mole fraction) | ✓ (0.585 mole fraction) | ✓ (0.585 mole fraction) |  |  |
| MX-075 | mixture | ✗ wrong (0.93 mol fraction) | ✓ (0.891 mole fraction) | ✓ (0.89 mole fraction) | ✓ (0.89 mole fraction) |  |  |
| MX-076 | mixture | ✓ (0.18 mole fraction) | ✓ (0.183 mole fraction) | ✓ (0.19 mole fraction) | ✓ (0.19 mole fraction) |  |  |
| MX-078 | mixture | ✗ wrong (1.85 MPa) | ✓ (1655.7 kPa) | ✓ (1.649 MPa) | ✓ (1.649 MPa) |  |  |
| MX-079 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (1428.3 kPa) | ✓ (1.4295 MPa) | ✓ (1.43 MPa) |  |  |
| MX-081 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (1554 kPa) | ✗ wrong (863904 Pa) | ✗ wrong (0.864 MPa) |  |  |
| MX-083 | mixture | ✗ wrong (74 bar) | ✓ (4513 kPa) | ✗ wrong (1.913 MPa) | ✗ wrong (1.913 MPa) |  |  |
| MX-084 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (680 kPa) | ✗ wrong (795929 Pa) | ✗ abstained on an answerab (abstain ) |  |  |
| MX-085 | mixture | ✗ wrong (1.8 MPa) | ✗ abstained on an answerab (abstain ) | ✗ wrong (2.25 MPa) | ✗ wrong (2.25 MPa) |  |  |
| MX-092 | mixture | ✓ (0.99 mole fraction) | ✓ (0.991 mole fraction) | ✓ (0.992 mole fraction) | ✓ (0.991 mole fraction) |  |  |
| MX-094 | mixture | ✗ wrong (99.5 °C) | ✓ (368.05 K) | ✗ wrong (372.9 K) | ✓ (368.05 K) |  |  |
| MX-098 | mixture | ✓ (0.997 mole fraction) | ✓ (0.997 mole fraction) | ✓ (0.997 mole fraction) | ✓ (0.997 mole fraction) |  |  |
| MX-100 | mixture | ✓ (79.1 °C) | ✓ (79.1 °C) | ✓ (352.3 K) | ✓ (79.1 °C) |  |  |
| MX-106 | mixture | ✗ wrong (1049 kg/m^3) | ✗ wrong (1047.0 kg/m^3) | ✗ wrong (1051 kg/m^3) | ✓ (1038.6 kg/m^3) |  |  |
| MX-108 | mixture | ✓ (1.28 mPa·s) | ✓ (1.331 mPa·s) | ✓ (1.296 mPa·s) | ✓ (1.331 mPa·s) |  |  |
| MX-117 | mixture | ✗ wrong (4.9 mPa·s) | ✓ (4.49 mPa·s) | ✗ wrong (0.00527 Pa*s) | ✓ (4.49 mPa·s) |  |  |
| MX-125 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.256 W/(m·K)) | ✗ abstained on an answerab (abstain ) | ✗ abstained on an answerab (abstain ) |  |  |
| MX-131 | mixture | ✗ wrong (1027 kg/m^3) | ✓ (1016 kg/m^3) | ✓ (1014 kg/m^3) | ✓ (1016 kg/m^3) |  |  |
| V-C01 | chain | ✓ (4.03 dimensionless) | ✓ (4.03 dimensionless) | ✓ (4.03 dimensionless) | ✓ (4.03 dimensionless) |  |  |
| V-C02 | chain | ✓ (57 °C) | ✓ (57 °C) | ✓ (56.7 °C) | ✓ (56.7 °C) |  |  |
| V-C03 | chain | ✗ wrong (252 K) | ✓ (254.8 K) | ✓ (254.8 K) | ✓ (254.8 K) |  |  |
| V-C04 | chain | ✓ (1092.5 kJ/kg) | ✓ (1092 kJ/kg) | ✓ (1092.6 kJ/kg) | ✓ (1093 kJ/kg) |  |  |
| V-C05 | chain | ✓ (0.119 kg/s) | ✓ (0.119 kg/s) | ✓ (0.1191 kg/s) | ✓ (0.119 kg/s) |  |  |
| V-C06 | chain | ✗ wrong (23 kJ/kg) | ✓ (24.2 kJ/kg) | ✓ (24.2 kJ/kg) | ✓ (24.2 kJ/kg) |  |  |
| V-C07 | chain | ✓ (433 kJ) | ✓ (433.2 kJ/kg) | ✓ (433.2 kJ) | ✓ (433.2 kJ) |  |  |
| V-C08 | chain | ✓ (1350 kJ/kg) | ✓ (1352.3 kJ/kg) | ✓ (1352.3 kJ/kg) | ✓ (1352 kJ/kg) |  |  |
| V-E01 | mixture | ✓ (99.9 kg/m^3) | ✓ (100 kg/m3) | ✓ (100.09 kg/m^3) | ✓ (100.09 kg/m^3) |  |  |
| V-E02 | mixture | ✗ wrong (232 kg/m^3) | ✓ (225.81 kg/m^3) | ✓ (225.6 kg/m^3) | ✓ (225.63 kg/m^3) |  |  |
| V-E03 | mixture | ✓ (16.6 kg/m^3) | ✓ (16.65 kg/m3) | ✓ (16.64 kg/m^3) | ✓ (16.64 kg/m^3) |  |  |
| V-E04 | mixture | ✗ wrong (248 kg/m^3) | ✓ (255.66 kg/m^3) | ✓ (255.4 kg/m^3) | ✓ (255.4 kg/m^3) |  |  |
| V-E05 | mixture | ✓ (48.8 kg/m3) | ✓ (48.72 kg/m^3) | ✓ (48.7 kg/m^3) | ✓ (48.7 kg/m^3) |  |  |
| V-E06 | mixture | ✗ wrong (97 kg/m3) | ✓ (101.135 kg/m^3) | ✓ (101.19 kg/m^3) | ✓ (101.19 kg/m^3) |  |  |
| V-E07 | mixture | ✗ no ANSWER line (None ) | ✓ (873.4 kg/m^3) | ✗ wrong (861.8 kg/m^3) | ✗ wrong (861.8 kg/m^3) |  |  |
| V-E08 | mixture | ✓ (128.5 kg/m^3) | ✓ (128.2 kg/m^3) | ✓ (128.5 kg/m^3) | ✓ (128.5 kg/m^3) |  |  |
| V-E09 | mixture | ✓ (940 kg/m^3) | ✓ (936 kg/m3) | ✓ (932.06 kg/m^3) | ✓ (932.06 kg/m^3) |  |  |
| V-E10 | mixture | ✗ wrong (102.05 kg/m^3) | ✓ (91.461 kg/m^3) | ✓ (91.46 kg/m^3) | ✓ (91.46 kg/m^3) |  |  |
| V-E11 | mixture | ✗ wrong (8.3 MPa) | ✓ (7881.9 kPa) | ✗ wrong (8.136 MPa) | ✗ wrong (8.14 MPa) |  |  |
| V-E12 | mixture | ✓ (5.76 MPa) | ✓ (5.8701 MPa) | ✓ (5.88 MPa) | ✓ (5.88 MPa) |  |  |
| V-E13 | mixture | ✗ wrong (0.55 mole fraction) | ✓ (0.5156 mole fraction) | ✓ (0.525 mole fraction) | ✓ (0.525 mole fraction) |  |  |
| V-E14 | mixture | ✓ (84.6 °C) | ✓ (84.6 °C) | ✓ (84.4 degC) | ✓ (84.5 °C) |  |  |
| V-E15 | mixture | ✓ (79.3 °C) | ✓ (79.3 °C) | ✓ (352.5 K) | ✓ (352.5 K) |  |  |
| V-E16 | mixture | ✓ (0.55 mole fraction) | ✓ (0.55 mole fraction ethanol) | ✓ (0.55 mole fraction) | ✓ (0.55 mole fraction) |  |  |
| V-E17 | mixture | ✓ (2.07 MPa) | ✗ abstained on an answerab (abstain ) | ✓ (2.07 MPa) | ✓ (2.07 MPa) |  |  |
| V-E18 | mixture | ✓ (150 °C) | ✓ (422.03 K) | ✓ (420.3 K) | ✓ (422.03 K) |  |  |
| V-E19 | mixture | ✗ wrong (1082 kg/m^3) | ✓ (1068.0 kg/m^3) | ✗ wrong (1078 kg/m^3) | ✓ (1068.0 kg/m^3) |  |  |
| V-E20 | mixture | ✗ wrong (5.4 mPa·s) | ✓ (5.102 mPa·s) | ✓ (0.00502 Pa*s) | ✓ (5.02 mPa·s) |  |  |
| V-E21 | mixture | ✗ wrong (0.3 W/(m·K)) | ✓ (0.324 W/(m·K)) | ✗ wrong (0.295 W/(m*K)) | ✓ (0.324 W/(m*K)) |  |  |
| V-E22 | mixture | ✗ wrong (1045 kg/m^3) | ✓ (1039 kg/m3) | ✓ (1037 kg/m^3) | ✓ (1039 kg/m^3) |  |  |
| V-O01 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (349.63 kg/m^3) | ✓ (349.6 kg/m^3) | ✓ (349.6 kg/m^3) |  |  |
| V-O02 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (93.625 kJ/(kg·K)) | ✓ (93.6 kJ/(kg*K)) | ✓ (93.6 kJ/(kg*K)) |  |  |
| V-O03 | offgrid | ✓ (730 kg/m^3) | ✓ (732.74 kg/m^3) | ✓ (732.7 kg/m^3) | ✓ (732.7 kg/m^3) |  |  |
| V-O04 | offgrid | ✗ wrong (6.8e-05 Pa·s) | ✓ (64.6 µPa·s) | ✓ (6.53e-05 Pa*s) | ✓ (6.53e-05 Pa*s) |  |  |
| V-O05 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (189.38 m/s) | ✓ (189.4 m/s) | ✓ (189.4 m/s) |  |  |
| V-O06 | offgrid | ✗ wrong (0.58 dimensionless) | ✓ (0.591 dimensionless) | ✓ (0.591 dimensionless) | ✓ (0.591 dimensionless) |  |  |
| V-O07 | offgrid | ✓ (0.561 W/(m·K)) | ✓ (0.56321 W/(m·K)) | ✓ (0.563 W/(m*K)) | ✓ (0.5632 W/(m*K)) |  |  |
| V-O08 | offgrid | ✗ wrong (840 kg/m^3) | ✓ (856.73 kg/m^3) | ✓ (856.7 kg/m^3) | ✓ (856.7 kg/m^3) |  |  |
| V-O09 | offgrid | ✗ wrong (165 kg/m^3) | ✓ (151.83 kg/m^3) | ✓ (151.8 kg/m^3) | ✓ (151.8 kg/m^3) |  |  |
| V-O10 | offgrid | ✓ (409 kg/m^3) | ✓ (408.19 kg/m^3) | ✓ (408.2 kg/m^3) | ✓ (408.2 kg/m^3) |  |  |
| V-X01 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |  |  |
| V-X03 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |  |  |
| V-X04 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |  |  |
| V-X08 | trap | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) | ✓ (abstain ) |  |  |

## Errors / unusual stops

- 1 runs: timeout after 600s (V-E01 A)
