# Sensor-check-wet-01 — kiểm định ngày 08/12/2026

## 1. Trạng thái
Phiên đã đóng, revision 7; bắt đầu **21:51:58 ngày 07/12**, kết thúc **00:01:37 ngày 08/12/2026 (UTC+7)**. Tổng **2 giờ 09 phút 39 giây**. Không còn phiên active trong snapshot.
Nhật ký ghi tưới tay **40 mL, 22:26:35–22:27:10 ngày 07/12**. Đối soát DB false, lần tưới trước phiên chưa biết. Đã hỏi người thu xác nhận và có sự kiện khác không; tại thời điểm lập báo cáo chưa có phản hồi. Không tự đổi history_complete.

## 2. Thời lượng và chất lượng
Có **259 mẫu** từ 21:52:07 đến 00:01:08. Trước tưới **34 phút 37 giây**, sau tưới **1 giờ 34 phút 27 giây**. Đạt phần trước tưới khoảng 30 phút nhưng chưa đủ 2–3 giờ sau tưới như dự kiến; không nối thêm dữ liệu vào phiên đã đóng.
Nhịp trung vị 30 giây, khoảng lớn nhất 31s; thiếu sequence 0, mẫu trùng 0, một boot trong phiên, uptime giảm 0. Không mẫu soil/air invalid, ADC=0, ADC dưới mốc ướt 979 hoặc clock/storage fault.
Toàn bộ chế độ {'OFF': 259}; không mẫu bật bơm, không sự kiện bơm/lệnh trong khoảng phiên. Tưới tay chỉ đối chiếu bằng nhật ký/người thu, không mặc định suy ra từ bảng bơm.

## 3. Phản ứng đất quanh tưới
Mẫu 22:27:08 tăng từ 1,89295% lên **27,41514%** (ADC2091), nằm trong khoảng tưới ghi nhận. Sau đó 22:27:38 còn 17,75457%; 22:29:07 còn 8,877285%. Cuối phiên 7,898172% (ADC2390). Các bước >3 điểm % được giữ nguyên và liệt kê trong steps-over3pp.csv.
Phản ứng trùng gần thời gian tưới là bằng chứng tương quan thời gian, không chứng minh độ chính xác vật lý. Giảm nhanh có thể liên quan đáp ứng tại vị trí đầu dò hoặc vấn đề đo; chưa có phép đo đối chứng để xác định nguyên nhân. Không tự gắn tất cả bước giảm là đất khô tự nhiên hoặc cảm biến hỏng.

| Đoạn | Mẫu | Min % | Max % | Trung vị % |
|---|---:|---:|---:|---:|
| prewater | 69 | 1.305483 | 2.219321 | 1.827676 |
| duringwater | 2 | 1.89295 | 27.41514 | 14.654045 |
| postwater_0_10min | 20 | 8.681462 | 17.75457 | 8.9751955 |
| postwater_after10min | 168 | 7.310705 | 10.18277 | 8.583551 |

Quy tắc chẩn đoán ổn định: 20 mẫu liên tiếp hợp lệ, khoảng ≤45s, biên độ ≤2 điểm %, bước ≤1 điểm %. Kết quả cụ thể lưu trong quality.json; quy tắc này chỉ đo ổn định tín hiệu, không kiểm chứng đúng vật lý.

## 4. Cảm biến khác và hạn chế
Nhiệt độ 30.3–31.1°C; độ ẩm không khí 69.7–73.4%; ánh sáng 2419–4095 ADC. Có 83 mẫu ánh sáng bão hòa (32.05%). ADC ánh sáng không phải lux; % đất không phải VWC.
Không phát hiện tái diễn ADC=0 trong phiên ngắn này, nhưng chưa chứng minh lỗi cũ đã được sửa hoàn toàn. Chưa quan sát đủ 2–3 giờ hậu tưới, chưa kiểm tra qua đêm hoặc nhiều mức ẩm.

## 5. Quyết định
Giữ phiên riêng làm kiểm tra phản ứng cảm biến, không huấn luyện/chấm mô hình, không gộp W12. Giữ Persistence triển khai, không cho AI điều khiển bơm. Không nội suy/làm mượt hoặc xóa mẫu gốc.
Chờ xác nhận nhật ký để chốt diễn giải. Không yêu cầu tưới lại hoặc thu lại ngay chỉ vì chưa đủ thời lượng. Chăm cây bình thường và ghi lịch sử; chỉ thiết kế kiểm tra bổ sung khi có câu hỏi cụ thể chưa được giải quyết.

## 6. Tái lập
tools/audit_sensor_wet.py đọc snapshot chỉ đọc, xuất raw/chuẩn hóa/metadata, số liệu phân đoạn và manifest SHA256. Bản sao ZIP kiểm tra CRC. Không thay firmware/backend/model hay dữ liệu cơ sở dữ liệu.
