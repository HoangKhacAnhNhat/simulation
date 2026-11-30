"""Chạy lại pwp4_L và so với kết quả đã lưu (gate H2, PLAN_A2.md mục A2.2).

Dựng trong một thư mục tạm ngoài repo bố cục mà run_pwp4_L.py cần, chạy nguyên script đó, rồi so gate và bảng theo cảm biến.
In JSON ra stdout (log của run_pwp4_L.py ra stderr); mã thoát 0 = PASS, khác 0 = FAIL. Không ghi gì vào repo.
Cần numpy, pandas, scipy, scikit-learn, torch, và pyarrow (run_pwp4_L.py ghi parquet; DEVIATIONS.md, A2-D1).

    python validation/guangdong/pwp4_L_box_pretrain/rerun.py <thư mục có 01_Granite_slope/ và 02_Sandstone_Slope/>
"""
import csv
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALIDATION = HERE.parents[1]
TOL = 1e-6
GATED = ("B0", "B1", "M6@1min")
MODELS = ("L-Z", "L-F", "NoSim-L", "B2") + GATED
FLAGS = ("beats_min_B0_B1_M6", "beats_NoSim_L")
LAYOUT = {"experiments/pwp/pwp4_L/pwp4_L_plan.md": HERE / "pwp4_L_plan.md",
          "experiments/pwp/pwp4_L/run_pwp4_L.py": HERE / "run_pwp4_L.py",
          "experiments/iot/m13/m13_3_box_reimpl.py": VALIDATION / "reimpl" / "box_reimpl.py"}


def rerun(root, tmp):
    for rel, src in LAYOUT.items():
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, tmp / rel)
    # Regular packages, so that no other installed `experiments` package can win the import.
    for pkg in ("experiments", "experiments/iot", "experiments/iot/m13"):
        (tmp / pkg / "__init__.py").touch()
    for out in ("artifacts/gates", "artifacts/hashes"):
        (tmp / out).mkdir(parents=True)
    subprocess.run([sys.executable, "experiments/pwp/pwp4_L/run_pwp4_L.py", str(root)], cwd=tmp, stdout=sys.stderr, check=True)
    return read(tmp / "artifacts/gates"), json.loads((tmp / "artifacts/hashes/pwp4_L_environment.json").read_text(encoding="utf-8"))


def read(folder):
    """gate, {(direction, sensor): {model: RMSE}}"""
    gate = json.loads((folder / "pwp4_L_gate_result.json").read_text(encoding="utf-8"))
    with open(folder / "pwp4_L_per_sensor.csv", encoding="utf-8", newline="") as f:
        sensors = {(r["direction"], r["sensor"]): {m: float(r[f"RMSE {m}"]) for m in MODELS} for r in csv.DictReader(f)}
    return gate, sensors


def compare(stored, new):
    (g0, s0), (g1, s1) = stored, new
    p0, p1 = g0["pooled_rmse_kPa"], g1["pooled_rmse_kPa"]
    keys_equal = p0.keys() == p1.keys() and s0.keys() == s1.keys()
    if not keys_equal:
        return {"status": "FAIL", "keys_equal": False}
    pooled = {d: {m: {"stored": p0[d][m], "rerun": p1[d][m], "abs_diff": abs(p1[d][m] - p0[d][m])} for m in MODELS} for d in p0}
    sensor = {f"{d} {k}": {m: abs(s1[d, k][m] - s0[d, k][m]) for m in MODELS} for d, k in s0}
    # `<=` is False for NaN, so a NaN fails.
    within = {m: all(r[m]["abs_diff"] <= TOL for r in pooled.values()) and all(r[m] <= TOL for r in sensor.values()) for m in GATED}
    conclusion = {"stored": g0["conclusion"], "rerun": g1["conclusion"], "ok": g0["conclusion"] == g1["conclusion"] == "L_FAIL"}
    flags = {f: {"stored": g0[f], "rerun": g1[f], "equal": g0[f] == g1[f]} for f in FLAGS}
    ok = conclusion["ok"] and all(f["equal"] for f in flags.values()) and all(within.values())
    return {"status": "PASS" if ok else "FAIL", "keys_equal": True, "conclusion": conclusion, "flags": flags, "tolerance": TOL,
            "within_tolerance": within, "reported_only": [m for m in MODELS if m not in GATED], "pooled_rmse_kPa": pooled,
            "per_sensor_abs_diff": sensor}


def main(root):
    root = Path(root).resolve()
    with tempfile.TemporaryDirectory(prefix="pwp4_L_") as tmp:
        tmp = Path(tmp).resolve()
        if VALIDATION.parent in tmp.parents:
            raise SystemExit(f"STOP: temporary directory {tmp} is inside the repo")
        new, env = rerun(root, tmp)
    res = compare(read(HERE), new)
    stored_env = json.loads((HERE / "pwp4_L_environment.json").read_text(encoding="utf-8"))
    res.update(python=env["python"], packages=env["packages"], platform=env["platform"], device=env["device"],
               box_code_sha256_lf=env["box_code_sha256_lf"], input_sha256_equal=env["input_sha256"] == stored_env["input_sha256"])
    print(json.dumps(res, indent=2))
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
