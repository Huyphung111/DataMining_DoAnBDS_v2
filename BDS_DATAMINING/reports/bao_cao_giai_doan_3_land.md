# BÁO CÁO GIAI ĐOẠN 3C — LÀM SẠCH ĐẤT & HUẤN LUYỆN MÔ HÌNH RIDGE

> Giải thích script `giai_doan_3_land_clean_train_ridge.py`. Cột tiếng Anh có chú thích tiếng Việt trong ngoặc. Số liệu lấy từ lần chạy thực tế.

---

## 1. Mục tiêu & đầu vào/đầu ra
File này làm sạch sâu và huấn luyện mô hình cho **Đất (land)** — loại có **nhiều dòng nhất**.

- **Đầu vào:** `data/interim/land_location_normalized.csv` — **27.046 dòng × 28 cột**.
- **Đầu ra:** `land_cleaned_stage3.csv`, `land_train_80.csv`, `land_test_20.csv`, `land_ridge_test_predictions.csv`, và report kỹ thuật `giai_doan_3_land_cleaning_ridge_report.md`.

---

## 2. Nguyên tắc làm sạch (chống rò rỉ — leakage)
- **Không dùng giá/m²** làm feature (chỉ để soi outlier).
- **Bỏ Bedrooms/Bathrooms/Floors** vì đất không có phòng/tầng.
- **Không đưa nguyên văn** text vào mô hình; chỉ trích **cờ nhị phân**: `has_tho_cu` (thổ cư), `has_so_rieng` (sổ riêng), `has_quy_hoach` (quy hoạch), `has_mat_tien` (mặt tiền), `has_hem_xe_hoi` (hẻm xe hơi), `has_phan_lo` (phân lô/dự án), `has_dat_vuon` (đất vườn/nông nghiệp), `has_dat_nen` (đất nền), `has_goc_2_mat_tien` (góc 2 mặt tiền).

---

## 3. Phương pháp xử lý OUTLIER (điểm nhấn)

> Dùng **ngưỡng cố định theo miền hợp lý**, KHÔNG cắt tự động theo IQR/tứ phân vị.

Đất là loại **"bẩn" nhất**: dữ liệu gốc có Price tới **660 tỷ tỷ**, Area tới **26 triệu m²**, giá/m² lệch khủng khiếp (std hơn 100.000). Tứ phân vị/bách phân vị được tính để thấy rõ độ lệch này và chọn ngưỡng cắt. Đây cũng là lý do đất bị loại **nhiều nhất** (gần 15%).

**Các ngưỡng outlier áp dụng cho đất:**

| Cột | Khoảng giữ lại |
|---|---|
| Area (diện tích) | 20–10.000 m² |
| price_per_m2 (giá/m²) | 2–300 triệu/m² |
| Price (tổng giá) | 500–300.000 triệu (0,5–300 tỷ) |
| Width (chiều ngang) | 2–300 m |
| Length (chiều dài) | 3–500 m |
| Alley Width (rộng hẻm/đường vào) | 0,5–100 m |

---

## 4. Các luật làm sạch (rule) & số dòng loại

| Rule | Số dòng khớp | Nội dung |
|---|---:|---|
| R1–R5 (loại sai/thiếu/trùng/text) | 0 | Đã sạch từ giai đoạn trước |
| R6 Area ngoài 20–10.000 | 792 | Outlier diện tích |
| R7 giá/m² ngoài 2–300 | **3.267** | Outlier giá/m² (luật loại nhiều nhất) |
| R8 tổng giá ngoài 500–300.000 | 827 | Outlier tổng giá |
| R9 Width ngoài 2–300 | 96 | Chiều ngang vô lý |
| R10 Length ngoài 3–500 | 35 | Chiều dài vô lý |
| R11 Alley Width ngoài 0,5–100 | 60 | Rộng hẻm vô lý |

- Luật chồng lặp → **tổng loại thực tế = 3.972 dòng**.
- **Dữ liệu đất sạch còn lại: 23.074 dòng.**

**Hiệu quả:** std của Price giảm cực mạnh từ **4.516.226 → 28.410**, Area từ **188.963 → 1.332**, giá/m² từ **100.155 → 44,6** — dữ liệu từ chỗ gần như không dùng được trở nên hợp lý.

---

## 5. Xử lý thiếu & chọn feature
- Tạo cờ "thiếu": `width_missing`, `length_missing`, `alley_width_missing`, `position_missing`, `direction_missing`, `road_type_missing`.
- Điền khuyết: số → **trung vị (median)**, chữ → **hay gặp nhất (most_frequent)**.

**Feature đưa vào mô hình:**
- **Số (20 cột):** Area, log_area, Width, Length, Alley Width + 6 cờ "thiếu" + 9 cờ text.
- **Phân loại (4 cột):** ward (phường), Position (thế đất), Direction (hướng), Road Type (loại đường).

---

## 6. Phương pháp mô hình hóa
- **Chia 80/20:** train 18.459 / test 4.615 (`random_state=42`).
- **Pipeline:** số → điền trung vị → StandardScaler; chữ → OneHotEncoder (`min_frequency=10`).
- **RidgeCV** chọn alpha qua cross-validation 5 fold. Alpha chọn được: **0.1**.
- **Target: `log_price`**, đánh giá đổi ngược bằng `expm1`.

---

## 7. Kết quả mô hình

| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.7116 | **0.7118** |
| MAE | 7.250 tr | **7.438 tr** (~7,44 tỷ) |
| RMSE | 20.225 tr | **20.314 tr** (~20,3 tỷ) |
| MAPE | 55.28% | **56.77%** |
| R² trên giá gốc | – | **0.4799** |

**Đọc kết quả:** R² test trên log ≈ 0.71 (ổn định, không overfit), nhưng **MAPE rất cao (~57%)** và R² trên giá gốc thấp (0.48) — **kém nhất trong 3 loại**. Lý do: giá đất phụ thuộc cực mạnh vào vị trí/pháp lý/quy hoạch — những yếu tố mô hình tuyến tính + dữ liệu tin rao khó nắm bắt; biên độ giá đất cũng rộng hơn nhà/căn hộ rất nhiều.

---

## 8. Tóm tắt một câu
> **Giai đoạn 3C lọc 27.046 tin đất xuống 23.074 (loại 3.972 outlier — nhiều nhất, vì đất bẩn nhất với giá/m² và diện tích lệch cực đoan), rồi huấn luyện RidgeCV trên log giá — R²≈0.71 (log) nhưng MAPE≈57%, cho thấy giá đất khó dự đoán nhất trong 3 loại.**

---

## PHỤ LỤC — So sánh nhanh 3 loại (Giai đoạn 3)

| Tiêu chí | Căn hộ (3A) | Nhà riêng (3B) | Đất (3C) |
|---|---:|---:|---:|
| Dòng vào → sạch | 6.679 → 6.324 | 7.506 → 6.858 | 27.046 → 23.074 |
| Dòng bị loại | 355 | 648 | 3.972 |
| Train / Test | 5.059 / 1.265 | 5.486 / 1.372 | 18.459 / 4.615 |
| R² test (log) | 0.7067 | **0.7864** | 0.7118 |
| R² test (giá gốc) | 0.6940 | 0.6350 | 0.4799 |
| MAPE test | **28.53%** | 29.27% | 56.77% |
| Alpha (RidgeCV) | 0.01 | (RidgeCV chọn) | 0.1 |

**Nhận xét chung:** nhà riêng dự đoán tốt nhất (nhiều đặc trưng cấu trúc), đất khó nhất (biến động vị trí/pháp lý lớn). Cả 3 đều **không overfit** (train ≈ test). Hướng cải tiến: chuẩn hóa tên dự án từ text, thử mô hình phi tuyến (Random Forest, XGBoost).
