# M6 result: PARTIAL

Plan: m6_plan.md (sha256 d05f83fc…, written before fitting). Script: run_m6.py. Data THIRD_PARTY_SENSOR (Zenodo 10.5281/zenodo.19470865, CC BY 4.0). No deviations.

| Direction | M6 | B0 persistence | B1 linear VWC | B2 GBR | M6 wins |
|---|---|---|---|---|---|
| A: fit granite → predict sandstone | **0.536** | 0.628 | 0.541 | 0.596 | yes (by 0.005 over B1) |
| B: fit sandstone → predict granite | 0.621 | **0.353** | 0.561 | 0.938 | no |

Pooled RMSE of ΔPWP (kPa). Per-sensor tables: m6_A_*.csv, m6_B_*.csv. Fitted (a, n, τ): A 0.021, 20, 10.7 min; B 0.077, 13.3, 10.8 min.

Reading: τ ≈ 11 min in both fits (drainage time scale transfers). What does not transfer is whether positive PWP builds at all: granite 4#/5# stay negative after VWC saturates, sandstone sensors all rise. VWC alone cannot tell that; lithology/permeability does. Direction A's win is within noise of B1.
