# Kiểm M3/M5 trên dữ liệu máng Quảng Đông, và bản cài đặt lại M1–M5

**English summary.** This folder checks the pore-pressure (M3) and event-rule (M5) ideas of this repository on measured data from two published laboratory flume tests (Zenodo 10.5281/zenodo.19470865, CC BY 4.0). Both pre-registered steps ended **PARTIAL**. M6 (physics-structured PWP model, blind transfer granite ↔ sandstone) beats the baselines in one direction only, and within noise. M5-E (M5-B rules, constants unchanged) catches 3 of 8 observed failures. The folder also contains a re-implementation of M1–M5 that reproduces the original code to floating-point precision. No file of the author is changed. Two lab tests; no field validity and no failure prediction are claimed.

## Mục đích

- **M6:** một mô hình PWP có cấu trúc vật lý (bể nước treo, 3 tham số), khớp trên một sườn máng, có đoán được PWP của sườn kia tốt hơn các mô hình nền không.
- **M5-E:** bộ quy tắc M5-B, giữ nguyên hằng số, chạy trên VWC và PWP đo được, có vào trạng thái `DEFORMATION` hoặc `SLIDING` trước các lần phá hủy quan sát qua camera không.
- **Cài đặt lại M1–M5:** một module có nguồn cho từng hằng số, và phép so tương đương với code gốc.

| Thư mục, file | Nội dung |
|---|---|
| `PLAN.md`, `PLAN_A1.md` | yêu cầu của phần này, commit trước khi chép code |
| `DEVIATIONS.md` | những chỗ làm khác yêu cầu |
| `guangdong/m6_physics_pwp/` | M6: plan, script, report, gate, bảng CSV (chép nguyên, `SHA256SUMS`) |
| `guangdong/m5e_rules_on_measured/` | M5-E: plan, script, report, gate, bảng CSV (chép nguyên, `SHA256SUMS`) |
| `reimpl/` | bản cài đặt lại M1–M5, phép so với code gốc, xuất bảng (`SHA256SUMS`) |
| `RERUN.md`, `requirements.txt` | kết quả chạy lại và phiên bản thư viện |

## Dữ liệu

- DOI [10.5281/zenodo.19470865](https://doi.org/10.5281/zenodo.19470865), giấy phép CC BY 4.0, nhãn `THIRD_PARTY_SENSOR`.
- Ghi công: Li, S., Han, P., Gong, W., Tao, T., Mo, S., Tao, L., Chen, K., Zhang, J., Hu, K., Zhu, Z., Li, R., Han, B., Li, F. (2026). *Monitoring dataset for "Lithological controls on infiltration and failure characteristics of rainfall-induced landslides: experimental study of slopes in northern Guangdong, China"*. Zenodo.
- Dữ liệu (khoảng 600 MB) không nằm trong repo. Tải `01_Granite_slope.zip` và `02_Sandstone_Slope.zip` từ DOI, giải nén vào cùng một thư mục để có `01_Granite_slope/` và `02_Sandstone_Slope/`.

## Cách chạy

Python 3.12; phiên bản thư viện đã dùng: numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.9.1. Thư mục đầu ra đặt ngoài repo và tạo trước khi chạy hai script đầu.

```
pip install -r validation/requirements.txt
python validation/guangdong/m6_physics_pwp/run_m6.py <thư mục dữ liệu> <thư mục tạm>/m6
python validation/guangdong/m5e_rules_on_measured/run_m5e.py <thư mục dữ liệu> <thư mục tạm>/m5e
python validation/reimpl/compare_with_original.py
python validation/reimpl/export_tables.py <thư mục tạm>/tables
```

Hai script trong `reimpl/` chỉ cần numpy và pandas. Không commit đầu ra.

## Kết quả

| Bước | Verdict trong file gate | Tóm tắt |
|---|---|---|
| M6 | `"gate": "PARTIAL"` | M6 thắng ở chiều A (0,536 so với 0,541 của B1, trong mức nhiễu), thua ở chiều B (0,621 so với 0,353 của B0). |
| M5-E | `"verdict": "PARTIAL"`, `"detected_of_events": "3/8"` | Bắt được 3/8 sự kiện, và chỉ có một lần báo sớm thật, 6 phút trước lần phá hủy ở phút 64. Hai sự kiện còn lại (74,7 và 86,3 phút) được tính chỉ vì trạng thái chưa rời `DEFORMATION`. |

RMSE gộp của ΔPWP (kPa) trong M6:

| Chiều | M6 | B0 giữ nguyên | B1 tuyến tính VWC | B2 GBR |
|---|---|---|---|---|
| A: khớp granite, đoán sandstone | 0,536 | 0,628 | 0,541 | 0,596 |
| B: khớp sandstone, đoán granite | 0,621 | 0,353 | 0,561 | 0,938 |

Chạy lại ngày 30/11/2026 cho cùng verdict (`RERUN.md`).

## Giới hạn

- M6, "Not claimed": "No failure-time prediction, no soil-mechanics parameters, no field validity. Two experiments only."
- M5-E, "Not claimed": "Two lab tests only; no field validity; thresholds are the repo's synthetic assumptions."
- Hai thí nghiệm máng trong phòng thí nghiệm; không phải kiểm chứng ngoài thực địa.

## Bản cài đặt lại M1–M5

Những điểm khác so với code gốc:
- một module duy nhất (`reimpl/box_reimpl.py`), mọi hằng số đặt ở đầu file và có nguồn ghi trong `reimpl/params_source.md`;
- `run_all(seed)` chạy cả 6 kịch bản mà không ghi file nào;
- bảng đầu ra gọn (`reimpl/export_tables.py`), kèm từ điển kênh `reimpl/channels_box.csv` ghi đơn vị, cơ sở vật lý và loại nhãn;
- có phép kiểm tương đương với code gốc (`reimpl/compare_with_original.py`).

Bản này **không thay** code gốc và **không đổi** kết quả nào. Mọi đầu ra là `SIMULATED_SENSOR`.

Kết quả F5: **PASS**. Các kênh số lệch tối đa 1,8e-14 (ngưỡng 1e-9); số đếm thô IMU (144 000 mẫu), trạng thái M4/C2 và nhãn M5-A, M5-B (900/900) trùng hoàn toàn. JSON đầy đủ ở `RERUN.md`.

Bản cài đặt lại cho kết quả trùng với code gốc; nó không phải một mô hình mới và không thay code gốc. Phương trình, hằng số và kịch bản là của Hoàng Khắc Anh Nhật.

Hai giới hạn:
- PWP ở M3 là hàm của θ, nên dự đoán PWP từ θ không phải là kiểm chứng;
- cả 6 kịch bản dùng chung một chuỗi IMU, nên IMU không mang thông tin về kịch bản.

## Ghi chú cho tác giả

Những gì bước m13_3 của landslide_ai đã thấy khi cài đặt lại M1–M5:
- chạy lại code gốc với seed 42 cho kết quả lệch tối đa 2e-14;
- nhãn M5 trùng 900/900;
- cả 6 kịch bản dùng chung một chuỗi IMU 240 phút (D8 của m13_3).

## Ghi công

Ghi công: các module M1–M5 là của Hoàng Khắc Anh Nhật; phần `validation/` do Quynh viết.

## Huấn luyện trước trên mô phỏng hộp đất (pwp4_L)

Mục đích: GRU nhỏ học trên M1–M3, giữ nguyên hằng số (160 trong 200 kịch bản mưa thêm; 6 kịch bản gốc chỉ dùng để kiểm code), fine-tune trên một sườn, rồi chuyển giao mù sang sườn kia.

Yêu cầu của phần này là `PLAN_A2.md`. Thư mục `guangdong/pwp4_L_box_pretrain/` có plan, script, report, deviation, gate, bảng theo cảm biến và môi trường, chép nguyên từ landslide_ai (`SHA256SUMS`), và `rerun.py` để chạy lại. Dữ liệu Quảng Đông là `THIRD_PARTY_SENSOR`; mô phỏng hộp đất là `SIMULATED_SENSOR`.

```
pip install -r validation/requirements.txt pyarrow
python validation/guangdong/pwp4_L_box_pretrain/rerun.py <thư mục dữ liệu>
```

`run_pwp4_L.py` ghi parquet nên cần thêm `pyarrow` (`DEVIATIONS.md`, A2-D1).

### Kết quả

RMSE gộp của ΔPWP (kPa), chép từ `pwp4_L_gate_result.json`, làm tròn 3 chữ số:

| Chiều | L-Z | L-F | NoSim-L | B0 | B1 | M6@1min | B2 |
|---|---|---|---|---|---|---|---|
| A: khớp granite, đoán sandstone | 1,144 | 0,721 | 0,536 | 0,632 | 0,543 | 0,541 | 0,598 |
| B: khớp sandstone, đoán granite | 4,398 | 4,150 | 0,546 | 0,354 | 0,565 | 0,636 | 0,918 |

- L-Z: chỉ học trên mô phỏng. L-F: L-Z rồi fine-tune trên sườn huấn luyện. NoSim-L: cùng mạng, không dùng mô phỏng.
- B0 giữ nguyên, B1 tuyến tính theo VWC, M6@1min là M6 ở bước 1 phút, B2 (GBR) chỉ báo cáo.

Verdict trong file gate: `"conclusion": "L_FAIL"`. Huấn luyện trước trên mô phỏng hộp đất không giúp dự đoán ΔPWP của máng thật tốt hơn mô hình vật lý 3 tham số (M6) hay các đối thủ đơn giản.

### Giới hạn của pwp4_L

Chép nguyên mục 8 của `pwp4_L_plan.md`:

- Hai thí nghiệm máng trong phòng thí nghiệm; không phải kiểm chứng ngoài thực địa.
- T1 và T2 đã được nhìn ở M6 và M5-E. Không còn phép kiểm định mù nào.
- Hộp đất và máng khác nhau về cường độ mưa, thời gian mưa và biên độ PWP (m13_3: hộp đất là một miền riêng).
- PWP của mô phỏng là hàm của θ trễ. Nếu L-F thắng, phần thắng có thể chỉ là tham số trễ học từ mô phỏng, tức điều M6 đã có.

Fine-tune của L-F chạy đúng 20 epoch theo plan; ở chiều B tập sandstone nhỏ nên chỉ có khoảng 40 bước cập nhật, vì vậy kết quả này không cho biết fine-tune lâu hơn sẽ ra sao. NoSim-L, học đủ trên sandstone, vẫn thua B0 ở chiều B.

### Ghi chú cho tác giả về pwp4_L

Mạng học trên mô phỏng dự đoán biên độ ΔPWP cao gấp 2,7 lần (sandstone) đến 9,7 lần (granite) so với số đo, cùng chiều với việc hồi quy tuyến tính ở Stage 4 dự đoán quá cao trên granite. Trên chính mô phỏng, mạng học lại gần đúng công thức M3 (RMSE 0,14 kPa); đó là kiểm code, không phải kiểm chứng.

### Ghi công của pwp4_L

Phương trình, hằng số và kịch bản gốc của hộp đất là của Hoàng Khắc Anh Nhật; 200 kịch bản mưa thêm và phần pwp4_L do Quynh viết.
