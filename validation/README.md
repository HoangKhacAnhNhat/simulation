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
