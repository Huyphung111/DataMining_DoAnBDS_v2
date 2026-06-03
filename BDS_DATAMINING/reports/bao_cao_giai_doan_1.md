# BÁO CÁO GIAI ĐOẠN 1 — TIỀN XỬ LÝ & LÀM SẠCH CHUNG DỮ LIỆU BĐS

> Tài liệu này giải thích **dữ liệu gốc (raw)** và **những gì script `giai_doan_1_common_cleaning_improved.py` làm**, viết đơn giản để người đọc báo cáo dễ hiểu. Các cột tên tiếng Anh được chú thích nghĩa tiếng Việt trong ngoặc đơn.

---

## 1. Dữ liệu gốc (raw data)

- **File:** `data/raw/data_public.csv` — đây là dữ liệu thô được cào (crawl) về từ web rao bán bất động sản, **chưa được làm sạch**.
- **Quy mô:** khoảng **51.750 dòng** (mỗi dòng là 1 tin rao bán) và **28 cột**.
- **Khu vực:** các tin BĐS ở **TP. Hồ Chí Minh**.

### Danh sách 28 cột và ý nghĩa

| Cột (tiếng Anh) | Ý nghĩa (tiếng Việt) |
|---|---|
| Title | Tiêu đề tin rao |
| Price | Giá rao bán (đơn vị: triệu đồng) |
| Area | Diện tích (m²) |
| Location | Vị trí / địa chỉ (phường, quận, thành phố) |
| Listing ID | Mã định danh của tin rao |
| Last Updated | Thời gian cập nhật (dạng chữ, ví dụ "2 giờ trước") |
| Property Type | Loại bất động sản (Nhà riêng, Đất, Căn hộ chung cư...) |
| Width | Chiều ngang (m) |
| Length | Chiều dài (m) |
| Bedrooms | Số phòng ngủ |
| Bathrooms | Số phòng tắm / nhà vệ sinh |
| Floors | Số tầng |
| Position | Vị trí thế đất (mặt tiền, trong hẻm...) |
| Direction | Hướng nhà (Bắc, Nam, Đông Bắc...) |
| Alley Width | Độ rộng hẻm (m) |
| Road Type | Loại đường |
| Description | Mô tả chi tiết tin rao |
| Latitude | Vĩ độ (tọa độ địa lý) |
| Longitude | Kinh độ (tọa độ địa lý) |
| VIP Account | Tài khoản VIP hay không |
| Avatar | Ảnh đại diện người đăng |
| Agent Role | Vai trò người đăng (môi giới...) |
| Agent Name | Tên người đăng / môi giới |
| Agent Listing Count | Số tin người đó đang đăng |
| Province | Tỉnh / thành phố |
| Property Type Slug | Mã loại BĐS dạng không dấu (ví dụ `nha-mat-pho-mat-tien`) |
| Scraped At | Thời điểm cào dữ liệu |
| Last Updated Date | Ngày cập nhật (dạng ngày/tháng/năm) |

### Các vấn đề thường gặp trong dữ liệu gốc
- Có nhiều **loại BĐS khác nhau**, nhưng dự án chỉ tập trung 3 loại chính.
- Có **tin trùng lặp** (cùng một tin đăng nhiều lần).
- Có dòng **thiếu giá / thiếu diện tích** hoặc giá trị vô lý.
- Một số tin **căn hộ bị sai đơn vị giá** (ghi nhầm gấp 1000 lần).
- Một số tin bị **lỗi khi cào địa chỉ** (Location bị tách quá nhiều phần).
- Tọa độ (Latitude/Longitude) đôi khi sai, nằm ngoài phạm vi TP.HCM.

---

## 2. Mục tiêu của Giai đoạn 1

Giai đoạn 1 **chỉ làm sạch những lỗi chung** cho cả 3 loại BĐS mục tiêu:
- **Đất**
- **Căn hộ chung cư**
- **Nhà riêng**

Giai đoạn này **chưa làm sạch sâu theo từng loại** (việc đó để dành cho giai đoạn sau). Mục đích là tạo ra một bộ dữ liệu "sạch chung" làm nền cho các bước tiếp theo.

- **Đầu vào:** `data/raw/data_public.csv`
- **Đầu ra:**
  - `data/interim/data_common_cleaned.csv` — dữ liệu đã làm sạch chung.
  - `data/interim/data_common_cleaned_suspect_type.csv` — các dòng nghi ngờ bị gán sai loại.
  - `reports/giai_doan_1_report.txt` — nhật ký xử lý.
  - `reports/eda_distributions.png` — biểu đồ thống kê.

---

## 3. Các bước xử lý trong code (giải thích đơn giản)

### Bước 1.1 — Đọc dữ liệu & chuẩn hóa kiểu cơ bản
- Đọc file CSV gốc.
- Ép các cột số (Price-giá, Area-diện tích, Width-chiều ngang, Bedrooms-số phòng ngủ...) về **đúng kiểu số**; giá trị nào không phải số thì để trống.
- Với các cột chữ (Title-tiêu đề, Description-mô tả, Location-vị trí...) thì **dọn khoảng trắng thừa**.

### Bước 1.2 — EDA cơ bản (khám phá dữ liệu)
- Đếm xem mỗi loại BĐS (Property Type) có bao nhiêu tin.
- Thống kê nhanh giá (Price) và diện tích (Area): nhỏ nhất, trung vị, trung bình, lớn nhất.
- Liệt kê các cột bị **thiếu dữ liệu (missing values)**.
- Vẽ **biểu đồ phân bố** giá và diện tích lưu thành ảnh PNG.

### Bước 1.3 — Lọc 3 loại BĐS chính
- Chỉ giữ lại 3 loại: **Đất, Căn hộ chung cư, Nhà riêng**.
- Các loại khác bị loại bỏ và ghi lại số lượng.

### Bước 1.4 — Loại tin trùng lặp (duplicate)
- Bỏ tin trùng theo **Listing ID** (mã tin).
- Bỏ tin trùng theo **nội dung** (cùng Title-tiêu đề + Price-giá + Area-diện tích + Location-vị trí).

### Bước 1.5 — Loại lỗi cào dữ liệu & dữ liệu mục tiêu rỗng
- Bỏ dòng có **Location (vị trí) bị lỗi cào** (tách ra hơn 8 phần — bất thường).
- Bỏ dòng có **Price (giá) hoặc Area (diện tích) bị trống hoặc ≤ 0**.
- Bỏ dòng có giá trị **cực kỳ vô lý** (giá hoặc diện tích lớn hơn 1 tỷ — chắc chắn sai).

### Bước 1.6 — Bỏ các cột không cần dùng chung
- Bỏ các cột không phục vụ phân tích: Avatar (ảnh), VIP Account, Agent Role/Name (thông tin môi giới), Scraped At (thời điểm cào), Province (tỉnh)...
- **Vẫn giữ lại** Title (tiêu đề), Description (mô tả), Property Type Slug (mã loại) để dùng cho các giai đoạn sau.

### Bước 1.7 — Sửa lỗi đơn vị giá của Căn hộ
Đây là bước quan trọng. Một số tin căn hộ ghi giá sai đơn vị (gấp 1000 lần).
- Tính **đơn giá = Price / Area** (giá mỗi m²).
- Chia thành 3 nhóm:
  - **Nhóm A (hợp lý):** đơn giá 10–300 triệu/m² → giữ nguyên.
  - **Nhóm B (nghi sai):** đơn giá > 1000 triệu/m² → thử **chia giá cho 1000**, nếu sau khi chia về mức hợp lý thì **sửa lại**, không thì **bỏ**.
  - **Nhóm C (vùng xám):** còn lại → thử chia 1000, cứu được thì sửa, không thì bỏ.
- Sau xử lý có kiểm tra lại (verify) để chắc chắn đơn giá căn hộ đã hợp lý.

### Bước 1.8 — Tạo cột phụ trợ cho mô hình sau này
Tạo thêm 3 cột:
- **price_per_m2_audit** (giá trên mỗi m² – dùng để kiểm tra outlier, **không dùng để huấn luyện mô hình** vì sẽ làm lộ giá).
- **log_price** (logarit của giá – giúp mô hình ổn định hơn).
- **log_area** (logarit của diện tích).

### Bước 1.9 — Xử lý tọa độ sai cực đoan
- **Latitude (vĩ độ)** phải nằm trong khoảng 10–12; ngoài khoảng đó → đổi thành trống (NaN).
- **Longitude (kinh độ)** phải nằm trong khoảng 106–108; ngoài khoảng đó → đổi thành trống.
- (Đây là phạm vi tọa độ hợp lý của khu vực TP.HCM.)

### Bước 1.10 — Gắn cờ nghi ngờ sai loại (flag, không xóa)
- Ghép Title + Description + Property Type Slug thành một đoạn text để **dò từ khóa**.
- Dò các từ khóa đặc trưng của đất, căn hộ, nhà (bỏ dấu tiếng Việt để dễ so khớp).
- Nếu loại đã gán **không khớp** với nội dung text (ví dụ ghi "Nhà riêng" nhưng nội dung toàn nói về "đất nền") thì **đánh dấu nghi ngờ** (`flag_suspect_type`).
- **Chỉ đánh dấu, không sửa, không xóa** — để giai đoạn sau xem xét kỹ.

---

## 4. Kết quả & đầu ra của Giai đoạn 1

Cuối script có phần **tổng kết** cho biết:
- Số dòng còn lại sau mỗi bước (và số dòng đã loại).
- Phân bố lại 3 loại BĐS sau khi làm sạch.
- Thống kê giá theo từng loại.
- **Checklist kiểm tra** xem dữ liệu đã đủ điều kiện chuyển sang giai đoạn sau chưa (chỉ còn 3 loại, giá > 0, diện tích > 0, có đủ các cột phụ trợ...).

Sau đó lưu ra:
- `data_common_cleaned.csv` — **dữ liệu sạch chung** (kết quả chính).
- `data_common_cleaned_suspect_type.csv` — danh sách dòng nghi sai loại.
- `giai_doan_1_report.txt` — toàn bộ nhật ký xử lý.

---

## 5. Tóm tắt một câu

> **Giai đoạn 1 nhận dữ liệu thô ~51.750 tin BĐS, lọc giữ lại 3 loại (Đất, Căn hộ, Nhà riêng), bỏ tin trùng và tin lỗi, sửa lỗi đơn vị giá căn hộ, tạo thêm các cột phụ trợ và gắn cờ những tin nghi sai loại — tạo ra bộ dữ liệu "sạch chung" làm nền cho các giai đoạn chuẩn hóa và huấn luyện mô hình tiếp theo.**
