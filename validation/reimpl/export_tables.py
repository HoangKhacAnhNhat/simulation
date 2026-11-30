"""Ghi bảng 1 phút (6 kịch bản) và bảng IMU 10 Hz của box_reimpl ra CSV (PLAN_A1.md mục A1.2), tên cột như m13_3.

Mọi dòng có provenance = SIMULATED_SENSOR. Từ điển kênh: channels_box.csv. Không commit đầu ra.

    python validation/reimpl/export_tables.py <thư mục đầu ra>
"""
import sys

sys.dont_write_bytecode = True

import os

import numpy as np
import pandas as pd

import box_reimpl as BOX

HEAD = {"source_sim": "BOX_NHAT_REIMPL", "provenance": "SIMULATED_SENSOR", "regime": "LAB_BOX_1MIN"}
BOX_T0 = pd.Timestamp("2025-01-01 00:00", tz="UTC")


def box_tables(res):
    parts = []
    for sid, g in sorted(res["box"].items()):
        t_rel = np.rint(g["time_min"].to_numpy() * 60).astype(np.int64)
        parts.append(pd.DataFrame({
            **HEAD, "series_id": f"B_{sid}", "split": "ALL", "t_rel_s": t_rel,
            "timestamp_utc": BOX_T0 + pd.to_timedelta(t_rel, unit="s"), "sampling_s": 60.0,
            "rain_mm": g["rain_mmh"].to_numpy() * BOX.DT_MIN / 60.0, "rain_provenance": "SIMULATED_SENSOR",
            "vwc_m3m3_true": g["theta"], "vwcdelayed_m3m3_true": g["theta_d"],
            "wetness_01_true": g["wetness"], "pwp_kpa_true": g["u"],
            "accmag_g_meas": g["m4_acc_mean_g"], "dynrms_g_meas": g["m4_dyn_rms_g"],
            "dynvar_m2s4_meas": g["m4_dyn_var_m2s4"], "gyrorms_degs_meas": g["m4_gyro_rms_degs"],
            "tiltref_deg_true": g["m4_tilt_mean_deg"], "m4_state": g["m4_state"].astype(str),
            "c2drive_01_true": g["c2_drive"], "c2activation_01_true": g["c2_act"],
            "c2rms_g_true": g["c2_rms_g"], "c2gyro_degs_true": g["c2_gyro_degs"],
            "c2tilt_deg_true": g["c2_tilt_deg"], "c2_state": g["c2_state"].astype(str),
            "m5a_state": g["m5a_state"].astype(str), "m5b_state": g["m5b_state"].astype(str)}))
    box = pd.concat(parts, ignore_index=True)
    raw = res["raw"]
    idx = np.arange(len(raw), dtype=np.int64)
    imu = pd.DataFrame({
        **HEAD, "series_id": "B_IMU_M4A1", "split": "ALL", "t_rel_s": idx // BOX.FS_HZ,
        "timestamp_utc": BOX_T0 + pd.to_timedelta(idx * (1000 // BOX.FS_HZ), unit="ms"),
        "sampling_s": 1.0 / BOX.FS_HZ, "rain_mm": 0.0, "rain_provenance": "SIMULATED_SENSOR",
        "sample_idx": idx, "tiltref_deg_true": raw["tilt_deg"], "m4_state": raw["state"].astype(str)})
    for k in ("ax", "ay", "az"):
        imu[f"{k}_ms2_meas"] = raw[f"{k}_ms2"]
    for k in ("gx", "gy", "gz"):
        imu[f"{k}_degs_meas"] = raw[f"{k}_degs"]
    for k in ("ax", "ay", "az", "gx", "gy", "gz"):
        imu[f"{k}_count_meas"] = raw[f"{k}_raw"]
    return {"box_1min": box, "box_imu_10hz": imu}


def main(out):
    os.makedirs(out, exist_ok=True)
    chans = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "channels_box.csv"), encoding="utf-8")
    for name, df in box_tables(BOX.run_all()).items():
        want = set(chans.loc[chans["table"] == name, "column"])
        if set(df.columns) != want:
            raise SystemExit(f"{name}: columns differ from channels_box.csv: {sorted(set(df.columns) ^ want)}")
        path = os.path.join(out, f"{name}.csv")
        df.to_csv(path, index=False, encoding="utf-8", lineterminator="\n")
        print(f"{path}: {len(df)} rows, {len(df.columns)} columns")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python export_tables.py <output directory>")
    main(sys.argv[1])
