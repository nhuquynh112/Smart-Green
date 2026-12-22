# Kế hoạch khóa đánh giá R6 — 22/12/2026

**Cửa sổ cố định: 10:15–16:15 ngày 22/12/2026, giờ Việt Nam (UTC+7).** Đã kiểm tra đồng hồ công cụ lúc 10:11:02 trước khi lập kế hoạch. Mốc 6 giờ sau snapshot 01:09 đã qua, nên chọn một cửa sổ sắp tới; không dùng kết quả để chọn mốc. Chưa đọc dữ liệu thuộc cửa sổ này.

## Phương án giữ nguyên

| Chân trời | Mô hình đã lưu | Lịch sử mô hình | α | Gate |
|---|---|---:|---:|---|
| 30 phút | Ridge control, fold R4 | 15 phút | 0,50 | always |
| 60 phút | Ridge control, fold R4 | 60 phút | 0,75 | always |

Dự báo = Persistence + α × (dự báo AI − Persistence). Gate always trùng mô hình kết hợp, không gọi là một cải tiến mới. Không huấn luyện, chọn lại mô hình/α/ngưỡng hoặc chỉnh preprocessing theo điểm cửa sổ này. Hash của mô hình, lựa chọn và mã liên quan được lưu trong protocol.json.

## Cách chấm đã chốt

- Chụp DB bằng giao dịch chỉ đọc sau **16:15**, kiểm tra dữ liệu thực đã phủ hết mốc. Không đóng R6. Nếu đồng hồ DB/thiết bị bất nhất, ghi rõ và chưa kết luận.
- Phạm vi chính: thời điểm bắt đầu dự báo từ 10:15, nhãn tương lai **trước 16:15**. Tất cả phương án chấm trên cùng timestamp có đủ lịch sử 60 phút; được dùng lịch sử trước 10:15.
- Với đủ dữ liệu, dự báo 30 phút có 330 cửa sổ (10:15–15:44), dự báo 60 phút có 300 cửa sổ (10:15–15:14). Không chấm tương lai chưa thu.
- Báo N, độ phủ, MAE, RMSE, bias, chênh MAE tuyệt đối, skill so với Persistence và tỷ lệ bật AI. MAE/RMSE dùng điểm % cảm biến, không phải VWC.
- Báo cả sáu khối giờ bắt đầu tại 10:15, 11:15, …, 15:15; khối cuối có thể thiếu hoặc không có cửa sổ do nhãn phải nằm trước cutoff. Không bỏ khối thua hoặc diễn giải các khối là chu kỳ độc lập.
- Báo phụ: toàn R6 đến cutoff, mọi cửa sổ mới đủ nhãn từ snapshot trước, cả 16 mô hình gốc và ba mốc giờ tưới đã định. Không chọn mô hình thắng từ các bảng phụ.

## Tiêu chí đọc kết quả

Chỉ gọi là **tín hiệu lợi thế lặp lại trong cùng phiên** nếu cả hai chân trời có MAE tốt hơn Persistence, RMSE không cao hơn, nhật ký đã đối soát và độ phủ đạt ít nhất 80% (264/240 cửa sổ). Đây là ngưỡng độ đầy đủ của lần kiểm tra, không phải chứng minh cỡ mẫu độc lập hoặc thay gate triển khai cũ.

Nếu chỉ một chân trời hoặc vài khối thắng: kết quả hỗn hợp. Nếu không đủ dữ liệu/nhật ký/đồng hồ tin cậy: chưa kết luận, vẫn báo dữ liệu thực có. Nếu baseline MAE=0: không tính skill phần trăm và không tuyên bố skill dương. Không kéo dài hoặc đổi mốc để tìm điểm thắng.

Dù kết quả tốt, đây vẫn là cùng R6 và mô hình đã được phát triển qua nhiều lần xem kết quả. Chưa chứng minh khả năng khái quát sang chu kỳ khác, tiết kiệm nước hoặc đủ điều kiện điều khiển bơm. W12 giữ riêng; Persistence đang chạy không thay đổi.

## Nhật ký và dữ liệu lỗi

Chăm cây bình thường, không cố giữ cây khô. Ghi giờ/lượng nước nếu có và mọi tác động/sự cố. Cần xác nhận cả đoạn đánh giá và lịch sử cần thiết chưa được đối soát; không kéo dài xác nhận trước sang đoạn mới.

Áp dụng các quy tắc chất lượng hiện có; không nội suy, không loại hàng theo sai số mô hình. Cửa sổ qua tưới/khoảng thiếu/biên không hợp lệ phải loại và báo số lượng. Nếu evaluator hiện tại không xử lý được sự kiện phát sinh, dừng chấm phần bị ảnh hưởng và ghi giới hạn; không xóa sự kiện hoặc giả lập nhật ký đầy đủ.

Nếu lấy snapshot muộn hơn 16:15, vẫn cắt nhãn chính trước mốc đã chốt; ghi rõ dữ liệu đến muộn. Dự báo tính ngoại tuyến không được mô tả là đã phát hành trực tiếp trước khi kết quả xảy ra.

## Tệp và trạng thái

Protocol: `artifacts/r6-next-evaluation-20261222/protocol.json`. Manifest đóng băng các tệp nguồn và báo cáo. **Đây là kế hoạch đã lưu, chưa chạy đánh giá và chưa tạo lịch tự động.** Sau cửa sổ, thực hiện khi người dùng yêu cầu. Không cần dừng thu để đánh giá.
