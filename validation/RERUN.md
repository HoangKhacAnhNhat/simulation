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

## H2: chạy lại pwp4_L

Ngày chạy: 2026-11-30, Windows 11, CPU. Dữ liệu: bốn file mà `run_pwp4_L.py` đọc trùng SHA256 với `pwp4_L_environment.json` (`input_sha256_equal`).

```
python validation/guangdong/pwp4_L_box_pretrain/rerun.py <thư mục dữ liệu>
```

| Venv | Phiên bản | Kết quả | Mã thoát |
|---|---|---|---|
| C (gate H2) | Python 3.12.7, numpy 2.4.4, pandas 3.0.2, scipy 1.17.1, scikit-learn 1.8.0, torch 2.11.0 (bản CPU), pyarrow 25.0.1; là các phiên bản ghi trong `pwp4_L_environment.json`, trừ pyarrow (không ghi ở đó) và bản dựng của torch | PASS, `L_FAIL` | 0 |
| D (kiểm thêm, không nằm trong gate) | Python 3.12.7, `requirements.txt` (numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.9.1, torch 2.11.0), pyarrow 25.0.1 | PASS, `L_FAIL` | 0 |

Độ lệch tuyệt đối lớn nhất của RMSE (kPa) so với bản đã lưu; gộp là qua hai chiều, cảm biến là qua 10 dòng của `pwp4_L_per_sensor.csv`. Ngưỡng 1e-6 chỉ áp cho B0, B1 và M6@1min; bốn mô hình còn lại chỉ ghi độ lệch.

| Mô hình | C, gộp | C, cảm biến | D, gộp | D, cảm biến |
|---|---|---|---|---|
| B0 | 0 | 0 | 0 | 1.1e-16 |
| B1 | 0 | 0 | 1.1e-16 | 1.4e-16 |
| M6@1min | 0 | 0 | 6.1e-09 | 1.1e-08 |
| L-Z | 0 | 0 | 0 | 5.6e-17 |
| L-F | 0 | 0 | 0 | 8.9e-16 |
| NoSim-L | 0 | 0 | 1.1e-16 | 1.1e-16 |
| B2 | 0 | 0 | 1.3e-03 | 2.9e-03 |

Ở venv D chỉ B2 (GBR) lệch đáng kể; nhiều khả năng do phiên bản thư viện (chưa tách riêng nguyên nhân). Venv C trùng hoàn toàn; phiên bản thư viện trùng với lần chạy gốc, trừ bản dựng của torch (A2-D3).

JSON của `rerun.py` ở venv C:

```json
{
  "status": "PASS",
  "keys_equal": true,
  "conclusion": {
    "stored": "L_FAIL",
    "rerun": "L_FAIL",
    "ok": true
  },
  "flags": {
    "beats_min_B0_B1_M6": {
      "stored": {
        "A_fit_T1_predict_T2": false,
        "B_fit_T2_predict_T1": false
      },
      "rerun": {
        "A_fit_T1_predict_T2": false,
        "B_fit_T2_predict_T1": false
      },
      "equal": true
    },
    "beats_NoSim_L": {
      "stored": {
        "A_fit_T1_predict_T2": false,
        "B_fit_T2_predict_T1": false
      },
      "rerun": {
        "A_fit_T1_predict_T2": false,
        "B_fit_T2_predict_T1": false
      },
      "equal": true
    }
  },
  "tolerance": 1e-06,
  "within_tolerance": {
    "B0": true,
    "B1": true,
    "M6@1min": true
  },
  "reported_only": [
    "L-Z",
    "L-F",
    "NoSim-L",
    "B2"
  ],
  "pooled_rmse_kPa": {
    "A_fit_T1_predict_T2": {
      "L-Z": {
        "stored": 1.1441502113672006,
        "rerun": 1.1441502113672006,
        "abs_diff": 0.0
      },
      "L-F": {
        "stored": 0.7205179510681083,
        "rerun": 0.7205179510681083,
        "abs_diff": 0.0
      },
      "NoSim-L": {
        "stored": 0.536493049031641,
        "rerun": 0.536493049031641,
        "abs_diff": 0.0
      },
      "B2": {
        "stored": 0.5982822834764923,
        "rerun": 0.5982822834764923,
        "abs_diff": 0.0
      },
      "B0": {
        "stored": 0.6315996867051005,
        "rerun": 0.6315996867051005,
        "abs_diff": 0.0
      },
      "B1": {
        "stored": 0.5432598643046957,
        "rerun": 0.5432598643046957,
        "abs_diff": 0.0
      },
      "M6@1min": {
        "stored": 0.5405544748598746,
        "rerun": 0.5405544748598746,
        "abs_diff": 0.0
      }
    },
    "B_fit_T2_predict_T1": {
      "L-Z": {
        "stored": 4.3981750137649085,
        "rerun": 4.3981750137649085,
        "abs_diff": 0.0
      },
      "L-F": {
        "stored": 4.150259663213561,
        "rerun": 4.150259663213561,
        "abs_diff": 0.0
      },
      "NoSim-L": {
        "stored": 0.5457509932325393,
        "rerun": 0.5457509932325393,
        "abs_diff": 0.0
      },
      "B2": {
        "stored": 0.9177416999934989,
        "rerun": 0.9177416999934989,
        "abs_diff": 0.0
      },
      "B0": {
        "stored": 0.3537888371638617,
        "rerun": 0.3537888371638617,
        "abs_diff": 0.0
      },
      "B1": {
        "stored": 0.5650787128577665,
        "rerun": 0.5650787128577665,
        "abs_diff": 0.0
      },
      "M6@1min": {
        "stored": 0.6364553887344402,
        "rerun": 0.6364553887344402,
        "abs_diff": 0.0
      }
    }
  },
  "per_sensor_abs_diff": {
    "A_fit_T1_predict_T2 1#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "A_fit_T1_predict_T2 2#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "A_fit_T1_predict_T2 3#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "A_fit_T1_predict_T2 4#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "A_fit_T1_predict_T2 5#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "B_fit_T2_predict_T1 1#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "B_fit_T2_predict_T1 2#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "B_fit_T2_predict_T1 3#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "B_fit_T2_predict_T1 4#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    },
    "B_fit_T2_predict_T1 5#": {
      "L-Z": 0.0,
      "L-F": 0.0,
      "NoSim-L": 0.0,
      "B2": 0.0,
      "B0": 0.0,
      "B1": 0.0,
      "M6@1min": 0.0
    }
  },
  "python": "3.12.7 (tags/v3.12.7:0b05ead, Oct  1 2024, 03:06:41) [MSC v.1941 64 bit (AMD64)]",
  "packages": {
    "numpy": "2.4.4",
    "pandas": "3.0.2",
    "scipy": "1.17.1",
    "scikit-learn": "1.8.0",
    "torch": "2.11.0+cpu"
  },
  "platform": "Windows-11-10.0.26300-SP0",
  "device": "cpu",
  "box_code_sha256_lf": "338ac72a824834944f3191fa651533592dfe4a7fdf8b46fc72b4ebacedfa5dad",
  "input_sha256_equal": true
}
```

Hai phép kiểm thêm, không nằm trong gate:
- Thử từng thay đổi một trong bộ nhớ, trên `compare()`: RMSE của B0, B1, M6@1min lệch ±2e-6 (gộp), +2e-6 (cảm biến) hoặc NaN (gộp); verdict đổi; một cờ đổi; thiếu một cảm biến. Tất cả ra FAIL. Lệch 5e-7, và lệch 0,1 ở bốn mô hình chỉ báo cáo, ra PASS. 44/44 như mong đợi.
- Không cài pyarrow: `run_pwp4_L.py` dừng ngay khi ghi parquet, mã thoát 1 (A2-D1).
