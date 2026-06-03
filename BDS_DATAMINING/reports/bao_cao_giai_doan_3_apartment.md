# BÁO CÁO GIAI ĐOẠN 3A — LÀM SẠCH CĂN HỘ & HUẤN LUYỆN MÔ HÌNH RIDGE

> Giải thích script `giai_doan_3_apartment_clean_train_ridge_terminal.py`. Cột tiếng Anh có chú thích tiếng Việt trong ngoặc. Số liệu lấy từ lần chạy thực tế.

---

## 1. Mục tiêu & đầu vào/đầu ra
Giai đoạn 3 **làm sạch sâu riêng cho từng loại** rồi **huấn luyện mô hình dự đoán giá**. File này lo phần **Căn hộ chung cư (apartment)**.

- **Đầu vào:** `data/interim/apartment_location_normalized.csv` — **6.679 dòng × 26 cột** (từ Giai đoạn 2).
- **Đầu ra:**
  - `data/processed/apartment_cleaned_stage3.csv` — dữ liệu căn hộ sạch.
  - `apartment_train_80.csv` / `apartment_test_20.csv` — tập huấn luyện / kiểm tra.
  - `apartment_ridge_test_predictions.csv` — dự đoán trên tập test (kèm sai số từng dòng).
  - `reports/giai_doan_3_apartment_cleaning_ridge_report.md` — report kỹ thuật (script tự sinh).

---

## 2. Nguyên tắc làm sạch quan trọng (chống rò rỉ — leakage)
- **Không dùng giá/m² (`price_per_m2`) làm đầu vào (feature)** vì nó tính trực tiếp từ Price → sẽ làm "lộ" đáp án. Chỉ dùng nó để **soi outlier (giá trị bất thường)**.
- **Không đưa nguyên văn Title (tiêu đề) / Description (mô tả)** vào mô hình vì text thường chứa giá. Thay vào đó **trích cờ nhị phân (binary flag)** bằng cách dò từ khóa không dấu: `has_penthouse`, `has_duplex`, `has_studio`, `has_officetel`, `has_noi_that` (nội thất), `has_so_hong` (sổ hồng), `has_view`, `has_vinhomes`, `has_masteri_lumiere`, `has_ecopark_celesta`...

---

## 3. Phương pháp xử lý OUTLIER (điểm nhấn)

> **Cách tiếp cận ở đây là "ngưỡng cố định theo miền hợp lý" (rule-based domain thresholds), KHÔNG dùng công thức IQR/tứ phân vị tự động.**

- Script **vẫn tính tứ phân vị / bách phân vị** (1%, 25%, 50% = trung vị, 75%, 95%, 99%) trong bảng thống kê mô tả — nhưng để **quan sát phân bố và chọn ngưỡng**, chứ không cắt tự động theo `Q1 − 1.5·IQR`.
- Lý do chọn ngưỡng cố định: giá BĐS lệch phải rất mạnh (vài tin "khủng" kéo trung bình lên), nếu cắt máy móc theo IQR sẽ loại nhầm; ngưỡng theo kiến thức thị trường TP.HCM cho kết quả ổn định và dễ giải thích hơn.

**Các ngưỡng outlier áp dụng cho căn hộ:**

| Cột | Khoảng giữ lại | Ý nghĩa |
|---|---|---|
| Area (diện tích) | 25–250 m² | Căn hộ thường không quá nhỏ/quá lớn; >250 thường là penthouse/shophouse gây lệch |
| price_per_m2 (giá/m²) | 20–250 triệu/m² | Loại giá/m² phi lý |
| Price (tổng giá) | 500–60.000 triệu | ~0,5 tỷ đến 60 tỷ |
| Bedrooms (số phòng ngủ) | 1–5 | Ngoài khoảng là lỗi nhập |
| Bathrooms (số WC) | 1–5 | Ngoài khoảng là lỗi nhập |

---

## 4. Các luật làm sạch (rule) & số dòng loại

| Rule | Số dòng khớp | Nội dung |
|---|---:|---|
| R1 không đúng loại căn hộ | 0 | Chỉ giữ "Căn hộ chung cư" |
| R2 thiếu/≤0 Price hoặc Area | 0 | Bỏ dòng thiếu biến cốt lõi |
| R3 trùng Listing ID | 0 | Trùng mã tin |
| R4 trùng nội dung | 0 | Trùng Title+Price+Area+Location |
| R5 cờ nghi sai loại | 9 | Dòng bị flag ở Giai đoạn 1 |
| R6 text nghiêng về nhà/đất/khách sạn | 16 | Không có dấu hiệu căn hộ |
| R7 Area ngoài 25–250 | 111 | Outlier diện tích |
| R8 giá/m² ngoài 20–250 | 207 | Outlier giá/m² |
| R9 tổng giá ngoài 500–60.000 | 17 | Outlier tổng giá |
| R10 Bedrooms ngoài 1–5 | 43 | Số phòng ngủ vô lý |
| R11 Bathrooms ngoài 1–5 | 16 | Số WC vô lý |

- Các luật **chồng lặp** nhau (1 dòng có thể dính nhiều luật), nên **tổng loại thực tế = 355 dòng**.
- **Dữ liệu căn hộ sạch còn lại: 6.324 dòng.**

**Hiệu quả làm sạch** (so sánh trước/sau): độ lệch chuẩn (std) của Price giảm mạnh từ **7.570 → 4.627**, Area từ **156 → 31** — phân bố gọn hơn hẳn, ít đuôi cực đoan.

---

## 5. Xử lý thiếu dữ liệu & chọn feature
- Tạo **cờ "thiếu"** cho các cột hay rỗng: `bedrooms_missing`, `bathrooms_missing`, `position_missing`, `direction_missing` (để mô hình biết "chỗ này vốn trống").
- Điền khuyết: cột số điền bằng **trung vị (median)**, cột chữ điền bằng **giá trị hay gặp nhất (most_frequent)**.
- Bỏ qua Latitude/Longitude (tọa độ) vì thiếu gần hết.

**Feature đưa vào mô hình:**
- **Số (20 cột):** Area, log_area, Bedrooms, Bathrooms + 4 cờ "thiếu" + 12 cờ text.
- **Phân loại (3 cột):** ward (phường), Position (thế đất), Direction (hướng).

---

## 6. Phương pháp mô hình hóa
- **Chia 80/20:** train 5.059 dòng, test 1.265 dòng (`random_state=42` để tái lập).
- **Tiền xử lý (Pipeline):** cột số → điền trung vị → **chuẩn hóa StandardScaler**; cột chữ → **mã hóa OneHotEncoder** (gộp nhóm hiếm `min_frequency=10`).
- **Mô hình: RidgeCV** (hồi quy tuyến tính có phạt L2), tự chọn `alpha` tốt nhất qua **cross-validation 5 fold**. Alpha chọn được: **0.01**.
- **Target (biến mục tiêu): `log_price = log1p(Price)`** — học trên log để giảm lệch; khi đánh giá đổi ngược về triệu đồng bằng `expm1`.

---

## 7. Kết quả mô hình

| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.7070 | **0.7067** |
| MAE (sai số tuyệt đối TB) | 1.493 tr | **1.550 tr** (~1,55 tỷ) |
| RMSE | 2.664 tr | **2.695 tr** (~2,70 tỷ) |
| MAPE (sai số % TB) | 29.20% | **28.53%** |
| R² trên giá gốc | – | **0.6940** |

**Đọc kết quả:** R² test ≈ 0.71 (log) / 0.69 (giá) — mô hình giải thích được ~70% biến động giá. Train ≈ Test → **không overfit**. MAPE ~28% là mức khá cho dữ liệu tin rao (thiếu tầng, block, tên dự án chuẩn, tình trạng bàn giao...).

**Yếu tố ảnh hưởng mạnh nhất:** chủ yếu là **ward (vị trí phường)** — ví dụ Phường Sài Gòn, Tân Định làm tăng giá; một số xã ngoại thành làm giảm — đúng quy luật "vị trí quyết định giá".

---

## 8. Tóm tắt một câu
> **Giai đoạn 3A lọc 6.679 căn hộ xuống còn 6.324 (loại 355 outlier theo ngưỡng thị trường), trích cờ text chống lộ giá, rồi huấn luyện RidgeCV trên log giá — đạt R²≈0.71, MAPE≈28.5% trên tập test, với vị trí (ward) là yếu tố quyết định giá nhất.**
