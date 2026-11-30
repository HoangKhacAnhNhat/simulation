"""Kiểm tương đương: box_reimpl so với code gốc M1–M5 của Hoàng Khắc Anh Nhật (gate F5, PLAN_A1.md mục A1.2).

Dựng `git archive HEAD` vào thư mục tạm, chạy code gốc ở đó theo thứ tự M1+M2, M3, `module_4_motion_model.py --stage ALL`,
rồi so với box_reimpl.run_all(). Các phép so và ngưỡng theo gate_g3 của m13_3. In JSON; mã thoát 0 = PASS, 1 = FAIL.
Không ghi gì vào repo. Chỉ cần numpy và pandas.

    python validation/reimpl/compare_with_original.py
"""
import sys

sys.dont_write_bytecode = True  # nothing written into the repo, not even __pycache__

import hashlib
import importlib.util
import io
import json
import os
import platform
import subprocess
import tarfile
import tempfile

import numpy as np
import pandas as pd

import box_reimpl as BOX

TOL = 1e-9
FILES = ("rainfall_moisture_simulation_v2.py", "pore_pressure_module_3.py", "module_4_motion_model.py")
STEPS = ([FILES[0]], [FILES[1]], [FILES[2], "--stage", "ALL"])
# The original modules import matplotlib for figures only. Without it, figures are skipped by this stand-in (DEVIATIONS D1).
PYPLOT_STUB = '''import numpy as np


class _Nothing:
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return self

    def __call__(self, *args, **kwargs):
        return self

    def __add__(self, other):
        return self

    def __iter__(self):
        return iter(())


_N = _Nothing()


def subplots(nrows=1, ncols=1, **kwargs):
    if nrows * ncols == 1:
        return _N, _N
    return _N, np.full((nrows, ncols), _N, dtype=object).squeeze()


def __getattr__(name):
    return _N
'''


def git(*args):
    here = os.path.dirname(os.path.abspath(__file__))
    return subprocess.run(["git", "-C", here, "-c", "core.autocrlf=false", *args], check=True, stdout=subprocess.PIPE).stdout


def run_original(tmp):
    """Archive of HEAD in tmp/repo with the original outputs. Returns (repo dir, 'real' or 'stub' matplotlib)."""
    top = git("rev-parse", "--show-toplevel").decode("utf-8").strip()
    repo = os.path.join(tmp, "repo")
    with tarfile.open(fileobj=io.BytesIO(git("-C", top, "archive", "--format=tar", "HEAD"))) as tar:
        tar.extractall(repo, filter="data")
    env = dict(os.environ, PYTHONUTF8="1", MPLBACKEND="Agg")
    plots = "real" if importlib.util.find_spec("matplotlib") else "stub"
    if plots == "stub":
        pkg = os.path.join(tmp, "stub", "matplotlib")
        os.makedirs(pkg)
        open(os.path.join(pkg, "__init__.py"), "w").close()
        with open(os.path.join(pkg, "pyplot.py"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(PYPLOT_STUB)
        env["PYTHONPATH"] = os.path.dirname(pkg)
    for step in STEPS:
        p = subprocess.run([sys.executable, *step], cwd=repo, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if p.returncode:
            sys.stderr.write(p.stderr.decode("utf-8", "replace"))
            raise SystemExit(f"original code failed: {step}")
    return repo, plots


def max_abs(a, b):
    return float(np.abs(a.to_numpy() - b.to_numpy()).max())


def compare(res, run_dir):
    """gate_g3 of m13_3: continuous channels within TOL, counts, states and labels equal."""
    src_same = all(open(os.path.join(run_dir, f), "rb").read() == git("show", f"HEAD:{f}") for f in FILES)
    rd3, rd4 = os.path.join(run_dir, "results_module_3"), os.path.join(run_dir, "results_module_4")
    o3 = pd.read_csv(os.path.join(rd3, "module_1_2_3_all_scenarios.csv"))
    k = ["scenario_id", "time_min"]
    c4 = pd.read_csv(os.path.join(rd4, "M4_C4_integrated_dataset.csv")).sort_values(k)
    m5a = pd.read_csv(os.path.join(rd4, "M5_event_dataset.csv")).sort_values(k)
    m5b = pd.read_csv(os.path.join(rd4, "M5B_event_dataset.csv")).sort_values(k)
    d = {"theta_m2": 0.0, "pwp_m3": 0.0, "theta_d_wetness_m3": 0.0, "c1_c2": 0.0}
    lab = {"m5a_rows": 0, "m5a_equal": 0, "m5b_rows": 0, "m5b_equal": 0, "m4_c2_state_equal": True}
    feat = dict(zip(BOX.FEAT_COLS, ["acc_magnitude_mean_g", "dynamic_rms_g", "dynamic_variance_m_s4",
                                    "gyro_rms_deg_s", "tilt_reference_mean_deg"]))
    scenarios = list(BOX.scenarios())
    for sid in scenarios:
        f, g = res["full"][sid], o3[o3["scenario_id"] == sid].sort_values("time_min")
        assert len(f) == len(g)
        d["theta_m2"] = max(d["theta_m2"], max_abs(f["theta"], g["moisture_vwc_m3_m3"]))
        d["pwp_m3"] = max(d["pwp_m3"], max_abs(f["u"], g["pore_pressure_positive_kpa_synthetic"]))
        d["theta_d_wetness_m3"] = max(d["theta_d_wetness_m3"], max_abs(f["theta_d"], g["delayed_moisture_vwc_m3_m3"]),
                                      max_abs(f["wetness"], g["wetness_drive_0_1"]))
        b, cc = res["box"][sid], c4[c4["scenario_id"] == sid]
        assert len(b) == len(cc) and (b["time_min"].to_numpy() == cc["time_min"].to_numpy()).all()
        pairs = [(f"m4_{a}", f"m4_{o}") for a, o in feat.items()] + [
            ("c2_drive", "c2_pressure_drive_0_1"), ("c2_act", "c2_motion_activation_0_1"),
            ("c2_rms_g", "c2_dynamic_rms_g_synthetic"), ("c2_gyro_degs", "c2_gyro_rms_deg_s_synthetic"),
            ("c2_tilt_deg", "c2_tilt_deg_synthetic")]
        d["c1_c2"] = max([d["c1_c2"]] + [max_abs(b[a], cc[o]) for a, o in pairs])
        lab["m4_c2_state_equal"] &= bool((b["m4_state"].to_numpy() == cc["motion_state"].to_numpy()).all()
                                         and (b["c2_state"].to_numpy() == cc["c2_motion_state"].to_numpy()).all())
        a_ = m5a[m5a["scenario_id"] == sid]["event_state"].to_numpy()
        b_ = m5b[m5b["scenario_id"] == sid]["event_state_m5b"].to_numpy()
        lab["m5a_rows"] += len(a_)
        lab["m5a_equal"] += int((b["m5a_state"].to_numpy() == a_).sum())
        lab["m5b_rows"] += len(b_)
        lab["m5b_equal"] += int((b["m5b_state"].to_numpy() == b_).sum())
    raw, r = pd.read_csv(os.path.join(rd4, "M4_A1_raw_signals.csv")), res["raw"]
    phys = [("tilt_deg", "tilt_reference_deg")] + [(f"a{x}_ms2", f"a{x}_m_s2") for x in "xyz"] + [
        (f"g{x}_degs", f"g{x}_deg_s") for x in "xyz"]
    imu = {"n_samples": len(r), "n_samples_original": len(raw),
           "max_abs_diff_physical": max(max_abs(r[a], raw[o]) for a, o in phys),
           "raw_counts_equal": bool(all((r[f"{s}{x}_raw"].to_numpy() == raw[f"{s}{x}_raw"].to_numpy()).all()
                                        for s in "ag" for x in "xyz")),
           "state_equal": bool((r["state"].to_numpy() == raw["state"].to_numpy()).all())}
    fo = pd.read_csv(os.path.join(rd4, "M4_A2_features_10s.csv"))
    imu["max_abs_diff_features_10s"] = max(max_abs(res["feats"][a], fo[o]) for a, o in feat.items())
    ok = (src_same and all(v <= TOL for v in d.values()) and lab["m5a_equal"] == lab["m5a_rows"] > 0
          and lab["m5b_equal"] == lab["m5b_rows"] > 0 and lab["m4_c2_state_equal"] and len(r) == len(raw)
          and imu["max_abs_diff_physical"] <= TOL and imu["raw_counts_equal"] and imu["state_equal"]
          and imu["max_abs_diff_features_10s"] <= TOL)
    return bool(ok), {"run_sources_equal_head": src_same, "scenarios": scenarios, "max_abs_diff": d, "labels": lab,
                      "imu": imu, "tolerance": TOL}


def main():
    with tempfile.TemporaryDirectory(prefix="box_compare_") as tmp:
        run_dir, plots = run_original(tmp)
        ok, obs = compare(BOX.run_all(), run_dir)
    out = {"status": "PASS" if ok else "FAIL", "head": git("rev-parse", "HEAD").decode().strip(),
           "original_sha256": {f: hashlib.sha256(git("show", f"HEAD:{f}")).hexdigest() for f in FILES}, **obs,
           "matplotlib": plots, "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
    print(json.dumps(out, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
