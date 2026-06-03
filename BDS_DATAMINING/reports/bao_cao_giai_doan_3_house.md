# BÁO CÁO GIAI ĐOẠN 3B — LÀM SẠCH NHÀ RIÊNG & HUẤN LUYỆN MÔ HÌNH RIDGE

> Giải thích script `giai_doan_3_house_clean_train_ridge.py`. Cột tiếng Anh có chú thích tiếng Việt trong ngoặc. Số liệu lấy từ lần chạy thực tế.

---

## 1. Mục tiêu & đầu vào/đầu ra
File này làm sạch sâu và huấn luyện mô hình cho **Nhà riêng (house)**.

- **Đầu vào:** `data/interim/house_location_normalized.csv` — **7.506 dòng × 31 cột** (nhiều cột nhất trong 3 loại, vì nhà có nhiều thông tin cấu trúc).
- **Đầu ra:** `house_cleaned_stage3.csv`, `house_train_80.csv`, `house_test_20.csv`, `house_ridge_test_predictions.csv`, và report kỹ thuật `giai_doan_3_house_cleaning_ridge_report.md`.

---

## 2. Nguyên tắc làm sạch (chống rò rỉ — leakage)
- **Không dùng giá/m²** làm feature (chỉ để soi outlier).
- **Không đưa nguyên văn** Title/Description vào mô hình; chỉ trích **cờ nhị phân**: `has_mat_tien` (mặt tiền), `has_hem_xe_hoi` (hẻm xe hơi), `has_kinh_doanh` (kinh doanh), `has_so_hong` (sổ hồng), `has_noi_that` (nội thất), `has_san_thuong` (sân thượng), `has_biet_thu` (biệt thự), `has_shophouse`.
- **Thận trọng với cờ nghi sai loại:** nhà riêng dễ bị flag nhầm (text hay có "PN/WC"), nên **không xóa hết** flag — chỉ loại khi text nghiêng hẳn sang đất/căn hộ.

---

## 3. Phương pháp xử lý OUTLIER (điểm nhấn)

> Dùng **ngưỡng cố định theo miền hợp lý của nhà phố TP.HCM**, KHÔNG cắt tự động theo IQR/tứ phân vị.

Tứ phân vị/bách phân vị (25%, 50%, 75%, 95%, 99%) vẫn được tính để **quan sát và chọn ngưỡng**. Đặc biệt dữ liệu nhà có giá trị lỗi rất nặng (ví dụ Floors-số tầng có cả `−2` và `999999`, Width-chiều ngang tới `50000`), nên các luật khoảng hợp lý là cần thiết.

**Các ngưỡng outlier áp dụng cho nhà riêng:**

| Cột | Khoảng giữ lại |
|---|---|
| Area (diện tích) | 15–800 m² |
| price_per_m2 (giá/m²) | 15–800 triệu/m² |
| Price (tổng giá) | 500–300.000 triệu (0,5–300 tỷ) |
| Width (chiều ngang) | 2–40 m |
| Length (chiều dài) | 3–100 m |
| Bedrooms (số phòng ngủ) | 1–20 |
| Bathrooms (số WC) | 1–20 |
| Floors (số tầng) | trong khoảng hợp lý |
| Alley Width (rộng hẻm) | trong khoảng hợp lý |

---

## 4. Các luật làm sạch (rule) & số dòng loại

| Rule | Số dòng khớp | Nội dung |
|---|---:|---|
| R1–R4 (loại sai/thiếu/trùng) | 0 | Đã sạch từ giai đoạn trước |
| R5 text nghiêng về đất/căn hộ | 79 | Không có dấu hiệu nhà riêng |
| R6 Area ngoài 15–800 | 230 | Outlier diện tích |
| R7 giá/m² ngoài 15–800 | 318 | Outlier giá/m² |
| R8 tổng giá ngoài 500–300.000 | 32 | Outlier tổng giá |
| R9 Width ngoài 2–40 | 49 | Chiều ngang vô lý |
| R10 Length ngoài 3–100 | 19 | Chiều dài vô lý |
| R11 Bedrooms ngoài 1–20 | 61 | Phòng ngủ vô lý |
| R12 Bathrooms ngoài 1–20 | 12 | WC vô lý |
| R13 Floors vô lý | 56 | Số tầng vô lý |
| R14 Alley Width vô lý | 12 | Rộng hẻm vô lý |

- Luật chồng lặp → **tổng loại thực tế = 648 dòng**.
- **Dữ liệu nhà riêng sạch còn lại: 6.858 dòng.**

**Hiệu quả:** std của Price giảm "kinh khủng" từ **245.588 → 16.369** (do bỏ vài tin giá 16 tỷ tỷ lỗi), Area từ **2.167 → 101**, Floors về khoảng 1–10 hợp lý.

---

## 5. Xử lý thiếu & chọn feature
- Tạo cờ "thiếu" cho hàng loạt cột hay rỗng: `width_missing`, `length_missing`, `bedrooms_missing`, `bathrooms_missing`, `floors_missing`, `alley_width_missing`, `position_missing`, `direction_missing`, `road_type_missing`.
- Điền khuyết: số → **trung vị (median)**, chữ → **hay gặp nhất (most_frequent)**.

**Feature đưa vào mô hình:**
- **Số (25 cột):** Area, log_area, Width, Length, Bedrooms, Bathrooms, Floors, Alley Width + 9 cờ "thiếu" + 8 cờ text.
- **Phân loại (4 cột):** ward (phường), Position (thế đất), Direction (hướng), Road Type (loại đường).

---

## 6. Phương pháp mô hình hóa
- **Chia 80/20:** train 5.486 / test 1.372 (`random_state=42`).
- **Pipeline:** số → điền trung vị → StandardScaler; chữ → OneHotEncoder (`min_frequency=10`).
- **RidgeCV** chọn alpha qua cross-validation 5 fold.
- **Target: `log_price`**, đánh giá đổi ngược bằng `expm1`.

---

## 7. Kết quả mô hình

| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.8048 | **0.7864** |
| MAE | 3.695 tr | **4.038 tr** (~4,04 tỷ) |
| RMSE | 9.424 tr | **9.425 tr** (~9,43 tỷ) |
| MAPE | 27.82% | **29.27%** |
| R² trên giá gốc | – | **0.6350** |

**Đọc kết quả:** R² test trên log đạt **0.79** — **cao nhất trong 3 loại** (nhà riêng có nhiều đặc trưng cấu trúc hơn nên mô hình học tốt hơn). R² trên giá gốc thấp hơn (0.635) do vài căn giá rất cao kéo sai số tuyệt đối lên. Train ≈ Test → ổn định, không overfit.

---

## 8. Tóm tắt một câu
> **Giai đoạn 3B lọc 7.506 tin nhà xuống 6.858 (loại 648 outlier, gồm cả giá trị lỗi cực đoan như số tầng 999999), trích cờ text, rồi huấn luyện RidgeCV trên log giá — đạt R²≈0.79 (cao nhất 3 loại), MAPE≈29.3% trên test.**
