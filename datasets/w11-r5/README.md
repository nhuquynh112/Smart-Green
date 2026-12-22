# W11-R5 — kiểm tra ổn định cảm biến ngày 07/12/2026

## 1. Kết luận
Trong phạm vi 2 giờ kiểm tra, không phát hiện lỗi ADC=0, mẫu invalid, mất sequence, reset trong phiên hoặc bước nhảy đất trên 3 điểm %. Đây là bằng chứng tín hiệu ổn định hơn trong điều kiện kiểm tra, không phải xác nhận độ chính xác tuyệt đối hoặc loại trừ lỗi gián đoạn ở phiên khác.

## 2. Phiên và đối soát
PostgreSQL xác nhận w11-r5 đóng, revision 3, từ **14:04:01 đến 16:06:32 ngày 07/12/2026 UTC+7**, thời lượng **2 giờ 02 phút 31 giây**. Không còn phiên đang thu trong snapshot.
Người dùng xác nhận “khong lam gi het” khi được hỏi về tưới, chạm/chỉnh dây, di chuyển đầu dò/chậu và sự cố nguồn/mạng. Đã lưu bằng chứng và nhật ký đối soát dẫn xuất; bản DB và file gốc không bị sửa. Không suy diễn lần tưới trước phiên.

## 3. Chất lượng đo
- 245 mẫu; mẫu đầu 14:04:25, cuối 16:06:25 (122 phút dữ liệu quan sát). Nhịp trung vị 30s; min/max 29/31s.
- Thiếu sequence: 0; mẫu trùng: 0; một boot_id trong phiên; uptime giảm: 0. Không suy ra thiết bị chưa từng reset trước phiên.
- Đất: ADC 2482–2502, độ ẩm tương đối 0.5875–1.8929%. Đầu/cuối 1.5666% / 1.0444%.
- Thay đổi lớn nhất giữa hai mẫu: 0.9791 điểm %, trung vị 0.1305; không có bước >3 hoặc >5 điểm %.
- Nhiệt độ 32.0–32.3°C; độ ẩm không khí 72.7–77.8%; ánh sáng ADC 1254–3713, không bão hòa 4095.
- Chế độ: {'OFF': 245}; bơm bật trong mẫu: 0; bảng sự kiện bơm 0, lệnh 0. Không có cờ clock/storage fault.

## 4. Ý nghĩa đối với dữ liệu AI
Số đo đất gần mốc khô 2511 của hiệu chuẩn soil-2511-979. Phần trăm này không tương đương VWC và không đủ để tự xác định nhu cầu tưới của cây. Kiểm tra này không kiểm chứng đáp ứng sau tưới hoặc tính ổn định qua đêm.
Nhật ký trước phiên chưa biết và không có lần tưới trong phiên để xác lập lại tuổi tưới: pipeline hiện tại có minutes_since_water nên **0 cửa sổ AI đầy đủ ở cả 30/60 phút**. Đây là thiếu thông tin lịch sử, không phải kết luận 245 mẫu đo bị lỗi. Giữ raw cho kiểm tra cảm biến; không gán một mốc tưới giả để mở khóa cửa sổ.
Không huấn luyện, chấm/chọn mô hình hay gộp phiên này vào W12. Kết quả v4 chưa đạt không thay đổi chỉ vì tín hiệu R5 ổn định.

## 5. Bước tiếp theo
Không cần thu lại một phiên 2 giờ tương tự ngay. Giữ nguyên đầu dò/hiệu chuẩn, chăm cây bình thường và ghi nhật ký nếu tưới. Chưa khẳng định lỗi cũ đã được sửa hoặc quy toàn bộ lỗi AI cho cảm biến.
Nếu tiếp tục nghiên cứu, bước cần thiết là kiểm chứng đáp ứng ở điều kiện ẩm khác khi có lần tưới chăm cây thực tế, ghi lượng nước/thời gian và không tác động đầu dò. Cần lập phạm vi và tiêu chí trước phiên tiếp theo; chưa mở W12 hoặc thay mô hình triển khai. Không cần thử chạm dây có chủ đích để tạo lỗi.

## 6. Bảo toàn và tái lập
Snapshot giao dịch chỉ đọc, telemetry gốc/chuẩn hóa, phiên/revisions, sự kiện thiết bị, nhật ký gốc và bản đối soát dẫn xuất được lưu riêng. manifest.json lưu SHA256; ZIP sao lưu kiểm tra CRC. tools/audit_w11_r5.py tái lập từ snapshot. Không đổi firmware/backend/model/bơm, can_trigger_pump=false.
