# BÁO CÁO GIAI ĐOẠN 2 — CHUẨN HÓA VỊ TRÍ (LOCATION) & TÁCH 3 LOẠI BĐS

> Tài liệu này giải thích **script `giai_doan_2_location_normalize_improved.py` làm gì**, viết đơn giản để người đọc báo cáo dễ hiểu. Các cột/tên tiếng Anh được chú thích nghĩa tiếng Việt trong ngoặc đơn.
>
> *(Lưu ý: dự án có 2 file — bản `_improved.py` là bản hiện hành đang được dùng; bản `giai_doan_2_location_normalize.py` là bản cũ.)*

---

## 1. Bối cảnh & lý do cần Giai đoạn 2

Năm 2024–2025, TP.HCM **sáp nhập và đổi tên phường/xã** theo **Nghị quyết 1685/NQ-UBTVQH15**. Vì vậy trong dữ liệu, cùng một nơi có thể ghi bằng **tên cũ** hoặc **tên mới**, gây ra việc địa chỉ không đồng nhất.

Giai đoạn 2 giải quyết việc này: **đưa tên phường về một bộ tên chuẩn mới nhất**, rồi **tách dữ liệu thành 3 file riêng** cho 3 loại BĐS để giai đoạn sau xử lý từng loại.

- **Đầu vào:**
  - `data/interim/data_common_cleaned.csv` — kết quả sạch chung từ Giai đoạn 1.
  - `mapping/chuan_hoa_phuong_xa_thay_the.md` — bảng tra cứu **tên cũ → tên mới** (theo từng quận/huyện) và danh mục **168 phường/xã chuẩn**.
  - `src/ward_mapping_nq1685.py` — module tra cứu đầy đủ theo Nghị quyết (nếu có thì ưu tiên dùng).
- **Đầu ra chính:**
  - `data/interim/data_location_normalized.csv` — toàn bộ dữ liệu đã chuẩn hóa vị trí.
  - `house_location_normalized.csv`, `apartment_location_normalized.csv`, `land_location_normalized.csv` — 3 file tách riêng theo loại.
  - `location_needs_review.csv` — các dòng cần xem lại (chưa khớp chuẩn).
  - `location_non_standard_ward.csv` — các dòng có tên phường không nằm trong danh mục chuẩn.
  - `reports/giai_doan_2_report.txt` — nhật ký xử lý.

---

## 2. Các bước xử lý trong code (giải thích đơn giản)

### Bước 2.0 — Đọc dữ liệu & chuẩn hóa chữ
- Đọc file sạch chung từ Giai đoạn 1.
- Chuẩn hóa lại các cột chữ (Title-tiêu đề, Description-mô tả, Location-vị trí...): gom khoảng trắng, chuẩn hóa Unicode (để các ký tự tiếng Việt giống nhau được lưu giống nhau).
- Đảm bảo chỉ còn **3 loại**: Đất, Căn hộ chung cư, Nhà riêng.
- Đảm bảo có sẵn các cột phụ trợ từ Giai đoạn 1 (price_per_m2_audit, log_price, log_area); nếu thiếu thì tạo lại.

### Bước 2.1 — Nạp danh mục chuẩn & bảng mapping
- Đọc file `.md` để lấy:
  - **Bảng thay thế:** với mỗi quận/huyện, ánh xạ **tên phường cũ → tên phường mới** (ví dụ: *Phường Tân Phú → Phường Tân Mỹ*).
  - **Danh mục chuẩn:** danh sách các phường/xã hợp lệ hiện nay (HCM_CURRENT_WARDS).
- Nếu có module `ward_mapping_nq1685` thì ưu tiên dùng vì nó tra cứu đầy đủ hơn.

### Bước 2.2 — Tách (parse) chuỗi Location
Cột **Location (vị trí)** vốn là một chuỗi dài, ví dụ: *"đường Hiệp Bình, Phường Hiệp Bình Chánh, Quận Thủ Đức, TP. Hồ Chí Minh"*. Code tách chuỗi này ra:
- **ward_raw** (tên phường/xã thô) — phần bắt đầu bằng "Phường / Xã / Thị trấn / Đặc khu".
- **district_raw** (tên quận/huyện thô) — phần bắt đầu bằng "Quận / Huyện / TP.".
- Bỏ qua phần "TP. Hồ Chí Minh" (cấp tỉnh, không cần).
- Đánh dấu cờ **is_new** (địa giới mới): True nếu địa chỉ có ký hiệu "(Mới)".

### Bước 2.3 — Chuẩn hóa tên phường (resolve ward) — bước cốt lõi
Với mỗi dòng, code quyết định **tên phường chuẩn cuối cùng** theo các tình huống:

| Tình huống | Cách xử lý |
|---|---|
| Không có tên phường | Đánh dấu **cần xem lại** (needs_review) |
| Địa chỉ là **địa giới mới** (có "(Mới)") | Nếu tên đã nằm trong danh mục chuẩn → giữ; nếu không → đánh dấu cần xem lại |
| Địa giới **cũ + có quận/huyện** | Tra theo module NQ1685 hoặc bảng mapping để **đổi tên cũ → tên mới**; nếu vẫn không khớp chuẩn → cần xem lại |
| Không có quận/huyện | Nếu tên phường tình cờ đã chuẩn → giữ; nếu không → cần xem lại |

Kết quả tạo ra 3 cột:
- **ward** — tên phường đã chuẩn hóa.
- **needs_review** — True/False (có cần con người xem lại không).
- **_resolve_path** — ghi lại "đi theo đường nào" để chuẩn hóa (phục vụ kiểm tra).

### Bước 2.4 — Lưu file cần xem lại & tách dòng lỗi
- Lưu các dòng **needs_review = True** ra `location_needs_review.csv`.
- Lưu các dòng có phường **không thuộc danh mục chuẩn** ra `location_non_standard_ward.csv`.
- **Loại các dòng needs_review** khỏi file chính (để dữ liệu chính sạch hơn).

### Bước 2.5 — Gom các phường hiếm thành "Other"
- Những phường có **dưới 10 dòng** (quá ít, dễ gây nhiễu cho mô hình) được gom chung thành nhãn **"Other" (khác)**.
- Giữ lại cột **ward_original** để vẫn biết tên gốc trước khi gom.

### Bước 2.6 — Lưu file vị trí chung
- Lưu toàn bộ dữ liệu đã chuẩn hóa vị trí ra `data_location_normalized.csv`.

### Bước 2.7 — Tách 3 loại BĐS & chọn cột phù hợp
Tách dữ liệu thành 3 file, **mỗi loại giữ những cột (feature/đặc trưng) phù hợp với nó**:

- **Nhà riêng (house):** giữ thêm các cột về cấu trúc nhà — Width (chiều ngang), Length (chiều dài), Bedrooms (số phòng ngủ), Bathrooms (số WC), Floors (số tầng), Position (thế đất), Direction (hướng), Alley Width (rộng hẻm), Road Type (loại đường).
- **Căn hộ chung cư (apartment):** chỉ giữ Bedrooms, Bathrooms, Position, Direction. *(Bỏ Width/Length/Floors vì với căn hộ trong dữ liệu cào, các cột này thường không đáng tin.)*
- **Đất (land):** giữ Width, Length, Position, Direction, Alley Width, Road Type. *(Bỏ Bedrooms/Bathrooms/Floors vì đất không có các thông tin này.)*

Tất cả 3 loại đều giữ chung nhóm cột nền: định danh, vị trí (ward, Location, tọa độ), giá (Price, log_price), diện tích (Area, log_area) và các cờ kiểm tra từ Giai đoạn 1.

---

## 2B. SỐ LIỆU THỰC TẾ SAU KHI CHẠY (đã kiểm chứng)

> Lấy từ lần chạy thực tế (`reports/giai_doan_2_report.txt`), tái lập đúng dữ liệu trong `data/interim/`.

### 2B.1. Quy mô tổng thể
- **Đầu vào:** 43.081 dòng × 27 cột (từ Giai đoạn 1).
- **Đầu ra file chính:** 41.231 dòng (loại **1.850 dòng** cần xem lại ≈ 4.29%).

### 2B.2. Bảng tra cứu (mapping) đã nạp
| Thông số | Giá trị |
|---|---:|
| Số quận/huyện có luật đổi tên | 11 |
| Tổng số luật "tên cũ → tên mới" | 50 |
| Số phường/xã chuẩn (danh mục mới) | 168 |
| Có module `ward_mapping_nq1685` | Có (được ưu tiên dùng) |

### 2B.3. Kết quả tách chuỗi Location (Bước 2.2)
- Địa giới mới (có "(Mới)"): **20.091** dòng (46.6%)
- Địa giới cũ: **22.990** dòng (53.4%)
- Tách được tên phường (ward_raw): 41.795 | tên quận (district_raw): 22.220 | **không có phường: 1.286**

### 2B.4. Cách mỗi dòng được chuẩn hóa (resolve path)
Đây là phần cho biết **mỗi tin được "dịch" địa chỉ bằng con đường nào**:

| Con đường xử lý | Số dòng | Nghĩa đơn giản |
|---|---:|---|
| `is_new_in_standard` | 20.064 | Địa giới mới, tên đã đúng chuẩn → giữ |
| `nq1685_exact` | 12.115 | Tra module NQ1685, khớp **chính xác** |
| `kept_no_rule_in_standard` | 3.357 | Không cần đổi, tên vốn đã chuẩn |
| `nq1685_partial` | 2.874 | Tra NQ1685, khớp **một phần** |
| `no_ward` | 1.286 | Không có phường → cần xem lại |
| `kept_no_district_rule_in_standard` | 1.078 | Không có luật quận nhưng phường đã chuẩn |
| `legacy_mapped` | 973 | Đổi tên cũ → mới theo bảng mapping |
| `no_district_but_in_standard` | 770 | Không có quận nhưng phường chuẩn |
| `kept_no_district_rule_not_in_standard` | 473 | Không chuẩn → cần xem lại |
| `kept_no_rule_not_in_standard` | 64 | Không chuẩn → cần xem lại |
| `is_new_not_in_standard` | 27 | Mới nhưng không có trong chuẩn → xem lại |

→ Kết quả: **41.231 dòng (95.71%) chuẩn hóa được**, **1.850 dòng (4.29%) cần xem lại** (đã tách ra file riêng và loại khỏi file chính).

### 2B.5. Gom phường hiếm thành "Other" (Bước 2.5)
- Số phường khác nhau trước khi gom: **166**
- Phường có < 10 dòng: **3 phường** (tổng 14 dòng) → gom thành "Other"
- Số phường sau khi gom: **164** | số dòng "Other": 14

### 2B.6. Kết quả tách 3 loại & số cột giữ lại (Bước 2.7)
Mỗi loại giữ bộ cột (feature) khác nhau tùy đặc thù:

| Loại BĐS | Số dòng | Số cột | Khác biệt cột |
|---|---:|---:|---|
| Đất (land) | 27.046 | 28 | + Width, Length, Position, Direction, Alley Width, Road Type |
| Nhà riêng (house) | 7.506 | **31** | giữ nhiều nhất: thêm Bedrooms, Bathrooms, Floors so với đất |
| Căn hộ (apartment) | 6.679 | **26** | giữ ít nhất: chỉ Bedrooms, Bathrooms, Position, Direction |

*(Tất cả đều có chung ~22 cột nền: định danh, vị trí, giá, diện tích, các cờ kiểm tra.)*

### 2B.7. Bảng tổng hợp PHƯƠNG PHÁP áp dụng trong Giai đoạn 2

| Phương pháp | Áp dụng ở đâu | Mục đích |
|---|---|---|
| Chuẩn hóa Unicode (NFC) + khoảng trắng | Bước 2.0 | Đồng nhất ký tự tiếng Việt |
| Tách chuỗi bằng biểu thức chính quy (regex) | Bước 2.2 | Lấy phường/quận từ Location |
| Tra cứu theo bảng mapping (tên cũ → mới) | Bước 2.1, 2.3 | Áp dụng Nghị quyết 1685 |
| So khớp bằng "key" không phân biệt hoa/thường | Bước 2.3 | Khớp tên dù viết khác nhau |
| Logic ưu tiên nhiều nhánh (module → bảng → giữ nguyên) | Bước 2.3 | Tăng tỷ lệ chuẩn hóa đúng |
| Đánh cờ & tách riêng dòng nghi ngờ (needs_review) | Bước 2.4 | Không xóa ẩu, để rà soát |
| Gom nhóm hiếm thành "Other" (ngưỡng < 10) | Bước 2.5 | Giảm nhiễu, tránh phân mảnh cho mô hình |
| Chọn lọc đặc trưng theo loại (feature selection) | Bước 2.7 | Mỗi loại giữ cột phù hợp |

---

## 3. Kết quả & tổng kết

Cuối script in ra phần **tổng kết**:
- Số dòng đầu vào và số dòng sau khi chuẩn hóa.
- Số dòng bị loại vì cần xem lại (needs_review).
- Số phường (ward) khác nhau sau khi gom "Other".
- **Phân bố 3 loại BĐS** sau chuẩn hóa.
- **Top 20 phường có nhiều tin nhất**.

---

## 4. Tóm tắt một câu

> **Giai đoạn 2 lấy dữ liệu sạch chung, "dịch" tên phường/xã cũ sang tên mới theo Nghị quyết 1685, gom các phường quá hiếm thành "Other", loại các dòng địa chỉ không chuẩn, rồi tách dữ liệu thành 3 file riêng (Nhà riêng, Căn hộ, Đất) với bộ cột phù hợp từng loại — sẵn sàng cho Giai đoạn 3 làm sạch sâu và huấn luyện mô hình.**
