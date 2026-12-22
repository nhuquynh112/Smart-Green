# W11-R1 — Kiểm định dữ liệu và đánh giá AI (02/12/2026)

## 1. Kết luận
Phiên đã đóng, dữ liệu gốc đã sao lưu. Đủ điều kiện đánh giá validation ở đoạn sau tưới dựa trên nhật ký đối soát dẫn xuất theo xác nhận của người dùng. Không dùng phiên này để fit. Chưa đạt điều kiện kết luận mô hình vượt Persistence ổn định; không thay mô hình triển khai.

## 2. Nguồn và thời gian
- PostgreSQL snapshot chỉ đọc; session 3b6e37a1628f69d81d9c4b7884448cf0, revision 6; không còn phiên active.
- 14:16:13 ngày 01/12 đến 14:04:17 ngày 02/12/2026 (UTC+7): **23 giờ 48 phút 04 giây**.
- 2.856 mẫu; timestamp đo đầu 14:16:14, cuối 14:03:49: 23 giờ 47 phút 35 giây. Nhịp trung vị 30 giây, min/max 29/31 giây.
- Không thiếu sequence nội bộ (0%), không mẫu trùng, timestamp lùi, đổi boot/hiệu chuẩn, clock/storage fault. Hai biên phiên không được coi là mẫu đo bị mất.
- Mã soil-2511-979; soil% là thang hiệu chuẩn tương đối, không phải VWC.

## 3. Nhật ký và bất thường
- DB vẫn lưu history_complete=false. journal-original.json giữ nguyên; journal-reviewed.json riêng có xác nhận người dùng ngày 02/12: không tác động thêm. Không tự sửa DB.
- Tưới tay 30 mL; giờ gốc 19:02:58–19:03:10 ngày 01/12. Người dùng nói nhầm giây, cho phép ghi theo lúc độ ẩm tăng. Mốc bắt đầu dẫn xuất **19:02:45**, là thời điểm mẫu đầu phản ứng; không khẳng định thời gian bắt đầu tưới vật lý chính xác. Mẫu trước 19:02:15 = 5,02611%, mẫu sau = 49,02089%. Cả hai mốc bắt đầu cũ/mới đều nằm trong cùng phút nên không đổi tập cửa sổ.
- Lần tưới trước phiên chưa biết: không suy diễn từ W11. Loại đoạn trước lần tưới đã biết khỏi pipeline có minutes_since_water.
- 16:36:44 ngày 01/12 giảm 5,81 điểm %; người dùng báo không thao tác. Nguyên nhân chưa xác minh. Đoạn này đã nằm ngoài cửa sổ hợp lệ do thiếu lịch sử tưới.
- Sau tưới, khoảng 10:58 ngày 02/12 có giảm khoảng 2,06 điểm % trong 5 phút; chưa xác minh nguyên nhân vật lý. Không vượt ngưỡng chẩn đoán bước nhảy 3 điểm % giữa hai mẫu, giữ lại và công khai giới hạn, không tự quy kết là khô tự nhiên.
- Không ADC=0, không soil/air invalid, không ADC dưới mốc ướt 979; soil ADC 1760–2451. Không đồng nghĩa đã kiểm chứng độ chính xác vật lý cảm biến.
- Đất đầu/cuối 10,31332% / 9,660574%; khoảng 3,916449–49,02089%. Nhiệt 31,4–33,3°C; RH 56,7–71,8%. Ánh sáng 680–4095 ADC; 141 mẫu bão hòa (4,94%).
- Toàn bộ mẫu OFF, bơm tắt; không command/pump-event trong phiên. Tưới tay xác minh qua nhật ký và lời người dùng, không qua event bơm.

## 4. Cửa sổ và cách xử lý
- Giữ nguyên raw; không nội suy/làm mượt. Gộp trung vị phút UTC đã đóng theo pipeline hiện có. Lịch sử 15 phút; toàn đường đến nhãn phải đầy đủ và không đi xuyên tưới.
- 1.428 phút, 288 phút không đủ điều kiện (các lý do có chồng lấp: 287 phút thiếu lịch sử tưới trước đó, 2 phút tưới, 1 phút biên phiên).
- Nhật ký DB gốc: 0/0 cửa sổ do chưa đối soát. Nhật ký dẫn xuất đã xác nhận: **1.095/1.065** cho 30/60 phút. Loại 333/363 trên 1.428 mốc ứng viên; xem window-ledger từng horizon.
- Mốc dự báo đầu 19:19 ngày 01/12, nhãn cuối 14:03 ngày 02/12. Đoạn trước tưới được giữ trong raw nhưng không dùng đánh giá.
- Phân tích phụ loại ánh sáng bão hòa trong lịch sử đầu vào: 1.027/997 cửa sổ; không dùng để lựa mô hình thuận lợi hơn.

## 5. So sánh mô hình đóng băng từ W10
12 artifact và đầu vào huấn luyện đã đối chiếu SHA256; nhãn fit cuối 19:12 ngày 28/11, trước W11-R1. Không fit lại, không chạm W12. Các mô hình cùng tập cửa sổ. Đơn vị MAE/RMSE/Bias: điểm phần trăm; Bias = dự báo − thực tế.

| Horizon | Mô hình | N | MAE | RMSE | Bias | Cải thiện MAE |
|---|---|---:|---:|---:|---:|---:|
| 30 | persistence | 1095 | 0.4664 | 0.7319 | 0.4110 | 0.00% |
| 30 | linear_extrapolation_15min | 1095 | 0.7729 | 1.5350 | -0.1642 | -65.74% |
| 30 | ridge_control | 1095 | 0.3909 | 0.6455 | 0.2815 | 16.17% |
| 30 | random_forest_control | 1095 | 0.4879 | 0.7285 | 0.4404 | -4.61% |
| 30 | hist_gradient_boosting_control | 1095 | 0.4765 | 0.7040 | 0.4149 | -2.18% |
| 30 | ridge_light | 1095 | 0.3850 | 0.6416 | 0.2451 | 17.45% |
| 30 | random_forest_light | 1095 | 0.4877 | 0.7432 | 0.4413 | -4.58% |
| 30 | hist_gradient_boosting_light | 1095 | 0.4699 | 0.7033 | 0.4093 | -0.75% |
| 60 | persistence | 1065 | 0.8154 | 1.1890 | 0.8032 | 0.00% |
| 60 | linear_extrapolation_15min | 1065 | 1.4379 | 3.0122 | -0.3637 | -76.34% |
| 60 | ridge_control | 1065 | 0.6577 | 0.9784 | 0.6355 | 19.34% |
| 60 | random_forest_control | 1065 | 0.9801 | 1.3189 | 0.9769 | -20.20% |
| 60 | hist_gradient_boosting_control | 1065 | 0.9534 | 1.1875 | 0.9468 | -16.92% |
| 60 | ridge_light | 1065 | 0.5874 | 0.9268 | 0.5231 | 27.96% |
| 60 | random_forest_light | 1065 | 0.9790 | 1.3161 | 0.9759 | -20.06% |
| 60 | hist_gradient_boosting_light | 1065 | 0.9543 | 1.1864 | 0.9438 | -17.03% |

## 6. Tính ổn định và quyết định
Ridge có ánh sáng tốt nhất tổng thể: MAE cải thiện 17,45%/27,96%, RMSE cũng giảm. Tuy nhiên chia tuần tự thành ba khối bằng số cửa sổ cho thấy cải thiện MAE: 30 phút = −14,15%, +28,03%, +34,00%; 60 phút = −26,02%, +46,58%, +47,56%. Đây là kiểm tra chẩn đoán sau đánh giá, không phải ba chu kỳ tưới độc lập.
Các cửa sổ chồng lấp mạnh; 1.095 cửa sổ không tương đương 1.095 thí nghiệm độc lập. Một chu kỳ sạch hơn chưa chứng minh tính ổn định giữa các chu kỳ. Các kiểm tra W11 trước đây là chẩn đoán có điều kiện do lịch sử và di chuyển đầu dò, không gộp thành bằng chứng test cuối.
Giữ Ridge-light là ứng viên dẫn đầu để nghiên cứu; chưa khóa một mô hình đạt tiêu chí ổn định, chưa triển khai. Giữ Persistence, can_trigger_pump=false, SG_AI_COMMANDS_ENABLED=false (giá trị cấu hình snapshot; không xác nhận biến môi trường tiến trình live).

## 7. Việc tiếp theo
Hoàn thành xác minh nguyên nhân bước giảm trước tưới nếu có bằng chứng mới, không sửa ngược dữ liệu. Trước W12, chốt tiêu chí và ứng viên; nếu tiếp tục cải tiến để xử lý giai đoạn đầu sau tưới, phải đánh giá trên validation bổ sung, không đổi chính sách dựa trên kết quả W12. Chưa bắt đầu thu W12 trong tác vụ này.
Bộ dữ liệu W11-R1 được giữ vai trò validation, không đưa vào train của các ứng viên đang báo cáo. Nghiên cứu công khai vẫn là nhánh riêng, chưa trộn hoặc huấn luyện bằng dữ liệu ngoài.

## 8. Tái lập và tệp
Chạy tools/audit_w11_r1.py với snapshot và thư mục đầu ra chưa tồn tại, sau đó tools/report_w11_r1.py. Snapshot chứa phiên/revisions/raw telemetry/pump events/commands. Các tệp prediction, metrics, ledger, chất lượng và nhật ký được lưu trong thư mục này; kiểm thử riêng tại tools/tests/test_w11_r1_audit.py. Không sửa firmware/backend/model triển khai hay W01–W11.
