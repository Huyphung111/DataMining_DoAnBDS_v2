# Báo cáo giai đoạn 3C - Làm sạch đất và Ridge Regression

## 1. Đầu vào
- File đất sau giai đoạn 2: `land_location_normalized.csv`
- Số dòng ban đầu: **27,046**
- Số cột ban đầu: **28**

## 2. Nguyên tắc làm sạch riêng đất
- Không dùng `price_per_m2_audit` hoặc `price_per_m2_stage3` làm feature đầu vào vì được tính trực tiếp từ Price
- Vẫn dùng giá/m² làm biến audit để phát hiện outlier
- Bỏ Bedrooms/Bathrooms/Floors vì đất không có đặc trưng phòng/tầng
- Giữ các biến quan trọng cho đất: Area, Width, Length, Alley Width, Position, Road Type, ward
- Trích xuất thêm một số cờ text: thổ cư, sổ riêng, quy hoạch, mặt tiền, hẻm xe hơi, phân lô, đất vườn

## 3. Rule làm sạch đã áp dụng
| Rule | Số dòng match | Lý do |
|---|---:|---|
| `R1_not_land_type` | 0 | Chỉ giữ đúng prototype đất |
| `R2_missing_or_nonpositive_target` | 0 | Price và Area là biến cốt lõi để train |
| `R3_duplicate_listing_id` | 0 | Loại tin trùng Listing ID |
| `R4_duplicate_content` | 0 | Loại tin trùng nội dung chính |
| `R5_strong_wrong_prototype_text` | 0 | Text nghiêng hẳn về nhà/căn hộ/khách sạn, không có dấu hiệu đất |
| `R6_area_outside_20_10000` | 792 | Lọc diện tích đất quá nhỏ hoặc quá lớn để giữ baseline tuyến tính ổn định |
| `R7_unit_price_outside_2_300` | 3,267 | Lọc giá/m² quá thấp hoặc quá cao, đơn vị triệu đồng/m² |
| `R8_total_price_outside_500_300000` | 827 | Loại tổng giá quá thấp hoặc quá cao, đơn vị triệu đồng |
| `R9_width_invalid` | 96 | Chiều ngang đất ngoài khoảng hợp lý |
| `R10_length_invalid` | 35 | Chiều dài đất ngoài khoảng hợp lý |
| `R11_alley_width_invalid` | 60 | Độ rộng hẻm/đường vào ngoài khoảng hợp lý |

- Do các rule có thể chồng lặp nhau, tổng dòng bị loại thực tế là: **3,972 dòng**
- Dữ liệu sạch cuối cùng còn: **23,074 dòng**

## 4. Thống kê trước làm sạch
| metric | count | mean | std | min | 1% | 5% | 25% | 50% | 75% | 95% | 99% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Price | 27046.0 | 89761.068 | 4516226.67 | 0.13 | 520.0 | 900.0 | 2772.5 | 6200.0 | 18000.0 | 136750.0 | 500000.0 | 660000000.0 |
| Area | 27046.0 | 3618.96 | 188963.517 | 1.0 | 50.0 | 64.0 | 104.0 | 204.15 | 779.075 | 5843.075 | 22370.63 | 26400000.0 |
| price_per_m2_audit | 27046.0 | 807.989 | 100155.586 | 0.0 | 0.53 | 1.699 | 8.441 | 24.526 | 64.423 | 441.731 | 5369.145 | 16467065.868 |
| Width | 22005.0 | 17.486 | 60.394 | 0.0 | 4.0 | 4.0 | 5.0 | 7.5 | 15.0 | 55.0 | 150.0 | 5082.0 |
| Length | 15306.0 | 52.936 | 961.121 | 1.0 | 10.0 | 13.0 | 19.0 | 25.0 | 40.0 | 90.0 | 189.95 | 90000.0 |
| Alley Width | 7418.0 | 192.893 | 12224.106 | 0.0 | 1.0 | 3.5 | 6.0 | 8.0 | 12.0 | 30.0 | 74.83 | 999999.99 |

## 5. Thống kê sau làm sạch
| metric | count | mean | std | min | 1% | 5% | 25% | 50% | 75% | 95% | 99% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Price | 23074.0 | 14943.545 | 28410.559 | 500.0 | 640.0 | 1150.0 | 2800.0 | 5800.0 | 14215.0 | 60000.0 | 160000.0 | 300000.0 |
| Area | 23074.0 | 692.126 | 1332.54 | 20.0 | 51.0 | 65.195 | 103.4 | 196.25 | 589.95 | 3251.4 | 7554.32 | 10000.0 |
| price_per_m2_stage3 | 23074.0 | 41.763 | 44.632 | 2.0 | 2.218 | 3.32 | 10.5 | 25.415 | 59.495 | 130.0 | 218.75 | 300.0 |
| Width | 18956.0 | 12.777 | 15.753 | 2.0 | 4.0 | 4.0 | 5.0 | 7.0 | 14.0 | 40.0 | 80.0 | 300.0 |
| Length | 13504.0 | 33.48 | 26.107 | 4.0 | 10.0 | 13.0 | 19.0 | 25.0 | 40.0 | 81.0 | 133.0 | 481.0 |
| Alley Width | 6595.0 | 10.779 | 8.798 | 1.0 | 1.0 | 4.0 | 6.0 | 8.0 | 12.0 | 30.0 | 50.0 | 100.0 |

## 6. Chia dữ liệu
- Train 80%: **18,459 dòng**
- Test 20%: **4,615 dòng**

## 7. Feature dùng cho Ridge Regression
### Numeric
`Area`, `log_area`, `Width`, `Length`, `Alley Width`, `width_missing`, `length_missing`, `alley_width_missing`, `position_missing`, `direction_missing`, `road_type_missing`, `has_tho_cu`, `has_so_rieng`, `has_quy_hoach`, `has_mat_tien`, `has_hem_xe_hoi`, `has_phan_lo`, `has_dat_vuon`, `has_dat_nen`, `has_goc_2_mat_tien`

### Categorical
`ward`, `Position`, `Direction`, `Road Type`

### Target
- Target train: `log_price = log1p(Price)`
- Khi đánh giá, dự đoán được chuyển ngược về đơn vị triệu đồng bằng `expm1`

## 8. Kết quả Ridge Regression
| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.7116 | 0.7118 |
| MAE giá, triệu đồng | 7,249.5 | 7,438.4 |
| RMSE giá, triệu đồng | 20,224.6 | 20,314.2 |
| MAPE | 55.28% | 56.77% |
| R² trên giá gốc | - | 0.4799 |

- Alpha Ridge được chọn bằng RidgeCV: **0.1**

## 9. Top hệ số ảnh hưởng mạnh nhất
| feature | coef |
| --- | --- |
| cat__ward_Xã An Long | -1.95516 |
| cat__ward_Phường An Khánh | 1.88982 |
| cat__ward_Xã Phước Thành | -1.78521 |
| cat__ward_Xã Đất Đỏ | -1.343 |
| cat__ward_Phường Tân Mỹ | 1.33303 |
| cat__ward_Phường Tân Hưng | 1.27416 |
| cat__ward_Phường Bình Trưng | 1.25491 |
| cat__ward_Phường Bình Thạnh | 1.23582 |
| cat__ward_Phường Bình Lợi Trung | 1.21876 |
| cat__ward_Phường Cát Lái | 1.16082 |
| cat__ward_Phường Vũng Tàu | 1.15902 |
| cat__ward_Phường Tân Thuận | 1.14068 |
| cat__ward_Xã Xuyên Mộc | -1.13525 |
| cat__ward_Phường Long Nguyên | -1.10799 |
| cat__ward_Phường Bến Cát | -1.0987 |
| cat__ward_Xã Bàu Bàng | -1.08895 |
| cat__ward_Phường Chánh Phú Hòa | -1.08126 |
| cat__ward_Phường Hiệp Bình | 1.06131 |
| cat__ward_Phường Phước Long | 0.98305 |
| cat__ward_Xã Thái Mỹ | -0.95273 |
| cat__ward_Phường An Hội Đông | 0.94636 |
| cat__ward_Xã Tân An Hội | -0.93081 |
| cat__ward_Phường Tây Nam | -0.92974 |
| cat__ward_Phường Phú Thuận | 0.92638 |
| cat__ward_Phường Tân Thành | -0.89782 |

## 10. Top ward còn lại sau làm sạch
| ward | rows |
| --- | --- |
| Phường Long Trường | 798 |
| Phường Bình Dương | 767 |
| Xã Củ Chi | 624 |
| Xã Hiệp Phước | 619 |
| Phường An Phú Đông | 604 |
| Phường Thủ Đức | 587 |
| Xã Bình Mỹ | 568 |
| Phường Phú Lợi | 549 |
| Xã An Nhơn Tây | 539 |
| Phường Hiệp Bình | 532 |
| Phường Thới An | 519 |
| Xã Phú Hòa Đông | 511 |
| Xã Hóc Môn | 458 |
| Phường Long Phước | 443 |
| Phường Chánh Hiệp | 423 |

## 11. File đã xuất
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\land_cleaned_stage3.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\land_train_80.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\land_test_20.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\data\processed\land_ridge_test_predictions.csv`
- `D:\KHAIPHADL_VER5\giaidoan1,2\reports\giai_doan_3_land_cleaning_ridge_report.md`

## 12. Đánh giá ngắn
- Bộ đất sau làm sạch đã phù hợp hơn để làm baseline Ridge Regression
- Nhóm đất biến động rất mạnh vì có cả đất thổ cư, đất nền dự án, đất vườn, đất diện tích lớn và vị trí ngoại thành
- MAPE của đất thường khó đẹp nếu chưa tách tiếp nhóm đất nhỏ/đất lớn hoặc đất thổ cư/đất vườn
- Bước cải tiến sau nên tách mô hình con theo diện tích hoặc theo loại đất trích xuất từ text