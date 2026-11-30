# Deviations

SHA256 của hai file yêu cầu, chép nguyên từng byte từ `main` của landslide_ai:

- `PLAN.md`: `0d2f2e46fbe1d39e80168dd461db2f35b47102feaa5c6371128968670eace06d`
- `PLAN_A1.md`: `6df7022c551b046d7dd5f74f2b9b94cbe2d2bce88c2c2fc0fc54ae6e29e96442`

Lúc commit này `upstream/main` ở `a11fa63`, đúng base ghi trong plan.

## D1. Thay thế matplotlib khi chạy code gốc

- **Yêu cầu:** F7 đòi cả hai script chạy trong venv chỉ có numpy và pandas. Ba file của tác giả `import matplotlib.pyplot` để vẽ hình.
- **Đã làm:** khi venv không có matplotlib, `compare_with_original.py` đặt một gói `matplotlib` giả trong thư mục tạm, chỉ để bỏ qua phần vẽ. Ba file của tác giả giữ nguyên từng byte (`run_sources_equal_head`). Khi có matplotlib thật thì dùng matplotlib thật; JSON ghi `matplotlib: real` hay `stub`.
- **Kiểm:** hai cách đều PASS (`RERUN.md`).

## D2. Nguồn chép lấy từ git, không lấy từ thư mục làm việc

- Thư mục làm việc của landslide_ai đang ở nhánh khác và có xuống dòng CRLF, nên SHA256 của `box_reimpl.py` ở đó khác A1.1.
- **Đã làm:** mọi file lấy bằng `git show origin/main:<file>` (`d5305fc`). SHA256 khớp A1.1. `gate_g3`, `box_tables` và D12 cũng đọc từ đó.

## D3. Fork có sẵn

- Fork `TQanh23/simulation` đã tồn tại, nên không chạy `gh repo fork`. Nhánh `validation-guangdong` tạo từ `upstream/main` (`a11fa63`) trong một bản clone mới, `core.autocrlf=false`. Nhánh cũ `m6-physics-pwp` của fork không bị đụng tới.

## D4. Khác biệt nhỏ so với `gate_g3`

- "Ba file trùng byte với clone" đổi thành "trùng byte với HEAD", vì script chạy ngay trong repo.
- Bỏ hai trường chỉ để ghi chú (`run_dir`, `imu_seeded`). Thêm `head`, `original_sha256` và phiên bản thư viện. Các phép so và ngưỡng 1e-9 giữ nguyên.

## D5. Xuống dòng của JSON khi chạy lại trên Windows

- `run_m6.py` và `run_m5e.py` ghi JSON bằng `open(..., "w")`, nên trên Windows đầu ra có CRLF. So F2 theo nội dung, không theo byte. Không sửa hai script.

## D6. Bản dữ liệu đã giải nén thiếu file ảnh

- Thư mục dữ liệu dùng để chạy thiếu 8 file ảnh (`.tif`, `.png`) trong `0_Sensors/` và `CRP/` so với zip. Hai script không đọc các file này; các file còn lại trong hai thư mục đó trùng CRC32 với zip.

## D7. Commit của plan

- A1 ghi "commit ngay sau `PLAN.md`". Hai file nằm chung một commit đầu tiên, trước khi chép code.

# A2

SHA256 của file yêu cầu, chép nguyên từng byte từ `main` của landslide_ai (`c834ba6`, PR #74):

- `PLAN_A2.md`: `c9ccde99db10fd69b0a61f69f9ef148e2350259e38116e96fc0b150682fe4bf9`

Lúc commit này `upstream/main` ở `d6a6775`, và `git diff d6a6775 upstream/main --stat -- validation/` rỗng.

Những chỗ khác yêu cầu, và chỗ cần ghi rõ:

## A2-D1. Cần thêm pyarrow

- A2.2 ghi thư viện cần là numpy, pandas, scipy, scikit-learn, torch. `run_pwp4_L.py` còn gọi `to_parquet`, nên cần pyarrow; không có pyarrow thì script dừng với `ImportError`.
- **Đã làm:** cài thêm pyarrow 25.0.1 trong venv chạy lại. Không sửa script. `requirements.txt` chỉ thêm dòng `torch`, đúng A2.4; README ghi lệnh cài có `pyarrow`.

## A2-D2. Nguồn chép

- Thư mục làm việc của landslide_ai đang ở nhánh khác. A2 lấy từ blob trên `main` (`c834ba6`); 7 file lấy bằng `git archive db5141b` (với `core.autocrlf=false`), SHA256 và từng byte trùng với blob.

## A2-D3. torch bản CPU

- Lần chạy gốc dùng torch 2.11.0+cu126 trên CPU. Lần chạy lại dùng 2.11.0 bản CPU. Kết quả trùng hoàn toàn ở venv C (`RERUN.md`).

## A2-D4. Phiên bản thư viện khác `requirements.txt`

- `requirements.txt` ghim phiên bản của M6/M5-E, khác `pwp4_L_environment.json`. Gate H2 chạy theo `pwp4_L_environment.json`; thêm một lần chạy theo `requirements.txt`. Cả hai PASS.

## A2-D5. So theo cảm biến và thư mục tạm

- Gate JSON không có RMSE theo cảm biến, nên `rerun.py` so phần này từ `pwp4_L_per_sensor.csv`.
- Thư mục tạm đặt ở ổ D, ngoài repo, qua biến `TMP`, vì ổ C gần đầy.
