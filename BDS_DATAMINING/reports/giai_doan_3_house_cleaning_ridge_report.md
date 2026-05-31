# Báo cáo giai đoạn 3B - Làm sạch nhà riêng và Ridge Regression

## 1. Đầu vào
- File nhà riêng sau giai đoạn 2: `house_location_normalized.csv`
- Số dòng ban đầu: **7,506**
- Số cột ban đầu: **31**

## 2. Nguyên tắc làm sạch riêng nhà riêng
- Không dùng `price_per_m2_audit` hoặc `price_per_m2_stage3` làm feature đầu vào vì được tính trực tiếp từ Price
- Vẫn dùng giá/m² làm biến audit để phát hiện outlier
- Không xóa toàn bộ `flag_suspect_type` vì nhà riêng dễ bị flag nhầm do text có ký hiệu PN/WC hoặc từ khóa chung
- Chỉ loại dòng có text nghiêng hẳn sang đất/căn hộ mà không có dấu hiệu nhà riêng
- Giữ các biến quan trọng cho nhà riêng: Area, Width, Length, Bedrooms, Bathrooms, Floors, Alley Width, Position, Road Type, ward

## 3. Rule làm sạch đã áp dụng
| Rule | Số dòng match | Lý do |
|---|---:|---|
| `R1_not_house_type` | 0 | Chỉ giữ đúng prototype nhà riêng |
| `R2_missing_or_nonpositive_target` | 0 | Price và Area là biến cốt lõi để train |
| `R3_duplicate_listing_id` | 0 | Loại tin trùng Listing ID |
| `R4_duplicate_content` | 0 | Loại tin trùng nội dung chính |
| `R5_strong_wrong_prototype_text` | 79 | Text nghiêng hẳn về đất hoặc căn hộ, không có dấu hiệu nhà riêng |
| `R6_area_outside_15_800` | 230 | Lọc diện tích nhà quá nhỏ hoặc quá lớn để giữ baseline ổn định |
| `R7_unit_price_outside_15_800` | 318 | Lọc giá/m² quá thấp hoặc quá cao so với nhà riêng TP.HCM mở rộng |
| `R8_total_price_outside_500_300000` | 32 | Loại tổng giá quá thấp hoặc quá cao, đơn vị triệu đồng |
| `R9_width_invalid` | 49 | Chiều ngang nhà ngoài khoảng hợp lý |
| `R10_length_invalid` | 19 | Chiều dài nhà ngoài khoảng hợp lý |
| `R11_bedrooms_invalid` | 61 | Số phòng ngủ nhà riêng ngoài khoảng hợp lý |
| `R12_bathrooms_invalid` | 12 | Số phòng tắm nhà riêng ngoài khoảng hợp lý |
| `R13_floors_invalid` | 56 | Số tầng nhà riêng ngoài khoảng hợp lý |
| `R14_alley_width_invalid` | 12 | Độ rộng hẻm ngoài khoảng hợp lý |

- Do các rule có thể chồng lặp nhau, tổng dòng bị loại thực tế là: **648 dòng**
- Dữ liệu sạch cuối cùng còn: **6,858 dòng**

## 4. Thống kê trước làm sạch
| metric | count | mean | std | min | 1% | 5% | 25% | 50% | 75% | 95% | 99% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Price | 7506.0 | 20412.752 | 245588.343 | 13.0 | 1451.0 | 2350.0 | 4900.0 | 7600.0 | 13900.0 | 48375.0 | 134750.0 | 16000000.0 |
| Area | 7506.0 | 218.515 | 2167.095 | 1.0 | 20.43 | 35.0 | 60.0 | 85.0 | 142.0 | 476.5 | 1778.55 | 152922.0 |
| price_per_m2_audit | 7506.0 | 173.2 | 2677.796 | 0.005 | 5.909 | 18.275 | 57.754 | 99.152 | 144.627 | 286.364 | 649.866 | 180586.907 |
| Width | 6875.0 | 14.036 | 603.143 | 1.3 | 3.0 | 3.5 | 4.0 | 5.0 | 6.5 | 15.0 | 30.26 | 50000.0 |
| Length | 5466.0 | 20.244 | 26.755 | 1.8 | 5.0 | 9.0 | 14.0 | 18.0 | 22.0 | 40.0 | 68.0 | 1710.0 |
| Bedrooms | 5622.0 | 4.189 | 5.076 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 4.0 | 8.0 | 21.0 | 127.0 |
| Bathrooms | 3380.0 | 3.729 | 3.906 | 1.0 | 1.0 | 1.0 | 2.0 | 3.0 | 5.0 | 7.0 | 15.21 | 110.0 |
| Floors | 5554.0 | 182.792 | 13418.25 | -2.0 | 1.0 | 1.0 | 2.0 | 3.0 | 4.0 | 5.0 | 7.0 | 999999.99 |
| Alley Width | 2154.0 | 9.73 | 17.625 | 0.8 | 2.0 | 3.0 | 5.0 | 6.0 | 10.0 | 25.35 | 50.0 | 600.0 |

## 5. Thống kê sau làm sạch
| metric | count | mean | std | min | 1% | 5% | 25% | 50% | 75% | 95% | 99% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Price | 6858.0 | 12543.532 | 16369.028 | 650.0 | 1750.0 | 2550.0 | 5000.0 | 7600.0 | 13200.0 | 39500.0 | 87000.0 | 260000.0 |
| Area | 6858.0 | 113.971 | 101.326 | 15.0 | 22.0 | 35.0 | 60.0 | 81.0 | 125.0 | 315.0 | 566.01 | 800.0 |
| price_per_m2_stage3 | 6858.0 | 118.873 | 87.819 | 15.0 | 17.328 | 25.711 | 63.961 | 101.46 | 145.445 | 277.811 | 467.845 | 781.25 |
| Width | 6322.0 | 5.733 | 3.192 | 2.0 | 3.0 | 3.5 | 4.0 | 4.6 | 6.0 | 12.0 | 20.0 | 40.0 |
| Length | 5041.0 | 18.447 | 8.011 | 3.0 | 6.0 | 9.0 | 14.0 | 17.0 | 21.0 | 32.0 | 50.0 | 100.0 |
| Bedrooms | 5204.0 | 3.827 | 2.344 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 4.0 | 8.0 | 14.0 | 20.0 |
| Bathrooms | 3206.0 | 3.6 | 2.181 | 1.0 | 1.0 | 1.0 | 2.0 | 3.0 | 5.0 | 7.0 | 12.0 | 20.0 |
| Floors | 5181.0 | 2.732 | 1.302 | 1.0 | 1.0 | 1.0 | 2.0 | 3.0 | 4.0 | 5.0 | 6.0 | 10.0 |
| Alley Width | 1992.0 | 8.73 | 7.465 | 0.8 | 2.0 | 3.0 | 5.0 | 6.0 | 10.0 | 22.0 | 40.0 | 60.0 |

## 6. Chia dữ liệu
- Train 80%: **5,486 dòng**
- Test 20%: **1,372 dòng**

## 7. Feature dùng cho Ridge Regression
### Numeric
`Area`, `log_area`, `Width`, `Length`, `Bedrooms`, `Bathrooms`, `Floors`, `Alley Width`, `width_missing`, `length_missing`, `bedrooms_missing`, `bathrooms_missing`, `floors_missing`, `alley_width_missing`, `position_missing`, `direction_missing`, `road_type_missing`, `has_mat_tien`, `has_hem_xe_hoi`, `has_kinh_doanh`, `has_so_hong`, `has_noi_that`, `has_san_thuong`, `has_biet_thu`, `has_shophouse`

### Categorical
`ward`, `Position`, `Direction`, `Road Type`

### Target
- Target train: `log_price = log1p(Price)`
- Khi đánh giá, dự đoán được chuyển ngược về đơn vị triệu đồng bằng `expm1`

## 8. Kết quả Ridge Regression
| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.8048 | 0.7864 |
| MAE giá, triệu đồng | 3,695.3 | 4,038.1 |
| RMSE giá, triệu đồng | 9,424.4 | 9,425.4 |
| MAPE | 27.82% | 29.27% |
| R² trên giá gốc | - | 0.6350 |

- Alpha Ridge được chọn bằng RidgeCV: **0.01**

## 9. Top hệ số ảnh hưởng mạnh nhất
| feature | coef |
| --- | --- |
| cat__ward_Phường Hòa Lợi | -1.37193 |
| cat__ward_Phường Sài Gòn | 1.36882 |
| cat__ward_Phường Phú An | -1.26609 |
| cat__ward_Phường Bến Thành | 1.23052 |
| cat__ward_Xã Phú Hòa Đông | -1.16174 |
| cat__ward_Phường Tân Khánh | -1.12465 |
| cat__ward_Xã Bình Mỹ | -1.09868 |
| cat__ward_Xã Củ Chi | -1.08416 |
| cat__ward_Phường Chợ Lớn | 1.06849 |
| cat__ward_Phường Xuân Hòa | 1.01738 |
| cat__ward_Xã Tân An Hội | -1.01545 |
| cat__ward_Phường Cầu Ông Lãnh | 0.98687 |
| cat__ward_Phường Chánh Hiệp | -0.98057 |
| cat__ward_Phường Bàn Cờ | 0.93219 |
| cat__ward_Xã Tân Vĩnh Lộc | -0.85321 |
| cat__ward_Phường Tân Định | 0.84484 |
| cat__ward_Phường Bình Hòa | -0.816 |
| cat__ward_Phường Diên Hồng | 0.81362 |
| cat__ward_Phường Bình Dương | -0.80657 |
| cat__ward_Phường Hòa Hưng | 0.76782 |
| cat__ward_Phường Vườn Lài | 0.74781 |
| cat__ward_Phường Phú Lợi | -0.72113 |
| cat__ward_Xã Hóc Môn | -0.71802 |
| cat__ward_Xã Đông Thạnh | -0.70229 |
| cat__ward_Xã Vĩnh Lộc | -0.68711 |

## 10. Top ward còn lại sau làm sạch
| ward | rows |
| --- | --- |
| Phường Phú Thọ Hòa | 451 |
| Phường Bình Trị Đông | 392 |
| Phường Phú Lợi | 355 |
| Phường Bình Tân | 263 |
| Phường Thủ Đức | 171 |
| Phường Tây Thạnh | 169 |
| Phường Phú Thạnh | 164 |
| Phường Bình Hưng Hòa | 146 |
| Phường Tân Sơn Nhì | 145 |
| Phường An Phú Đông | 143 |
| Phường Thủ Dầu Một | 140 |
| Phường An Lạc | 132 |
| Phường Bảy Hiền | 120 |
| Phường Đông Hưng Thuận | 115 |
| Phường Hiệp Bình | 114 |

## 11. File đã xuất
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\house_cleaned_stage3.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\house_train_80.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\house_test_20.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\house_ridge_test_predictions.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\reports\giai_doan_3_house_cleaning_ridge_report.md`

## 12. Đánh giá ngắn
- Bộ nhà riêng sau làm sạch đã phù hợp hơn để làm baseline Ridge Regression
- Kết quả chịu ảnh hưởng mạnh bởi ward, diện tích, vị trí đường/hẻm, mặt tiền/hẻm xe hơi và cấu trúc nhà
- MAPE vẫn có thể cao vì dữ liệu tin đăng thiếu pháp lý chi tiết, tình trạng nhà, số mặt tiền, chiều rộng đường thật và khoảng cách đến tiện ích