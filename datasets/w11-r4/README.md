# W11-R4 — kiểm định và đánh giá có điều kiện, 06/12/2026

## 1. Trạng thái và nguồn dữ liệu
PostgreSQL: phiên đóng, revision 6; không còn phiên đang thu. Mốc UTC+7: 11:13:37 ngày 05/12 đến 12:01:01 ngày 06/12/2026 (24 giờ 47 phút 24 giây). Snapshot chỉ đọc lưu trong database-snapshot.json.

Nhật ký đã lưu một lần tưới tay 30 mL lúc 11:19:00–11:19:35 ngày 05/12. Đối soát vẫn false, lần tưới trước phiên chưa biết. Không tự đánh dấu đối soát; cần người dùng xác nhận lịch sử.

## 2. Chất lượng
2974 mẫu; chu kỳ trung vị 30s, khoảng lớn nhất 31s. Không thấy mẫu trùng, ADC=0, cờ lỗi đất/không khí, reset hay sự kiện bơm trong snapshot. Đất đầu/cuối 2.02% / 10.05%; đỉnh 40.99%. Bước nhảy >20 điểm % trùng gần lần tưới ghi nhận, chưa phải bằng chứng tự xác nhận toàn bộ nhật ký.
Ánh sáng bão hòa 4095 ở 1638 mẫu (55.08%). Chỉ là ADC tương đối, không phải lux. Không nội suy, không thay dữ liệu gốc.

## 3. Cửa sổ
Mỗi cửa sổ cần 15 phút lịch sử và toàn bộ đường tới nhãn 30/60 phút hợp lệ; loại cửa sổ qua tưới, thiếu lịch sử hoặc chạm biên phiên. Chỉ dùng hậu tưới khi đã biết mốc nước. Số có điều kiện giả định không có sự kiện chưa ghi, không phải số đã được đối soát chính thức.

| Horizon | Chính thức theo nhật ký gốc | Có điều kiện cơ bản | Có ánh sáng | Loại ánh sáng bão hòa |
|---|---:|---:|---:|---:|
| 30 | 0 | 1436 | 1436 | 497 |
| 60 | 0 | 1406 | 1406 | 467 |

## 4. Chấm chẩn đoán ứng viên W10
Không fit hay chọn mô hình mới. 12 artifact W10 được kiểm tra checksum trước/sau; tất cả ứng viên dùng cùng cửa sổ để so sánh. MAE/RMSE/Bias tính theo điểm phần trăm Smart Garden, skill dương là tốt hơn Persistence.

| Phút | Mô hình | N | MAE | RMSE | Bias | Cải thiện MAE % |
|---|---|---:|---:|---:|---:|---:|
| 30 | persistence | 1436 | 0.8370 | 1.5264 | 0.2094 | 0.00 |
| 30 | ridge_control | 1436 | 1.0104 | 1.5603 | 0.4754 | -20.71 |
| 30 | ridge_light | 1436 | 0.9844 | 1.5135 | 0.4064 | -17.61 |
| 30 | random_forest_control | 1436 | 1.1041 | 1.6474 | 0.6401 | -31.92 |
| 30 | random_forest_light | 1436 | 1.1751 | 1.7114 | 0.7402 | -40.39 |
| 30 | hist_gradient_boosting_control | 1436 | 0.9832 | 1.5798 | 0.4718 | -17.47 |
| 30 | hist_gradient_boosting_light | 1436 | 1.0428 | 1.6246 | 0.5501 | -24.59 |
| 60 | persistence | 1406 | 1.5179 | 2.4328 | 0.4621 | 0.00 |
| 60 | ridge_control | 1406 | 1.8043 | 2.4239 | 1.0720 | -18.87 |
| 60 | ridge_light | 1406 | 1.7023 | 2.2789 | 0.9209 | -12.15 |
| 60 | random_forest_control | 1406 | 1.9771 | 2.6702 | 1.2580 | -30.25 |
| 60 | random_forest_light | 1406 | 1.9814 | 2.6748 | 1.2624 | -30.53 |
| 60 | hist_gradient_boosting_control | 1406 | 1.9184 | 2.5926 | 1.2158 | -26.38 |
| 60 | hist_gradient_boosting_light | 1406 | 1.9313 | 2.6284 | 1.2391 | -27.23 |

Kết quả từng giai đoạn 0–2h, 2–6h và sau 6h ở metrics.csv. Cửa sổ chồng lấn không phải các thực nghiệm độc lập.

## 5. Quyết định và phần còn thiếu
Chưa tìm thấy bản khóa lựa chọn mô hình và tiêu chí riêng cho R4 được lưu trước khi phiên bắt đầu. Vì vậy không hồi tố gọi phiên này là kiểm thử độc lập đạt chuẩn; kết quả hiện là validation chẩn đoán có điều kiện. Giữ Persistence triển khai, không cho AI điều khiển bơm, không dùng W12.
Cần xác nhận nhật ký tưới và can thiệp từ người thu. Sau xác nhận mới tạo bản đối soát dẫn xuất, kiểm tra tính ổn định từng giai đoạn và quyết định khóa ứng viên cho kiểm thử độc lập. Không cần thu thêm chỉ để tìm một phiên thắng Persistence.

## 6. Kết luận từ các chỉ số có điều kiện

Tất cả 6 ứng viên mỗi horizon đều có MAE toàn phiên cao hơn Persistence. HGB có ánh sáng ở R4 kém Persistence 24,59% (30 phút) và 27,23% (60 phút). Ridge có ánh sáng cải thiện ở 0–2 giờ và 2–6 giờ nhưng kém ở sau 6 giờ; chưa ổn định giữa các giai đoạn. Không chọn mô hình dựa riêng vào đoạn thắng.

Hai bước nhảy trên 5 điểm % nằm lúc 11:19:35 (+38,97) và 11:20:06 (−18,54) ngày 05/12. Đây là đáp ứng gần mốc tưới cần xác minh vật lý; không khẳng định toàn bộ tín hiệu chính xác chỉ vì không có cờ lỗi.
