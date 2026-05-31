# Báo cáo giai đoạn 3A - Làm sạch căn hộ/chung cư và Ridge Regression

## 1. Đầu vào
- File căn hộ sau giai đoạn 2: `apartment_location_normalized.csv`
- Số dòng ban đầu của file căn hộ: **6,679**
- Số cột ban đầu: **26**
- Dữ liệu gốc `data_public.csv`: **51,304 dòng, 28 cột**

## 2. Nhận xét bất thường từ dữ liệu gốc
- Dữ liệu gốc có nhiều loại BĐS, trong đó 3 prototype chính cần giữ là Đất, Căn hộ chung cư, Nhà riêng
- Duplicate theo Listing ID trong dữ liệu gốc: **0 dòng**
- Price thiếu hoặc <= 0: **22 dòng**
- Area thiếu hoặc <= 0: **104 dòng**
- Location có số phần tử quá dài, nghi lỗi crawl: **23 dòng**
- Một số cột như Latitude/Longitude/Direction/Position thiếu nhiều, nên không thể dùng bừa làm feature chính

## 3. Nguyên tắc làm sạch riêng căn hộ
- Không dùng `price_per_m2_audit` hoặc `price_per_m2_stage3` làm feature đầu vào vì biến này được tính trực tiếp từ Price
- Vẫn dùng giá/m² làm biến audit để phát hiện outlier
- Không dùng nguyên văn Title/Description để train vì trong text có thể chứa giá bán, gây rò rỉ thông tin
- Chỉ trích xuất các cờ đơn giản như penthouse, duplex, nội thất, sổ hồng, view, tên cụm dự án phổ biến
- Loại các dòng nghi sai prototype, căn hộ quá nhỏ/quá lớn, giá/m² quá thấp/quá cao, phòng ngủ/WC vô lý

## 4. Rule làm sạch đã áp dụng
| Rule | Số dòng match | Lý do |
|---|---:|---|
| `R1_not_apartment_type` | 0 | Chỉ giữ đúng prototype căn hộ chung cư |
| `R2_missing_or_nonpositive_target` | 0 | Price và Area là biến cốt lõi để train |
| `R3_duplicate_listing_id` | 0 | Loại tin trùng Listing ID |
| `R4_duplicate_content` | 0 | Loại tin trùng nội dung chính |
| `R5_suspect_wrong_prototype` | 9 | Dòng bị gắn cờ nghi ngờ sai loại căn hộ ở giai đoạn 1 |
| `R6_strong_non_apartment_text` | 16 | Text nghiêng hẳn về đất/nhà/khách sạn, không có dấu hiệu căn hộ |
| `R7_area_outside_25_250` | 111 | Căn hộ phổ biến thường không quá nhỏ/quá lớn; >250 thường là penthouse/shophouse/CHDV đặc biệt gây lệch baseline |
| `R8_unit_price_outside_20_250` | 207 | Lọc giá/m² quá thấp hoặc quá cao so với căn hộ TP.HCM mở rộng hiện nay |
| `R9_total_price_outside_500_60000` | 17 | Loại tổng giá quá thấp/quá cao so với căn hộ bán thông thường, đơn vị triệu đồng |
| `R10_bedrooms_invalid` | 43 | Số phòng ngủ căn hộ thông thường từ 1 đến 5 |
| `R11_bathrooms_invalid` | 16 | Số phòng tắm căn hộ thông thường từ 1 đến 5 |

- Do các rule có thể chồng lặp nhau, tổng dòng bị loại thực tế là: **355 dòng**
- Dữ liệu sạch cuối cùng còn: **6,324 dòng**

## 5. Thống kê trước làm sạch
| metric | count | mean | std | min | 1% | 5% | 25% | 50% | 75% | 95% | 99% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Price | 6679.0 | 6207.563 | 7569.783 | 164.0 | 1088.02 | 1680.0 | 2600.0 | 4000.0 | 7000.0 | 18000.0 | 32000.0 | 250000.0 |
| Area | 6679.0 | 89.534 | 156.442 | 7.0 | 33.0 | 47.0 | 65.0 | 75.0 | 97.0 | 152.0 | 304.0 | 12000.0 |
| price_per_m2_audit | 6679.0 | 66.132 | 45.24 | 10.0 | 19.087 | 24.0 | 39.831 | 55.556 | 75.0 | 155.717 | 270.909 | 300.0 |
| Bedrooms | 6039.0 | 2.383 | 3.552 | 1.0 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 3.0 | 5.0 | 122.0 |
| Bathrooms | 4096.0 | 1.991 | 1.951 | 1.0 | 1.0 | 1.0 | 2.0 | 2.0 | 2.0 | 3.0 | 4.0 | 100.0 |

## 6. Thống kê sau làm sạch
| metric | count | mean | std | min | 1% | 5% | 25% | 50% | 75% | 95% | 99% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Price | 6324.0 | 5520.027 | 4627.366 | 660.0 | 1300.0 | 1720.0 | 2600.0 | 4000.0 | 6635.0 | 15000.0 | 24000.0 | 46000.0 |
| Area | 6324.0 | 82.904 | 31.239 | 25.0 | 33.0 | 47.0 | 65.0 | 75.0 | 96.0 | 141.0 | 200.0 | 250.0 |
| price_per_m2_stage3 | 6324.0 | 63.014 | 35.923 | 20.0 | 21.433 | 24.858 | 40.0 | 55.405 | 73.529 | 131.452 | 211.071 | 250.0 |
| Bedrooms | 5738.0 | 2.187 | 0.66 | 1.0 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 3.0 | 4.0 | 5.0 |
| Bathrooms | 3877.0 | 1.889 | 0.501 | 1.0 | 1.0 | 1.0 | 2.0 | 2.0 | 2.0 | 3.0 | 3.0 | 5.0 |

## 7. Chia dữ liệu
- Train 80%: **5,059 dòng**
- Test 20%: **1,265 dòng**
- `random_state=42` để kết quả có thể tái lập

## 8. Feature dùng cho Ridge Regression
### Numeric
`Area`, `log_area`, `Bedrooms`, `Bathrooms`, `bedrooms_missing`, `bathrooms_missing`, `position_missing`, `direction_missing`, `has_penthouse`, `has_duplex`, `has_studio`, `has_officetel`, `has_shophouse`, `has_noi_that`, `has_so_hong`, `has_view`, `has_vay_ngan_hang`, `has_vinhomes`, `has_masteri_lumiere`, `has_ecopark_celesta`

### Categorical
`ward`, `Position`, `Direction`

### Target
- Target train: `log_price = log1p(Price)`
- Khi đánh giá, dự đoán được chuyển ngược về đơn vị triệu đồng bằng `expm1`

## 9. Kết quả Ridge Regression
| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.7070 | 0.7067 |
| MAE giá, triệu đồng | 1,493.2 | 1,549.9 |
| RMSE giá, triệu đồng | 2,663.8 | 2,695.0 |
| MAPE | 29.20% | 28.53% |
| R² trên giá gốc | - | 0.6940 |

- Alpha Ridge được chọn bằng RidgeCV: **0.01**

## 10. Top hệ số ảnh hưởng mạnh nhất trong mô hình
| feature | coef |
| --- | --- |
| cat__ward_Phường Sài Gòn | 1.03402 |
| cat__ward_Phường Tân Định | 0.97502 |
| cat__ward_Xã Xuân Thới Sơn | -0.72307 |
| cat__ward_Xã Bình Chánh | -0.60877 |
| cat__ward_Phường Xuân Hòa | 0.60609 |
| cat__ward_Phường Cầu Ông Lãnh | 0.52664 |
| cat__ward_Phường Hòa Hưng | 0.51856 |
| cat__ward_Phường Chợ Quán | 0.51217 |
| cat__ward_Phường An Hội Tây | -0.46653 |
| cat__ward_Phường Phú Nhuận | 0.46192 |
| cat__ward_Phường An Khánh | 0.44099 |
| cat__ward_Phường Bến Thành | 0.42525 |
| cat__ward_Phường Tân Mỹ | 0.38088 |
| cat__ward_Phường Bình Quới | -0.37701 |
| cat__ward_Phường Bình Tân | -0.35187 |
| cat__ward_Phường Tăng Nhơn Phú | -0.34958 |
| cat__ward_Phường Tân Tạo | -0.34637 |
| cat__ward_Phường Diên Hồng | 0.34591 |
| cat__ward_Phường Thạnh Mỹ Tây | 0.32698 |
| num__log_area | 0.32317 |
| cat__ward_Phường Bình Phú | -0.32055 |
| cat__ward_Phường An Phú Đông | -0.30823 |
| cat__ward_Phường Đông Hưng Thuận | -0.30385 |
| cat__ward_Phường An Hội Đông | -0.29902 |
| cat__ward_Xã Tân Nhựt | -0.28386 |

## 11. Top ward còn lại sau làm sạch
| ward | rows |
| --- | --- |
| Phường Tân Mỹ | 759 |
| Phường Tân Hưng | 571 |
| Phường Long Bình | 553 |
| Phường Tân Sơn Nhì | 333 |
| Phường Thạnh Mỹ Tây | 325 |
| Xã Nhà Bè | 292 |
| Xã Bình Hưng | 224 |
| Phường Phú Thuận | 187 |
| Phường Long Trường | 178 |
| Phường An Lạc | 164 |
| Xã Tân Nhựt | 155 |
| Phường Tân Thuận | 129 |
| Phường Bình Phú | 103 |
| Phường Bình Thạnh | 95 |
| Phường Bình Đông | 94 |

## 12. File đã xuất
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\apartment_cleaned_stage3.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\apartment_train_80.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\apartment_test_20.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\apartment_ridge_test_predictions.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\reports\giai_doan_3_apartment_cleaning_ridge_report.md`

## 13. Đánh giá ngắn
- Bộ căn hộ sau làm sạch đã phù hợp hơn để làm baseline mô hình tuyến tính
- R² trên log_price phản ánh mô hình học được xu hướng giá tương đối theo diện tích, ward và một số đặc trưng căn hộ
- MAPE vẫn còn tương đối cao vì dữ liệu tin đăng thiếu nhiều yếu tố quan trọng như tên dự án chuẩn, tầng căn hộ, block, pháp lý, nội thất chi tiết, tình trạng bàn giao
- Bước cải tiến sau nên chuẩn hóa tên dự án từ Title/Description và thử thêm mô hình phi tuyến như Random Forest, XGBoost để so sánh