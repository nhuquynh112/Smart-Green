# Bước 1 — Hồ sơ bằng chứng và CSV gửi thầy

Bộ này chuẩn bị dữ liệu và biểu đồ phục vụ bổ sung báo cáo. Các thông tin vật lý, nghiệm thu và phân công chưa được người thực nghiệm xác nhận vẫn để trạng thái thiếu. Chưa sửa tóm tắt hoặc sắp xếp lại chương 6 trong bước này.

## Những phần đã có

- Bốn CSV dự báo v4 nguyên bản: W11-R1 và W11-R4, mỗi phiên có chân trời 30 và 60 phút. Tệp nằm trong `csv-goc/`, giữ tên khóa R1/R4 như nguồn.
- Hai hình `du-bao-W11-R1.png`, `du-bao-W11-R4.png`, mỗi hình gồm hai chân trời. Giữ toàn bộ cửa sổ hợp lệ, không chỉ lấy đoạn thuận lợi, không nội suy qua khoảng thiếu.
- Metrics, protocol, quyết định và phân chia tập gốc để thầy đối chiếu; kiểm tra lại MAE từ dự báo trong `kiem-tra-so-lieu.json`; mã SHA-256 các tệp trong `manifest.json`.
- Mẫu hồ sơ thực nghiệm và nghiệm thu trong `PHIEU_BO_SUNG_BANG_CHUNG.md`.

Nguồn: `artifacts/delta-v4-20261206/` trong dự án Smart-Green. Không huấn luyện lại hoặc đổi mô hình khi tạo bộ này. CSV giữ mọi cột mô hình có sẵn; đường Ridge dùng duy nhất `long_control_a1000_uniform`, tương ứng ứng viên trong bảng v4 của báo cáo.

## Đọc CSV và vẽ đúng thời điểm

| Cột | Ý nghĩa |
|---|---|
| timestamp | Mốc phát dự báo t, thời gian có múi giờ UTC |
| label_time | Mốc kiểm chứng t+h, trễ đúng 30 hoặc 60 phút |
| actual | Nhãn thực đo đã tổng hợp theo pipeline ở t+h |
| persistence | Giữ nguyên mức đất tại t làm dự báo cho t+h |
| long_control_a1000_uniform | Mức đất dự báo bởi Ridge v4, đã cộng lại mức tại t |
| phase | Pha sau tưới tại mốc dự báo theo định nghĩa pipeline |
| session | R1 = W11-R1; R4 = W11-R4 |

Để ba đường so sánh cùng thời điểm, đặt trục x là `label_time` cho cả actual, persistence và Ridge. Khi đổi sang giờ Việt Nam, cộng đúng múi giờ UTC+7; không đổi dữ liệu số. Không đặt actual tại label_time nhưng dự báo tại timestamp trên cùng đồ thị. Đơn vị là phần trăm đất tương đối Smart Garden, không phải độ ẩm thể tích VWC; MAE tính bằng điểm phần trăm.

## Kết quả cần chú thích cạnh biểu đồ

| Phiên | Chân trời | Số cửa sổ | MAE Persistence | MAE Ridge | Cải thiện MAE |
|---|---:|---:|---:|---:|---:|
| W11-R1 | 30 phút | 1050 | 0,4383 | 0,3597 | +17,94% |
| W11-R1 | 60 phút | 1020 | 0,7771 | 0,5730 | +26,26% |
| W11-R4 | 30 phút | 1391 | 0,8433 | 0,9551 | −13,26% |
| W11-R4 | 60 phút | 1361 | 1,5266 | 1,4969 | +1,95% |

W11-R1 minh họa cải thiện tổng thể ở cả hai chân trời. W11-R4 minh họa suy giảm ở 30 phút và cải thiện rất nhỏ ở 60 phút, không nên gọi toàn bộ phiên là mô hình thua. Hai phiên đã được xem trong phát triển; biểu đồ không phải kiểm thử độc lập và không thay kết quả đủ ba chu kỳ. Các pha đầu của W11-R1 vẫn có thể kém dù MAE cả phiên tốt hơn.

## Bằng chứng còn thiếu

Chưa tìm thấy trong hồ sơ đã kiểm tra: tên cây/đất/chậu và độ sâu cắm được xác nhận đầy đủ; ảnh lắp đặt thật; kết quả đo lưu lượng ba lần; ảnh/log đủ nghiệm thu từng ca; bảng phân công được người thực hiện xác nhận; rubric của khoa. Hai sơ đồ trong báo cáo không thay ảnh mạch thật. Xác nhận chung ngày 21/12 cho biết đã thử thực tế ngoại trừ mất Wi-Fi, nhưng chưa đủ để tự gán Đạt cho từng ca.

Người thực nghiệm bổ sung vào phiếu kèm theo và cung cấp ảnh/log gốc. Chỉ sau khi đối chiếu mới đưa kết quả vào báo cáo. Thử bơm có người giám sát; không thay đổi ngưỡng hoặc tắt bảo vệ chỉ để đạt phép thử. W12 tiếp tục ghi chưa kiểm thử độc lập.
