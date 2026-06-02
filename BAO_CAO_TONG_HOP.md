# BÁO CÁO TỔNG HỢP PROJECT DATA MINING BẤT ĐỘNG SẢN

## 1. Giới thiệu project

Project này thực hiện khai phá dữ liệu bất động sản từ bộ dữ liệu tin đăng `data_public.csv`.
Mục tiêu chính là làm sạch dữ liệu, chuẩn hóa thông tin vị trí, tách dữ liệu theo từng loại bất động sản và xây dựng mô hình dự đoán giá bán bằng Ridge Regression.

Dữ liệu ban đầu có **51,304 dòng** và **28 cột**, gồm nhiều loại bất động sản khác nhau. Trong project, em tập trung vào 3 nhóm chính:

- **Đất**
- **Căn hộ chung cư**
- **Nhà riêng**

Toàn bộ quy trình được chia thành 3 giai đoạn lớn để dễ kiểm soát và dễ giải thích kết quả.

## 2. Cấu trúc project

Project được tổ chức trong thư mục `BDS_DATAMINING/`, gồm các phần chính:

- `data/raw/`: chứa dữ liệu gốc.
- `data/interim/`: chứa dữ liệu trung gian sau từng bước xử lý.
- `data/processed/`: chứa dữ liệu cuối cùng sau làm sạch và chia train/test.
- `reports/`: chứa báo cáo kết quả từng giai đoạn.
- `mapping/`: chứa tài liệu và rule chuẩn hóa phường/xã.
- `src/`: chứa module hỗ trợ mapping phường/xã theo Nghị quyết 1685.
- `notebooks/`: chứa notebook theo từng giai đoạn để theo dõi và trình bày quá trình làm.

## 3. Giai đoạn 1 - EDA và làm sạch chung

Ở giai đoạn đầu, em đọc dữ liệu gốc, kiểm tra tổng quan dữ liệu và xử lý các lỗi cơ bản trước khi đi vào từng loại bất động sản riêng.

Các việc đã thực hiện:

- Đọc dữ liệu gốc `data_public.csv`.
- Kiểm tra phân bố các loại bất động sản.
- Kiểm tra thống kê ban đầu của `Price` và `Area`.
- Kiểm tra missing value ở các cột.
- Vẽ biểu đồ EDA và lưu tại `reports/eda_distributions.png`.
- Chỉ giữ lại 3 nhóm chính: Đất, Căn hộ chung cư, Nhà riêng.
- Loại duplicate theo nội dung chính.
- Loại các dòng lỗi crawl, thiếu giá, thiếu diện tích hoặc có giá/diện tích không hợp lệ.
- Bỏ các cột không cần dùng chung như thông tin avatar, agent, ngày crawl.
- Xử lý lỗi đơn vị giá ở nhóm căn hộ, đặc biệt các dòng bị ghi giá lớn bất thường.
- Tạo các cột hỗ trợ kiểm tra như:
  - `price_per_m2_audit`
  - `log_price`
  - `log_area`
  - `flag_suspect_type`

Kết quả giai đoạn 1:

| Nội dung | Số dòng |
|---|---:|
| Dữ liệu gốc | 51,304 |
| Sau lọc 3 loại bất động sản chính | 48,726 |
| Sau loại duplicate | 46,531 |
| Sau loại lỗi crawl và target lỗi | 46,407 |
| Sau xử lý lỗi đơn vị căn hộ | 43,081 |

Sau giai đoạn 1, dữ liệu còn **43,081 dòng** và đã đủ điều kiện để tiếp tục chuẩn hóa vị trí.

## 4. Giai đoạn 2 - Chuẩn hóa Location và tách dữ liệu

Giai đoạn 2 tập trung xử lý cột `Location`, vì đây là thông tin rất quan trọng trong bài toán bất động sản.

Các việc đã thực hiện:

- Parse cột `Location` để lấy thông tin phường/xã và quận/huyện.
- Chuẩn hóa tên phường/xã theo danh mục mới.
- Áp dụng mapping cũ sang mới theo **Nghị quyết 1685/NQ-UBTVQH15**.
- Tạo file riêng cho các dòng cần review vì chưa chuẩn hóa chắc chắn.
- Loại các dòng `needs_review` khỏi file chính để tránh đưa dữ liệu vị trí sai vào mô hình.
- Gom các ward quá hiếm thành nhóm `Other`.
- Tách dữ liệu thành 3 file riêng theo từng loại bất động sản.

Kết quả giai đoạn 2:

| Nội dung | Số dòng |
|---|---:|
| Input từ giai đoạn 1 | 43,081 |
| Dòng chuẩn hóa vị trí thành công | 41,231 |
| Dòng cần review và loại khỏi file chính | 1,850 |
| Số ward sau khi gom nhóm hiếm | 164 |

Sau khi tách theo loại bất động sản:

| Loại bất động sản | Số dòng |
|---|---:|
| Đất | 27,046 |
| Nhà riêng | 7,506 |
| Căn hộ chung cư | 6,679 |

## 5. Giai đoạn 3 - Làm sạch riêng và train mô hình

Ở giai đoạn 3, em xử lý riêng từng loại bất động sản vì mỗi loại có đặc điểm khác nhau. Ví dụ: căn hộ có số phòng ngủ, số phòng tắm; nhà riêng có số tầng, chiều ngang, hẻm; còn đất thì không nên dùng số phòng hay số tầng.

Nguyên tắc chung:

- Không dùng `price_per_m2_audit` hoặc `price_per_m2_stage3` làm feature train, vì các biến này được tính trực tiếp từ `Price` và có thể gây rò rỉ dữ liệu.
- Không đưa nguyên văn `Title` và `Description` vào mô hình, vì text có thể chứa giá bán.
- Chỉ trích xuất một số cờ đơn giản từ text, ví dụ: sổ hồng, mặt tiền, hẻm xe hơi, nội thất, penthouse, thổ cư.
- Dùng `log_price = log1p(Price)` làm target khi train.
- Sau khi dự đoán, chuyển kết quả về lại đơn vị triệu đồng bằng `expm1`.
- Chia dữ liệu train/test theo tỷ lệ 80/20 với `random_state=42`.
- Dùng Ridge Regression để tạo mô hình baseline ổn định và dễ giải thích.

## 6. Kết quả nhóm Căn hộ chung cư

Với căn hộ, em lọc các dòng sai prototype, diện tích quá nhỏ/quá lớn, giá/m² bất thường, tổng giá bất thường, số phòng ngủ hoặc số WC không hợp lý.

Kết quả làm sạch:

| Nội dung | Số dòng |
|---|---:|
| Dữ liệu căn hộ đầu vào | 6,679 |
| Dòng bị loại thực tế | 355 |
| Dữ liệu sạch còn lại | 6,324 |
| Train 80% | 5,059 |
| Test 20% | 1,265 |

Kết quả mô hình Ridge Regression:

| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.7070 | 0.7067 |
| MAE | 1,493.2 triệu | 1,549.9 triệu |
| RMSE | 2,663.8 triệu | 2,695.0 triệu |
| MAPE | 29.20% | 28.53% |

Nhận xét: mô hình căn hộ học được xu hướng giá tương đối tốt dựa trên diện tích, ward và một số đặc trưng căn hộ. Tuy nhiên sai số vẫn còn vì dữ liệu thiếu tên dự án chuẩn, tầng căn hộ, block, tình trạng bàn giao và nội thất chi tiết.

## 7. Kết quả nhóm Nhà riêng

Với nhà riêng, em giữ lại các biến đặc trưng như diện tích, chiều ngang, chiều dài, số phòng ngủ, số phòng tắm, số tầng, độ rộng hẻm, vị trí, loại đường và ward.

Kết quả làm sạch:

| Nội dung | Số dòng |
|---|---:|
| Dữ liệu nhà riêng đầu vào | 7,506 |
| Dòng bị loại thực tế | 648 |
| Dữ liệu sạch còn lại | 6,858 |
| Train 80% | 5,486 |
| Test 20% | 1,372 |

Kết quả mô hình Ridge Regression:

| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.8048 | 0.7864 |
| MAE | 3,695.3 triệu | 4,038.1 triệu |
| RMSE | 9,424.4 triệu | 9,425.4 triệu |
| MAPE | 27.82% | 29.27% |

Nhận xét: nhóm nhà riêng có kết quả khá tốt nhất trong 3 nhóm nếu xét R² trên log_price. Giá nhà riêng chịu ảnh hưởng mạnh bởi ward, diện tích, mặt tiền/hẻm, số tầng và đặc điểm cấu trúc nhà.

## 8. Kết quả nhóm Đất

Với đất, em loại bỏ các biến không phù hợp như phòng ngủ, phòng tắm, số tầng. Các biến chính được dùng gồm diện tích, chiều ngang, chiều dài, độ rộng hẻm/đường vào, vị trí, loại đường, ward và các cờ text như thổ cư, sổ riêng, quy hoạch, đất nền.

Kết quả làm sạch:

| Nội dung | Số dòng |
|---|---:|
| Dữ liệu đất đầu vào | 27,046 |
| Dòng bị loại thực tế | 3,972 |
| Dữ liệu sạch còn lại | 23,074 |
| Train 80% | 18,459 |
| Test 20% | 4,615 |

Kết quả mô hình Ridge Regression:

| Chỉ số | Train | Test |
|---|---:|---:|
| R² trên log_price | 0.7116 | 0.7118 |
| MAE | 7,249.5 triệu | 7,438.4 triệu |
| RMSE | 20,224.6 triệu | 20,314.2 triệu |
| MAPE | 55.28% | 56.77% |

Nhận xét: nhóm đất khó dự đoán hơn vì dữ liệu rất đa dạng, gồm đất thổ cư, đất nền dự án, đất vườn, đất diện tích nhỏ và đất diện tích lớn. Vì vậy MAPE của nhóm đất cao hơn hai nhóm còn lại.

## 9. Các file kết quả đã tạo

Sau khi chạy các giai đoạn, project đã tạo ra nhiều file dữ liệu và báo cáo quan trọng.

File trung gian:

- `data/interim/data_common_cleaned.csv`
- `data/interim/data_common_cleaned_suspect_type.csv`
- `data/interim/data_location_normalized.csv`
- `data/interim/location_needs_review.csv`
- `data/interim/location_non_standard_ward.csv`
- `data/interim/apartment_location_normalized.csv`
- `data/interim/house_location_normalized.csv`
- `data/interim/land_location_normalized.csv`

File dữ liệu sau xử lý:

- `data/processed/apartment_cleaned_stage3.csv`
- `data/processed/apartment_train_80.csv`
- `data/processed/apartment_test_20.csv`
- `data/processed/apartment_ridge_test_predictions.csv`
- `data/processed/house_cleaned_stage3.csv`
- `data/processed/house_train_80.csv`
- `data/processed/house_test_20.csv`
- `data/processed/house_ridge_test_predictions.csv`
- `data/processed/land_cleaned_stage3.csv`
- `data/processed/land_train_80.csv`
- `data/processed/land_test_20.csv`
- `data/processed/land_ridge_test_predictions.csv`

File báo cáo:

- `reports/giai_doan_1_report.txt`
- `reports/giai_doan_2_report.txt`
- `reports/giai_doan_3_apartment_cleaning_ridge_report.md`
- `reports/giai_doan_3_house_cleaning_ridge_report.md`
- `reports/giai_doan_3_land_cleaning_ridge_report.md`

## 10. Tổng kết kết quả mô hình

| Nhóm BĐS | Số dòng sạch | R² test trên log_price | MAPE test |
|---|---:|---:|---:|
| Căn hộ chung cư | 6,324 | 0.7067 | 28.53% |
| Nhà riêng | 6,858 | 0.7864 | 29.27% |
| Đất | 23,074 | 0.7118 | 56.77% |

Nhìn chung, mô hình Ridge Regression phù hợp để làm baseline vì dễ triển khai, dễ giải thích và cho kết quả ổn định. Nhóm nhà riêng có kết quả tốt nhất theo R² test, còn nhóm đất khó nhất do dữ liệu có độ biến động cao.

## 11. Khó khăn đã gặp

Trong quá trình làm project, có một số vấn đề chính:

- Dữ liệu tin đăng có nhiều giá trị thiếu, đặc biệt ở các cột như hướng, vị trí, tọa độ, số phòng và số tầng.
- Một số dòng có lỗi crawl hoặc location bị tách sai.
- Giá căn hộ có lỗi đơn vị, ví dụ giá bị ghi lớn hơn thực tế khoảng 1000 lần.
- Một số tin đăng bị sai loại bất động sản so với nội dung text.
- Dữ liệu đất có độ biến động rất lớn nên mô hình tuyến tính khó dự đoán chính xác.
- Text trong `Title` và `Description` có thể chứa giá bán, nên không thể dùng trực tiếp làm feature.

## 12. Hướng phát triển tiếp theo

Một số hướng có thể cải thiện project:

- Chuẩn hóa tên dự án căn hộ từ `Title` và `Description`.
- Tách riêng mô hình cho đất thổ cư, đất nền, đất vườn hoặc đất diện tích lớn.
- Thử thêm các mô hình phi tuyến như Random Forest, Gradient Boosting, XGBoost hoặc LightGBM.
- Bổ sung feature về khoảng cách tới trung tâm, tiện ích, mặt tiền đường lớn hoặc khu vực quy hoạch.
- Kiểm tra thủ công các dòng `location_needs_review.csv` để tăng số lượng dữ liệu dùng được.
- Viết thêm file `requirements.txt` để người khác dễ cài đặt thư viện và chạy lại project.

## 13. Kết luận

Project đã hoàn thành một quy trình khai phá dữ liệu bất động sản từ dữ liệu thô đến dữ liệu sạch và mô hình dự đoán giá. Em đã thực hiện EDA, làm sạch dữ liệu, chuẩn hóa location, tách dữ liệu theo từng loại bất động sản, xây dựng bộ rule làm sạch riêng và train mô hình Ridge Regression cho từng nhóm.

Kết quả cuối cùng cho thấy dữ liệu sau xử lý đã có thể dùng để xây dựng mô hình baseline. Mô hình chưa phải là mô hình dự đoán tối ưu nhất, nhưng đủ tốt để đánh giá xu hướng giá và làm nền tảng cho các bước cải tiến tiếp theo.
