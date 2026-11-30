# M5-E plan (pre-registration): M5-B rules on measured data vs observed failures

Written 2026-11-10 before running M5-B on the Guangdong data. Already seen (M6 and exploratory plots): VWC/PWP series of both tests and displacement summaries; failure times look like granite ~282 min, sandstone ~19/41/47/64/85 min. Deviations go to `m5e_deviations.md`.

Data: Zenodo 10.5281/zenodo.19470865 (CC BY 4.0), THIRD_PARTY_SENSOR. T1 granite, T2 sandstone (PWP columns reordered 1,3,2,4,5 → 1..5). Assumption: sensor and camera clocks share t = 0 = rain start (supported by the granite VWC drop coinciding with the displacement jump).

## Question
If the M5-B state machine of the simulation repo (unchanged: thresholds 0.25/0.15, 0.75/0.60, wetness 0.01, pressure 0.05 kPa, dwell 2 min; C2 u_onset 0.5, u_full 3.2 kPa, lag 2 min; M3 θ_crit 0.18, θ_max 0.45, τ 8 min) is fed measured VWC and PWP, does it reach DEFORMATION or SLIDING before the observed failures?

## Inputs (1-min means, per sensor k = 1..5)
rainfall = 50 mm/h for the whole record; θ = VWC/100; θ_d: first-order lag of θ with τ = 8 min (M3 formula, Euler, dt 1 min, θ_d(0) = θ(0)); wetness = clip((θ_d − 0.18)/(0.45 − 0.18), 0, 1); u = max(measured PWP, 0) kPa; activation a = C2 formula on u. Run M5-B per sensor (code copied verbatim from module_4_motion_model.py). Slope state = highest state over the 5 sensors at each minute.

## Observed events (label rule fixed now)
For each camera view, at each sample: event candidate if the number of NaN markers increases, or the max marker displacement rises by > 2.0 (file units) since the previous sample. Candidates from all views within 3 min are merged; event time = earliest candidate. Only events inside the sensor record (granite ≤ 316 min, sandstone ≤ 90 min) are scored.

## Metrics
Per event: DETECTED if slope state ≥ DEFORMATION at any minute in [event − 30, event]; lead time = event − first entry into ≥ DEFORMATION within that window (0 if entry at the event minute). Also report: first time each sensor reaches each state; total minutes in ≥ DEFORMATION more than 30 min before any event (false-alarm time).
Sensitivity (reported, not used for the verdict): C2 grid from M4-C3, u_onset ∈ {0.25, 0.5, 1.0, 1.5} × u_full ∈ {2.0, 3.2, 4.0}.

## Verdict (fixed now)
DETECTS: ≥ 50 % of events detected, with lead time > 0 for at least one. PARTIAL: at least one detected but < 50 %. BLIND: none detected. Any outcome is reported; no threshold is retuned on these two tests.

## Not claimed
Two lab tests only; no field validity; thresholds are the repo's synthetic assumptions.
