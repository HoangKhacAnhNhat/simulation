# Kết quả chạy lại (F2, F5, F7)

Ngày chạy: 2026-11-30, Windows 11.

## Môi trường

| Venv | Dùng cho | Phiên bản |
|---|---|---|
| A | F2 (M6, M5-E) | Python 3.12.7, numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.9.1 (`requirements.txt`) |
| B | F5, F7 | Python 3.12.7, chỉ cài numpy 2.5.5 và pandas 3.1.1 |

Dữ liệu: md5 của hai zip trùng với bản ghi Zenodo (`afd2fbd5…` granite, `0497d416…` sandstone), và mọi file mà hai script đọc trùng CRC32 với file trong zip.

## F2: chạy lại M6 và M5-E

```
python validation/guangdong/m6_physics_pwp/run_m6.py <thư mục dữ liệu> <thư mục tạm>/m6
python validation/guangdong/m5e_rules_on_measured/run_m5e.py <thư mục dữ liệu> <thư mục tạm>/m5e
```

Thư mục đầu ra phải có sẵn trước khi chạy.

### M6: RMSE gộp của ΔPWP (kPa)

| Chiều | Mô hình | Đã lưu | Chạy lại | Độ lệch |
|---|---|---|---|---|
| A (granite → sandstone) | M6 | 0.5355029566 | 0.5355029888 | 3.2e-08 |
| A (granite → sandstone) | B0 | 0.6281940069 | 0.6281940069 | 0.0e+00 |
| A (granite → sandstone) | B1 | 0.5405891697 | 0.5405891697 | 0.0e+00 |
| A (granite → sandstone) | B2 | 0.5963208150 | 0.5963208150 | 0.0e+00 |
| B (sandstone → granite) | M6 | 0.6213164512 | 0.6213164948 | 4.4e-08 |
| B (sandstone → granite) | B0 | 0.3533784329 | 0.3533784329 | 0.0e+00 |
| B (sandstone → granite) | B1 | 0.5614481641 | 0.5614481641 | 1.1e-16 |
| B (sandstone → granite) | B2 | 0.9384785984 | 0.9384785984 | 0.0e+00 |

- M6, B0 và B1 lệch không quá 1e-6. B2 (GBR) không lệch.
- Tham số (a, n, τ) làm tròn 4 chữ số và hai bảng theo cảm biến trùng hoàn toàn.
- Verdict: đã lưu `PARTIAL`, chạy lại `PARTIAL`.

### M5-E

| Thí nghiệm | Sự kiện (phút) | Bắt được | Báo trước (phút) | Chạy lại |
|---|---|---|---|---|
| T1 | 282.4 | False | None | trùng |
| T1 | 306.1 | False | None | trùng |
| T2 | 18.5 | False | None | trùng |
| T2 | 32.6 | False | None | trùng |
| T2 | 38.9 | False | None | trùng |
| T2 | 64.0 | True | 6.0 | trùng |
| T2 | 74.7 | True | 16.7 | trùng |
| T2 | 86.3 | True | 28.3 | trùng |

- Toàn bộ `m5e_gate_result.json` và `m5e_sensitivity_c2_grid.csv` trùng hoàn toàn (so theo nội dung, xem D5).
- Verdict: đã lưu `PARTIAL` 3/8, chạy lại `PARTIAL` 3/8.

## F5: `compare_with_original.py` (venv B)

```
python validation/reimpl/compare_with_original.py
```

Mã thoát 0. `head` là commit plan, tức `upstream/main` cộng ba file trong `validation/`; `original_sha256` là SHA256 của ba file của tác giả.

```json
{
  "status": "PASS",
  "head": "272c9898d235a8a9a15b1e2e2da993e0917f1424",
  "original_sha256": {
    "rainfall_moisture_simulation_v2.py": "f9c9a97ebe0fa346b53bc450c4cb640928e5f10f029f25a0aab246a854ada0f5",
    "pore_pressure_module_3.py": "7047b56309814dc1f3a02413fecafac217744eabf4cd7de8fbcc048f621e0e28",
    "module_4_motion_model.py": "60fa6ba3ce221cf75b5ab3979a2d60d33052b7a77553408cdbe23053d9ac02e7"
  },
  "run_sources_equal_head": true,
  "scenarios": [
    "HIGH_40mmh_10min",
    "HIGH_40mmh_20min",
    "HIGH_40mmh_30min",
    "LOW_20mmh_10min",
    "LOW_20mmh_20min",
    "LOW_20mmh_30min"
  ],
  "max_abs_diff": {
    "theta_m2": 0.0,
    "pwp_m3": 0.0,
    "theta_d_wetness_m3": 0.0,
    "c1_c2": 1.5265566588595902e-15
  },
  "labels": {
    "m5a_rows": 900,
    "m5a_equal": 900,
    "m5b_rows": 900,
    "m5b_equal": 900,
    "m4_c2_state_equal": true
  },
  "imu": {
    "n_samples": 144000,
    "n_samples_original": 144000,
    "max_abs_diff_physical": 1.7763568394002505e-14,
    "raw_counts_equal": true,
    "state_equal": true,
    "max_abs_diff_features_10s": 7.105427357601002e-15
  },
  "tolerance": 1e-09,
  "matplotlib": "stub",
  "python": "3.12.7",
  "numpy": "2.5.5",
  "pandas": "3.1.1"
}
```

Hai phép kiểm thêm, không nằm trong gate:
- Chạy bằng Python 3.12, numpy 2.4.4, pandas 3.0.2, có cài matplotlib thật: PASS, lệch lớn nhất 1,8e-14.
- Đổi thử từng thứ một rồi so lại, trong bộ nhớ và thư mục tạm: `TAU_MIN` + 1e-6, `K_IN` + 1e-9, `DEF_ON` = 0,3, `A_DEF` = 0,3, seed 43, và một byte thêm vào file nguồn. Cả sáu lần đều FAIL như mong đợi.

## F7

- Trong `validation/reimpl/` không có lệnh import `src` hay landslide_ai.
- Cả hai script chạy được trong venv B, mã thoát 0. `export_tables.py` ghi `box_1min.csv` (900 dòng, 28 cột) và `box_imu_10hz.csv` (144 000 dòng, 25 cột); tên cột khớp `channels_box.csv`, và mọi dòng có `provenance = SIMULATED_SENSOR`.
- So với hai bảng m13_3 gốc: cùng cột, cùng thứ tự, cột chữ và cột nguyên trùng, cột số thực lệch tối đa 1,8e-15.
