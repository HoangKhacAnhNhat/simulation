# M5-E result: PARTIAL (3/8 events)

Plan: m5e_plan.md (sha256 fd432272…, written before running). Script: run_m5e.py. M5-B, C2 and M3 constants unchanged from module_4_motion_model.py. Data THIRD_PARTY_SENSOR (Zenodo 10.5281/zenodo.19470865). No deviations.

Events from the camera rule: granite 282.4, 306.1 min; sandstone 18.5, 32.6, 38.9 (cluster to ~47), 64.0, 74.7, 86.3 min.

| Test | Max state | Events detected (≥ DEFORMATION in the 30 min before) | Notes |
|---|---|---|---|
| Granite | WATER_ACCUMULATION | 0/2 | max u 1.11 kPa (2#), never reaches a ≥ 0.25 |
| Sandstone | DEFORMATION from min 58 (2#), 85 (3#) | 3/5 (64.0 lead 6 min; 74.7 and 86.3 only because the state never left DEFORMATION) | first three failures (18.5–47 min) missed; SLIDING never reached |

Every sensor enters WATER_ACCUMULATION at minute 2 because rain > 0.

Sensitivity (C2 grid of M4-C3, not used for the verdict): lower u_onset/u_full (0.25–0.5 / 2.0) catches both granite events but enters DEFORMATION at 197–255 min, i.e. 30–85 min early and held; no setting catches the first three sandstone failures. Choosing a setting from this table would be tuning on the test data.

Reading: the rule's DEFORMATION condition (u ≈ 1.2–1.3 kPa) sits near the top of measured PWP. It fires late in sandstone and not at all in granite; it misses the early retrogressive failures, which happened with no PWP precursor. The only genuine early entry is 6 min before the 64-min failure. Two tests; not a field result.
