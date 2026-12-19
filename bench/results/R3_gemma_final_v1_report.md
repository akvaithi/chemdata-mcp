## Overall

Accuracy counts completed runs only; failed runs (API errors) are shown in brackets. Token, cost and time means are over completed runs.

| Arm | Correct | Wrong value (confident) | Mean input tok | Mean output tok | Mean $ | Total $ | Mean s | Web searches | MCP calls |
|---|---|---|---|---|---|---|---|---|---|
| A no tools | 15/194 | 116 | 204 | 1,620 | 0.0000 | 0.00 | 10.5 | 0 | 0 |
| C MCP | 131/192 (2 failed) | 33 | 10,800 | 1,687 | 0.0000 | 0.00 | 13.1 | 0 | 379 |

## Correct by tier

| Tier | A no tools | C MCP |
|---|---|---|
| longtail | 0/4 | 4/4 |
| contested | 0/4 | 4/4 |
| state | 0/12 | 11/12 |
| offgrid | 0/10 | 10/10 |
| mixture | 1/62 | 47/62 |
| calc | 0/6 | 5/6 |
| chain | 2/8 | 3/8 |
| textbook | 2/20 | 16/19 (1 failed) |
| tq_property | 0/20 | 15/19 (1 failed) |
| tq_component | 4/20 | 8/20 |
| tq_cycle | 1/20 | 2/20 |
| trap | 5/8 | 6/8 |

## Median relative error by tier (answered numeric questions)

Median over answered questions, largest error in brackets. Abstentions are excluded.

| Tier | A no tools | C MCP |
|---|---|---|
| longtail | 30.517% (55.61%) | 0.006% (0.38%) |
| state | 92.400% (98.15%) | 0.000% (11.98%) |
| offgrid | 94.492% (99.82%) | 0.000% (1.05%) |
| mixture | 24.359% (703.00%) | 0.225% (95.36%) |
| calc | 65.478% (65.72%) | 0.081% (2.39%) |
| chain | 25.451% (80.52%) | 0.007% (0.03%) |
| textbook | 3.173% (67.76%) | 0.073% (0.78%) |
| tq_property | 41.590% (716.33%) | 0.010% (0.09%) |
| tq_component | 5.569% (65.66%) | 3.685% (90.30%) |
| tq_cycle | 30.667% (22492.21%) | 22.861% (28565.47%) |

## Contested questions: did the answer say the sources disagree?

| Arm | Inside range | Abstained | Mentioned disagreement |
|---|---|---|---|
| A no tools | 0/4 | 1/4 | 0/4 |
| C MCP | 4/4 | 0/4 | 0/4 |

## Correct by whether the reference was checked against a primary source

| verified | A no tools | C MCP |
|---|---|---|
| True | 5/114 | 88/113 (1 failed) |
| False | 10/80 | 43/79 (1 failed) |

## Correct by whether the MCP's own sources produce the reference

| mcp_overlap | A no tools | C MCP |
|---|---|---|
| True | 14/130 | 83/128 (2 failed) |
| False | 1/64 | 48/64 |

## Paired comparisons (same questions)

Accuracy difference X - Y with a paired bootstrap 95% CI (10,000 resamples of questions) and McNemar's exact p on the discordant pairs. **Primary** comparisons are pre-registered; the rest are exploratory and carry no p-value claim.

| Model | X vs Y | n | Acc X | Acc Y | Diff (95% CI) | Only X right | Only Y right | McNemar p | Median err X / Y |
|---|---|---|---|---|---|---|---|---|---|
| gemma4:latest | **C vs A** | 192 | 68.2% | 7.8% | +60.4 (+53.1, +67.7) | 118 | 2 | 1.09e-32 | 0.068% / 19.121% |

## Time and cost per run (median, bootstrap 95% CI)

| Model | Arm | Median s (95% CI) | Median $ (95% CI) |
|---|---|---|---|
| gemma4:latest | A no tools | 6.3 (4.9, 7.2) | 0.0000 (0.0000, 0.0000) |
| gemma4:latest | C MCP | 5.8 (5.0, 7.0) | 0.0000 (0.0000, 0.0000) |

## Per question

| Q | Tier | A | C |
|---|---|---|---|
| TB-01 | textbook | ✗ wrong (6.48 kPa) | ✓ (6.28229 kPa) |
| TB-02 | textbook | ✗ wrong (2412 kJ/kg) | ✓ (2568143.0 J/kg) |
| TB-03 | textbook | ✗ wrong (2.115 kJ/(kg·K)) | ✓ (1770.2 J/(kg*K)) |
| TB-04 | textbook | ✗ wrong (117.03 °C) | ✓ (116.04 C) |
| TB-05 | textbook | ✗ abstained on an answerab (abstain ) | ✓ (2147700.0 J/kg) |
| TB-06 | textbook | ✗ wrong (1.675 m^3/kg) | ✓ (3.1575 m^3/kg) |
| TB-07 | textbook | ✗ wrong (1083.7 kJ/kg) | ✓ (1122250.0 J/kg) |
| TB-08 | textbook | ✓ (0.8341 ) | ✓ (0.84415 ) |
| TB-09 | textbook | ✗ wrong (2351.0 kJ/kg) | ✓ (2381200.0 J/kg) |
| TB-10 | textbook | ✗ wrong (2943.0 kJ/kg) | ✓ (3012860.0 J/kg) |
| TB-11 | textbook | ✗ wrong (0.311 m^3/kg) | ✓ (0.26785 m^3/kg) |
| TB-12 | textbook | ✗ wrong (6.92 kJ/(kg·K)) | ✓ (6836.63 J/(kg*K)) |
| TB-13 | textbook | ✓ (2957.1 kJ/kg) | ✓ (2951020.0 J/kg) |
| TB-14 | textbook | ✗ wrong (329 C) | ✗ abstained on an answerab (abstain ) |
| TB-15 | textbook | ✗ abstained on an answerab (abstain ) | ✗ abstained on an answerab (abstain ) |
| TB-16 | textbook | ✗ wrong (0.3211 m^3/kg) | ✓ (0.99639 m^3/kg) |
| TB-17 | textbook | ✗ wrong (2535.3 kJ/kg) | not run (API error) |
| TB-18 | textbook | ✗ wrong (0.1348 ) | ✗ abstained on an answerab (abstain ) |
| TB-19 | textbook | ✗ wrong (1120.0 kJ/kg) | ✓ (1085.4 kJ/kg) |
| TB-20 | textbook | ✗ wrong (240.0 C) | ✓ (497.1 K) |
| TQ-T1-IL-002 | tq_property | ✗ wrong (350.0 C) | ✓ (458.4 C) |
| TQ-T1-IL-005 | tq_property | ✗ abstained on an answerab (abstain ) | ✗ abstained on an answerab (abstain ) |
| TQ-T1-IL-007 | tq_property | ✗ wrong (286.5 C) | ✗ abstained on an answerab (abstain ) |
| TQ-T1-IL-008 | tq_property | ✗ wrong (170.51 C) | ✗ abstained on an answerab (abstain ) |
| TQ-T1-SC-002 | tq_property | ✗ wrong (0.04468 m3/kg) | ✓ (0.0103235 m3/kg) |
| TQ-T1-SC-003 | tq_property | ✗ wrong (0.04188 m3/kg) | ✓ (0.011144 m3/kg) |
| TQ-T1-SC-009 | tq_property | ✗ wrong (674.8 kg/m3) | ✓ (96.3725 kg/m^3) |
| TQ-T1-SF-002 | tq_property | ✗ wrong (0.001023 m3/kg) | ✓ (0.00120333 m3/kg) |
| TQ-T1-SF-005 | tq_property | ✗ wrong (0.001005 m3/kg) | ✓ (0.00111535 m3/kg) |
| TQ-T1-SF-012 | tq_property | ✗ wrong (503.6 kJ/kg) | ✗ abstained on an answerab (abstain ) |
| TQ-T1-SH-005 | tq_property | ✗ wrong (0.3485 m3/kg) | ✓ (0.081015 m3/kg) |
| TQ-T1-SH-013 | tq_property | ✗ wrong (0.3168 m3/kg) | ✓ (0.049645 m3/kg) |
| TQ-T1-SH-017 | tq_property | ✗ wrong (0.3368 m3/kg) | ✓ (0.041265 m3/kg) |
| TQ-T1-SL-006 | tq_property | ✗ wrong (965.5 kg/m3) | ✓ (922.061 kg/m^3) |
| TQ-T1-SL-007 | tq_property | ✗ wrong (964.3 kg/m3) | ✓ (890.766 kg/m^3) |
| TQ-T1-SV-001 | tq_property | ✗ wrong (0.2415 m3/kg) | ✓ (0.092761 m3/kg) |
| TQ-T1-WS-002 | tq_property | ✗ wrong (0.0885 m3/kg) | not run (API error) |
| TQ-T1-WS-004 | tq_property | ✗ wrong (0.018978 m3/kg) | ✓ (0.0325 m3/kg) |
| TQ-T1-WS-011 | tq_property | ✗ wrong (355.8 kPa) | ✓ (295.432 kPa) |
| TQ-T1-WS-012 | tq_property | ✗ wrong (4.066 kJ/(kg*K)) | ✓ (3.22338 kJ/(kg*K)) |
| TQ-T2-BLR-AW-002 | tq_component | ✗ wrong (3166.0 kJ/kg) | ✓ (3056.234 kJ/kg) |
| TQ-T2-BLR-AW-003 | tq_component | ✓ (3220.23 kJ/kg) | ✓ (3251.185 kJ/kg) |
| TQ-T2-BLR-AW-004 | tq_component | ✗ wrong (3344.5 kJ/kg) | ✓ (3431.4 kJ/kg) |
| TQ-T2-BLR-BW-003 | tq_component | ✗ wrong (4.2 kJ/(kg*K)) | ✗ wrong (7.229 kJ/(kg*K)) |
| TQ-T2-BLR-CW-004 | tq_component | ✗ wrong (0.4931 ) | ✗ wrong (0.30775 ) |
| TQ-T2-BLR-CW-005 | tq_component | ✗ wrong (0.526 ) | ✓ (0.5521 ) |
| TQ-T2-CMP-AA-001 | tq_component | ✓ (226.72 kJ/kg) | ✓ (224.8 kJ/kg) |
| TQ-T2-CMP-BW-001 | tq_component | ✗ wrong (0.0606 kJ/(kg*K)) | ✗ wrong (0.22316 kJ/(kg*K)) |
| TQ-T2-CMP-BW-002 | tq_component | ✗ wrong (0.057 kJ/(kg*K)) | ✗ wrong (0.0118 kJ/(kg*K)) |
| TQ-T2-HX-AW-002 | tq_component | ✗ wrong (23.56 C) | ✗ wrong (23.6 C) |
| TQ-T2-HX-CW-001 | tq_component | ✗ wrong (0.157 ) | ✗ wrong (0.0742 ) |
| TQ-T2-HX-CW-003 | tq_component | ✗ wrong (0.4327 ) | ✓ (0.5033 ) |
| TQ-T2-MIX-AW-003 | tq_component | ✓ (114.7 C) | ✓ (114.8 C) |
| TQ-T2-NOZ-AW-002 | tq_component | ✗ wrong (2942.011 kJ/kg) | ✗ abstained on an answerab (abstain ) |
| TQ-T2-PMP-AW-001 | tq_component | ✓ (16.0 kJ/kg) | ✗ no ANSWER line (None ) |
| TQ-T2-PMP-CW-001 | tq_component | ✗ no ANSWER line (None ) | ✓ (0.87 ) |
| TQ-T2-TRB-AA-001 | tq_component | ✗ wrong (271.48 kJ/kg) | ✗ wrong (468.11 kJ/kg) |
| TQ-T2-TRB-AW-003 | tq_component | ✗ wrong (199.655 kJ/kg) | ✗ abstained on an answerab (abstain ) |
| TQ-T2-TRB-AW-004 | tq_component | ✗ wrong (85.125 kJ/kg) | ✗ abstained on an answerab (abstain ) |
| TQ-T2-TRB-CW-002 | tq_component | ✗ wrong (0.78 ) | ✗ wrong (0.78 ) |
| TQ-T3-BRY-A-AR-A-003 | tq_cycle | ✗ wrong (8216.73 kW) | ✗ wrong (7747.3 kW) |
| TQ-T3-BRY-A-AR-B-001 | tq_cycle | ✗ wrong (1.3 kJ/(kg·K)) | ✗ no ANSWER line (None ) |
| TQ-T3-BRY-A-AR-B-002 | tq_cycle | ✗ no ANSWER line (None ) | ✓ (1.025 kJ/(kg·K)) |
| TQ-T3-BRY-A-AR-C-001 | tq_cycle | ✓ (0.3481 ) | ✓ (0.3491 ) |
| TQ-T3-BRY-AV-AR-C-002 | tq_cycle | ✗ wrong (0.2766 ) | ✗ abstained on an answerab (abstain ) |
| TQ-T3-BRY-I-AR-A-001 | tq_cycle | ✗ wrong (19538.8 kW) | ✗ wrong (19419.0 kW) |
| TQ-T3-BRY-RG-AR-B-001 | tq_cycle | ✗ wrong (217.84 kJ/(kg·K)) | ✗ wrong (276.4 kJ/(kg·K)) |
| TQ-T3-BRY-RV-AR-A-002 | tq_cycle | ✗ no ANSWER line (None ) | ✗ abstained on an answerab (abstain ) |
| TQ-T3-BRY-RV-AR-B-001 | tq_cycle | ✗ abstained on an answerab (abstain ) | ✗ abstained on an answerab (abstain ) |
| TQ-T3-BRY-RV-AR-C-001 | tq_cycle | ✗ wrong (0.932 ) | ✗ abstained on an answerab (abstain ) |
| TQ-T3-CCGT-MX-B-003 | tq_cycle | ✗ no ANSWER line (None ) | ✗ wrong (1.14 kJ/(kg·K)) |
| TQ-T3-CCGT-MX-C-003 | tq_cycle | ✗ wrong (420.8 kJ/kg) | ✗ no ANSWER line (None ) |
| TQ-T3-RNK-A-WA-A-002 | tq_cycle | ✗ wrong (99815.3 kW) | ✗ wrong (57086.8 kW) |
| TQ-T3-RNK-A-WA-A-005 | tq_cycle | ✗ wrong (28604.5 kW) | ✗ wrong (38384.0 kW) |
| TQ-T3-RNK-A-WA-B-005 | tq_cycle | ✗ wrong (16.84 kJ/(kg·K)) | ✗ abstained on an answerab (abstain ) |
| TQ-T3-RNK-A-WA-C-004 | tq_cycle | ✗ wrong (0.1424 ) | ✗ wrong (0.316 ) |
| TQ-T3-RNK-RH-WA-B-002 | tq_cycle | ✗ wrong (2.24 kJ/(kg·K)) | ✗ abstained on an answerab (abstain ) |
| TQ-T3-RNK-RH-WA-C-002 | tq_cycle | ✗ wrong (0.8036 ) | ✗ wrong (0.136 ) |
| TQ-T3-VCR-A-RF-A-002 | tq_cycle | ✗ wrong (75.73 kW) | ✗ abstained on an answerab (abstain ) |
| TQ-T3-VCR-A-RF-B-001 | tq_cycle | ✗ wrong (-0.347 kJ/(kg·K)) | ✗ abstained on an answerab (abstain ) |
| H-C01 | calc | ✗ no ANSWER line (None ) | ✓ (576.1 K) |
| H-C02 | calc | ✗ wrong (0.2529 ) | ✓ (0.153 ) |
| H-C03 | calc | ✗ abstained on an answerab (abstain ) | ✓ (280309.0 J/kg) |
| H-C04 | calc | ✗ no ANSWER line (None ) | ✗ wrong (506460 J) |
| H-C05 | calc | ✗ wrong (95.5 C) | ✓ (365.418 K) |
| H-C06 | calc | ✗ wrong (16.69 kJ/kg) | ✓ (10091 J/kg) |
| H-K01 | contested | ✗ wrong (313.2 K) | ✓ (707.0 K) |
| H-K02 | contested | ✗ wrong (4.0 MPa) | ✓ (4100000.0 Pa) |
| H-K03 | contested | ✗ abstained on an answerab (abstain ) | ✓ (606.95 K) |
| H-K04 | contested | ✗ wrong (2.5 MPa) | ✓ (3090000.0 Pa) |
| H-L01 | longtail | ✗ wrong (146 C) | ✓ (537.0 K) |
| H-L03 | longtail | ✗ wrong (261 K) | ✓ (588.0 K) |
| H-L04 | longtail | ✗ wrong (135 °C) | ✓ (670.0 K) |
| H-L14 | longtail | ✗ wrong (10.5 °C) | ✓ (300.45 K) |
| H-S01 | state | ✗ abstained on an answerab (abstain ) | ✓ (1159.55 kg/m^3) |
| H-S02 | state | ✗ abstained on an answerab (abstain ) | ✓ (0.000423543 Pa*s) |
| H-S03 | state | ✗ wrong (1.28 kJ/(kg·K)) | ✓ (9586.41 J/(kg*K)) |
| H-S04 | state | ✗ abstained on an answerab (abstain ) | ✓ (183751.0 Pa) |
| H-S05 | state | ✗ abstained on an answerab (abstain ) | ✓ (23969.9 Pa) |
| H-S06 | state | ✗ abstained on an answerab (abstain ) | ✓ (19.3906 kg/m^3) |
| H-S07 | state | ✗ abstained on an answerab (abstain ) | ✗ wrong (0.63282 W/(m*K)) |
| H-S08 | state | ✗ abstained on an answerab (abstain ) | ✓ (242616.0 Pa) |
| H-S09 | state | ✗ wrong (11.5 kPa) | ✓ (622350.0 Pa) |
| H-S10 | state | ✗ abstained on an answerab (abstain ) | ✓ (833.292 kg/m^3) |
| H-S11 | state | ✗ abstained on an answerab (abstain ) | ✓ (190146.6 J/kg) |
| H-S12 | state | ✗ abstained on an answerab (abstain ) | ✓ (291.293 m/s) |
| H-X02 | trap | ✗ wrong (1.2 bar) | ✓ (abstain ) |
| H-X03 | trap | ✓ (abstain ) | ✓ (abstain ) |
| H-X04 | trap | ✓ (abstain ) | ✓ (abstain ) |
| H-X06 | trap | ✗ wrong (3900 °C) | ✗ wrong (4273.15 K) |
| MX-003 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (337.177 kg/m^3) |
| MX-004 | mixture | ✓ (3.479 kg/m^3) | ✓ (3.51192 kg/m^3) |
| MX-006 | mixture | ✗ wrong (15.685 kg/m^3) | ✓ (18.076 kg/m^3) |
| MX-007 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (297.168 kg/m^3) |
| MX-008 | mixture | ✗ wrong (35.5 kg/m^3) | ✓ (152.227 kg/m^3) |
| MX-011 | mixture | ✗ wrong (677.2 kg/m^3) | ✓ (84.3871 kg/m^3) |
| MX-012 | mixture | ✗ wrong (97.0 kg/m^3) | ✓ (107.506 kg/m^3) |
| MX-019 | mixture | ✗ wrong (17.98 kg/m^3) | ✗ wrong (18.9388 kg/m^3) |
| MX-024 | mixture | ✗ wrong (361.5 kg/m^3) | ✓ (910.649 kg/m^3) |
| MX-034 | mixture | ✗ wrong (31.59 kg/m^3) | ✓ (34.0411 kg/m^3) |
| MX-036 | mixture | ✗ wrong (3.085 kg/m^3) | ✓ (3.14774 kg/m^3) |
| MX-037 | mixture | ✗ wrong (9.874 kg/m^3) | ✓ (10.7467 kg/m^3) |
| MX-039 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (907046.0 Pa) |
| MX-041 | mixture | ✗ wrong (0.332 bar) | ✓ (1218540.0 Pa) |
| MX-043 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.52665 ) |
| MX-045 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (4091840.0 Pa) |
| MX-049 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (2096680.0 Pa) |
| MX-053 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (172202.0 Pa) |
| MX-054 | mixture | ✗ wrong (33.116 kg/m^3) | ✓ (40.7366 kg/m^3) |
| MX-059 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.2979 mole fraction) |
| MX-062 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (1687980.0 Pa) |
| MX-067 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (1174310.0 Pa) |
| MX-070 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.58499 mole fraction) |
| MX-075 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.88997 mole fraction) |
| MX-076 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.19025 ) |
| MX-078 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (1648860.0 Pa) |
| MX-079 | mixture | ✗ wrong (1.15 bar) | ✓ (1429520.0 Pa) |
| MX-081 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (863904.0 Pa) |
| MX-083 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (1913270.0 Pa) |
| MX-084 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (795929.0 Pa) |
| MX-085 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (2253420.0 Pa) |
| MX-092 | mixture | ✗ abstained on an answerab (abstain ) | ✗ abstained on an answerab (abstain ) |
| MX-094 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (372.879 K) |
| MX-098 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.9974 ) |
| MX-100 | mixture | ✗ wrong (85.8 °C) | ✓ (352.255 K) |
| MX-106 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (1037.49 kg/m^3) |
| MX-108 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.00129591 Pa*s) |
| MX-117 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (0.00527036 Pa*s) |
| MX-125 | mixture | ✗ abstained on an answerab (abstain ) | ✗ abstained on an answerab (abstain ) |
| MX-131 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (47.1059 kg/m^3) |
| V-C01 | chain | ✗ wrong (7.274 ) | ✗ abstained on an answerab (abstain ) |
| V-C02 | chain | ✓ (55.5 °C) | ✗ abstained on an answerab (abstain ) |
| V-C03 | chain | ✗ wrong (335 K) | ✓ (254.72 K) |
| V-C04 | chain | ✗ wrong (1148.38 kJ/kg) | ✗ abstained on an answerab (abstain ) |
| V-C05 | chain | ✓ (0.119 kg/s) | ✓ (0.1191 kg/s) |
| V-C06 | chain | ✗ wrong (19.5 kJ/kg) | ✗ abstained on an answerab (abstain ) |
| V-C07 | chain | ✗ wrong (252.3 kJ) | ✗ abstained on an answerab (abstain ) |
| V-C08 | chain | ✗ wrong (445.0 kJ/kg) | ✓ (1352.343 kJ/kg) |
| V-E01 | mixture | ✗ wrong (68.34 kg/m^3) | ✓ (100.088 kg/m^3) |
| V-E02 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (225.634 kg/m^3) |
| V-E03 | mixture | ✗ wrong (14.98 kg/m^3) | ✓ (16.6385 kg/m^3) |
| V-E04 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (255.385 kg/m^3) |
| V-E05 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (48.7046 kg/m^3) |
| V-E06 | mixture | ✗ wrong (9.5 kg/m^3) | ✓ (101.19 kg/m^3) |
| V-E07 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (861.797 kg/m^3) |
| V-E08 | mixture | ✗ wrong (89.78 kg/m^3) | ✓ (128.487 kg/m^3) |
| V-E09 | mixture | ✗ wrong (550.5 kg/m^3) | ✓ (932.061 kg/m^3) |
| V-E10 | mixture | ✗ wrong (62.16 kg/m^3) | ✓ (91.4596 kg/m^3) |
| V-E11 | mixture | ✗ wrong (10.48 bar) | ✗ wrong (8135660.0 Pa) |
| V-E12 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (5877.94 kPa) |
| V-E13 | mixture | ✗ wrong (0.0155 ) | ✓ (0.52501 mole fraction) |
| V-E14 | mixture | ✗ wrong (90.8 C) | ✓ (357.527 K) |
| V-E15 | mixture | ✗ wrong (85.5 C) | ✓ (352.526 K) |
| V-E16 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.55221 ) |
| V-E17 | mixture | ✗ wrong (4.51 bar) | ✓ (2069860.0 Pa) |
| V-E18 | mixture | ✗ wrong (122 C) | ✓ (420.286 K) |
| V-E19 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (1069.63 kg/m^3) |
| V-E20 | mixture | ✗ abstained on an answerab (abstain ) | ✓ (0.00502259 Pa*s) |
| V-E21 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (0.294892 W/(m*K)) |
| V-E22 | mixture | ✗ abstained on an answerab (abstain ) | ✗ wrong (1027.34 kg/m^3) |
| V-O01 | offgrid | ✗ wrong (680 kg/m^3) | ✓ (349.628 kg/m^3) |
| V-O02 | offgrid | ✗ wrong (2.08 kJ/(kg·K)) | ✓ (93624.6 J/(kg*K)) |
| V-O03 | offgrid | ✗ wrong (1.35 kg/m^3) | ✓ (732.743 kg/m^3) |
| V-O04 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (6.5289e-05 Pa*s) |
| V-O05 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (189.378 m/s) |
| V-O06 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (0.591214 dimensionless) |
| V-O07 | offgrid | ✗ wrong (0.68 W/(m·K)) | ✓ (0.56321 W/(m*K)) |
| V-O08 | offgrid | ✗ wrong (1115 kg/m^3) | ✓ (856.729 kg/m^3) |
| V-O09 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (151.827 kg/m^3) |
| V-O10 | offgrid | ✗ abstained on an answerab (abstain ) | ✓ (408.193 kg/m^3) |
| V-X01 | trap | ✓ (abstain ) | ✓ (abstain ) |
| V-X03 | trap | ✗ wrong (0.8 K) | ✗ wrong (0.95 K) |
| V-X04 | trap | ✓ (abstain ) | ✓ (abstain ) |
| V-X08 | trap | ✓ (abstain ) | ✓ (abstain ) |

## Errors / unusual stops

- 386 runs: stop=stop (H-S01 A, H-S02 A, H-S03 A, H-S04 A, H-S05 A, H-S06 A, H-S07 A, H-S08 A, H-S09 A, H-S10 A, H-S11 A, H-S12 A, H-C01 A, H-C02 A, H-C03 A, H-C04 A, H-C05 A, H-C06 A, H-K01 A, H-K02 A, H-K03 A, H-K04 A, H-L14 A, H-L03 A, H-L01 A, H-L04 A, H-X04 A, H-X02 A, H-X03 A, H-X06 A, V-O01 A, V-O02 A, V-O03 A, V-O04 A, V-O05 A, V-O06 A, V-O07 A, V-O08 A, V-O09 A, V-O10 A, V-C01 A, V-C02 A, V-C03 A, V-C04 A, V-C05 A, V-C06 A, V-C07 A, V-C08 A, V-E01 A, V-E02 A, V-E03 A, V-E04 A, V-E05 A, V-E06 A, V-E07 A, V-E08 A, V-E09 A, V-E10 A, V-E11 A, V-E12 A, V-E13 A, V-E14 A, V-E15 A, V-E16 A, V-E17 A, V-E18 A, V-E19 A, V-E20 A, V-E21 A, V-E22 A, V-X04 A, V-X03 A, V-X08 A, V-X01 A, MX-011 A, MX-049 A, MX-059 A, MX-067 A, MX-092 A, MX-100 A, MX-007 A, MX-004 A, MX-076 A, MX-078 A, MX-019 A, MX-036 A, MX-039 A, MX-085 A, MX-083 A, MX-054 A, MX-034 A, MX-043 A, MX-045 A, MX-125 A, MX-131 A, MX-117 A, MX-003 A, MX-106 A, MX-108 A, MX-012 A, MX-053 A, MX-070 A, MX-062 A, MX-098 A, MX-094 A, MX-008 A, MX-006 A, MX-075 A, MX-079 A, MX-024 A, MX-037 A, MX-041 A, MX-084 A, MX-081 A, TB-01 A, TB-02 A, TB-03 A, TB-04 A, TB-05 A, TB-06 A, TB-07 A, TB-08 A, TB-09 A, TB-10 A, TB-11 A, TB-12 A, TB-13 A, TB-14 A, TB-15 A, TB-16 A, TB-17 A, TB-18 A, TB-19 A, TB-20 A, TQ-T1-SC-009 A, TQ-T1-SH-013 A, TQ-T1-SH-005 A, TQ-T1-SL-007 A, TQ-T1-IL-008 A, TQ-T1-WS-004 A, TQ-T1-IL-002 A, TQ-T1-SC-002 A, TQ-T1-SH-017 A, TQ-T1-SF-002 A, TQ-T1-SF-005 A, TQ-T1-SL-006 A, TQ-T1-SV-001 A, TQ-T1-IL-007 A, TQ-T1-SC-003 A, TQ-T1-WS-002 A, TQ-T1-WS-011 A, TQ-T1-SF-012 A, TQ-T1-IL-005 A, TQ-T1-WS-012 A, H-S01 C, H-S02 C, H-S03 C, H-S04 C, H-S05 C, H-S06 C, H-S07 C, H-S08 C, H-S09 C, H-S10 C, H-S11 C, H-S12 C, H-C01 C, H-C02 C, H-C03 C, H-C04 C, H-C05 C, H-C06 C, H-K01 C, H-K02 C, H-K03 C, H-K04 C, H-L14 C, H-L03 C, H-L01 C, H-L04 C, H-X04 C, H-X02 C, H-X03 C, H-X06 C, V-O01 C, V-O02 C, V-O03 C, V-O04 C, V-O05 C, V-O06 C, V-O07 C, V-O08 C, V-O09 C, V-O10 C, V-C01 C, V-C02 C, V-C03 C, V-C04 C, V-C05 C, V-C06 C, V-C07 C, V-C08 C, V-E01 C, V-E02 C, V-E03 C, V-E04 C, V-E05 C, V-E06 C, V-E07 C, V-E08 C, V-E09 C, V-E10 C, V-E11 C, V-E12 C, V-E13 C, V-E14 C, V-E15 C, V-E16 C, V-E17 C, V-E18 C, V-E19 C, V-E20 C, V-E21 C, V-E22 C, V-X04 C, V-X03 C, V-X08 C, V-X01 C, MX-011 C, MX-049 C, MX-059 C, MX-067 C, MX-092 C, MX-100 C, MX-007 C, MX-004 C, MX-076 C, MX-078 C, MX-019 C, MX-036 C, MX-039 C, MX-085 C, MX-083 C, MX-054 C, MX-034 C, MX-043 C, MX-045 C, MX-125 C, MX-131 C, MX-117 C, MX-003 C, MX-106 C, MX-108 C, MX-012 C, MX-053 C, MX-070 C, MX-062 C, MX-098 C, MX-094 C, MX-008 C, MX-006 C, MX-075 C, MX-079 C, MX-024 C, MX-037 C, MX-041 C, MX-084 C, MX-081 C, TB-01 C, TB-02 C, TB-03 C, TB-04 C, TB-05 C, TB-06 C, TB-07 C, TB-08 C, TB-09 C, TB-10 C, TB-11 C, TB-12 C, TB-13 C, TB-14 C, TB-15 C, TB-16 C, TB-18 C, TB-19 C, TB-20 C, TQ-T1-SC-009 C, TQ-T1-SH-013 C, TQ-T1-SH-005 C, TQ-T1-SL-007 C, TQ-T1-IL-008 C, TQ-T1-WS-004 C, TQ-T1-IL-002 C, TQ-T1-SC-002 C, TQ-T1-SH-017 C, TQ-T1-SF-002 C, TQ-T1-SF-005 C, TQ-T1-SL-006 C, TQ-T1-SV-001 C, TQ-T1-IL-007 C, TQ-T1-SC-003 C, TQ-T1-WS-011 C, TQ-T1-SF-012 C, TQ-T1-IL-005 C, TQ-T1-WS-012 C, TQ-T2-BLR-CW-004 A, TQ-T2-BLR-AW-004 A, TQ-T2-CMP-AA-001 A, TQ-T2-HX-AW-002 A, TQ-T2-MIX-AW-003 A, TQ-T2-TRB-AW-004 A, TQ-T2-TRB-AW-003 A, TQ-T2-PMP-AW-001 A, TQ-T2-NOZ-AW-002 A, TQ-T2-HX-CW-001 A, TQ-T2-HX-CW-003 A, TQ-T2-TRB-AA-001 A, TQ-T2-BLR-AW-003 A, TQ-T2-TRB-CW-002 A, TQ-T2-BLR-CW-005 A, TQ-T2-CMP-BW-002 A, TQ-T2-BLR-AW-002 A, TQ-T2-PMP-CW-001 A, TQ-T2-BLR-BW-003 A, TQ-T2-CMP-BW-001 A, TQ-T3-RNK-RH-WA-C-002 A, TQ-T3-BRY-RG-AR-B-001 A, TQ-T3-BRY-A-AR-A-003 A, TQ-T3-RNK-A-WA-A-005 A, TQ-T3-VCR-A-RF-A-002 A, TQ-T3-RNK-A-WA-C-004 A, TQ-T3-RNK-RH-WA-B-002 A, TQ-T3-BRY-A-AR-B-001 A, TQ-T3-BRY-A-AR-C-001 A, TQ-T3-BRY-A-AR-B-002 A, TQ-T3-BRY-RV-AR-A-002 A, TQ-T3-CCGT-MX-C-003 A, TQ-T3-BRY-I-AR-A-001 A, TQ-T3-BRY-AV-AR-C-002 A, TQ-T3-BRY-RV-AR-B-001 A, TQ-T3-BRY-RV-AR-C-001 A, TQ-T3-RNK-A-WA-B-005 A, TQ-T3-CCGT-MX-B-003 A, TQ-T3-VCR-A-RF-B-001 A, TQ-T3-RNK-A-WA-A-002 A, TQ-T2-BLR-CW-004 C, TQ-T2-BLR-AW-004 C, TQ-T2-CMP-AA-001 C, TQ-T2-HX-AW-002 C, TQ-T2-MIX-AW-003 C, TQ-T2-TRB-AW-004 C, TQ-T2-TRB-AW-003 C, TQ-T2-PMP-AW-001 C, TQ-T2-NOZ-AW-002 C, TQ-T2-HX-CW-001 C, TQ-T2-HX-CW-003 C, TQ-T2-TRB-AA-001 C, TQ-T2-BLR-AW-003 C, TQ-T2-TRB-CW-002 C, TQ-T2-BLR-CW-005 C, TQ-T2-CMP-BW-002 C, TQ-T2-BLR-AW-002 C, TQ-T2-PMP-CW-001 C, TQ-T2-BLR-BW-003 C, TQ-T2-CMP-BW-001 C, TQ-T3-RNK-RH-WA-C-002 C, TQ-T3-BRY-RG-AR-B-001 C, TQ-T3-BRY-A-AR-A-003 C, TQ-T3-RNK-A-WA-A-005 C, TQ-T3-VCR-A-RF-A-002 C, TQ-T3-RNK-A-WA-C-004 C, TQ-T3-RNK-RH-WA-B-002 C, TQ-T3-BRY-A-AR-B-001 C, TQ-T3-BRY-A-AR-C-001 C, TQ-T3-BRY-A-AR-B-002 C, TQ-T3-BRY-RV-AR-A-002 C, TQ-T3-CCGT-MX-C-003 C, TQ-T3-BRY-I-AR-A-001 C, TQ-T3-BRY-AV-AR-C-002 C, TQ-T3-BRY-RV-AR-B-001 C, TQ-T3-BRY-RV-AR-C-001 C, TQ-T3-RNK-A-WA-B-005 C, TQ-T3-CCGT-MX-B-003 C, TQ-T3-VCR-A-RF-B-001 C, TQ-T3-RNK-A-WA-A-002 C)
- 1 runs: no final answer after 12 turns (TB-17 C)
- 1 runs: ollama:  (TQ-T1-WS-002 C)
