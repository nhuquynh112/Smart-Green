# Kết luận bộ chọn theo xu hướng quá khứ

Ngày 22/12/2026. Hoàn tất hai phần: triển khai bộ chọn dựa hoàn toàn trên lịch sử và chọn ngưỡng ở phiên trước để đánh giá trên phiên sau. Phạm vi R6 vẫn là bản chụp đến 22:34:58 ngày 21/12/2026 (UTC+7), không phải dữ liệu live mới nhất.

## Kết quả

Cả sáu phép chọn (hai chân trời × ba nhóm phiên đánh giá) đều chọn đối chứng **luôn bật mô hình kết hợp**. Tám bộ ngưỡng xu hướng không đem lại MAE trung bình theo chu kỳ tốt hơn đối chứng trên các phiên dùng để chọn. Vì vậy kết quả trên phiên kế tiếp không thay đổi so với nghiên cứu giảm điều chỉnh trước.

| Chân trời | Persistence trên R6 | Phương án được chọn từ lịch sử | Skill so với Persistence |
|---|---:|---:|---:|
| 30 phút | **0,1987** | 0,3120 | −57,01% |
| 60 phút | **0,2471** | 0,6631 | −168,35% |

Đơn vị MAE là điểm phần trăm trên thang cảm biến. Chưa có cải thiện mới và chưa thắng Persistence. Phương án được chọn là always, nên không được gọi kết quả là bộ chọn xu hướng đã hoạt động thành công. Không ép chọn một ngưỡng khác sau khi xem điểm R6.

## Điều đã kiểm tra

- Mức giảm trong 15/60 phút và tổng dao động đều chỉ dùng các phút từ t−history đến t, theo thời điểm phút đã đóng của pipeline hiện tại.
- Có tám bộ ngưỡng: mức giảm 0,1/0,3 điểm %, độ nhất quán 0,25/0,5; thêm always và never để tránh ép một bộ chọn không hữu ích.
- Với gate xu hướng, điều chỉnh AI phải hướng giảm và phù hợp với mức giảm quá khứ. Mất phút, dữ liệu invalid, thay phiên/hiệu chuẩn hoặc đi qua sự kiện tưới sẽ quay về Persistence. Always là đối chứng trên các cửa sổ dự báo đã hợp lệ, không phải quy tắc an toàn triển khai.
- Cấu hình mô hình, α và gate đều được chọn bằng dữ liệu các nhóm chu kỳ trước. R2/R3 được giữ cùng một nhóm; không trộn ngẫu nhiên các cửa sổ giữa train/test.
- Hàng gate tắt không bị bỏ khỏi sai số tổng thể. Trọng số chọn là trung bình đều theo chu kỳ, không để phiên nhiều hàng lấn át chỉ vì dài hơn.
- Với lựa chọn cho R6, gate xu hướng tốt nhất trên lịch sử có MAE tương đối 0,9855/0,9588 (30/60 phút); always là 0,9333/0,8621. Gate xu hướng tương ứng chỉ bật trung bình khoảng 4,28%/7,21% cửa sổ của các nhóm hiệu chỉnh. Đây là thống kê trên lịch sử, không phải điểm test R6.
- Ba mốc giờ tưới R6 được chấm cùng lựa chọn đã cố định; không chọn lại bằng kịch bản cho điểm đẹp nhất.

## Giới hạn và quyết định

Nghiên cứu có tính nhân quả ở cấp đầu vào và tách thời gian khi chọn tham số, nhưng vẫn là phát triển hồi cứu: đã xem kết quả các phiên và R6 trong những nghiên cứu trước. Chọn mô hình/α rồi chọn gate trên cùng các phiên hiệu chỉnh cũng không phải nested validation. Số nhóm chu kỳ còn ít, các cửa sổ phút chồng lấn; không suy diễn ý nghĩa thống kê hoặc lợi ích tiết kiệm nước.

Kết luận chỉ áp dụng cho bộ quy tắc, lưới ngưỡng và mô hình đã thử; không chứng minh mọi bộ chọn đều vô ích. Tuy nhiên, chưa có cơ sở để thêm liên tục ngưỡng nhằm tìm kết quả thắng trên R6. Giữ Persistence, không tích hợp gate vào backend và không thay quyền điều khiển bơm. W12 chưa dùng; phiên R6 không bị đóng.

Bước có giá trị tiếp theo là hoàn tất và đối soát toàn phiên R6, rồi tăng số chu kỳ chăm cây thực có nhật ký để đánh giá khả năng khái quát. Nếu thiết kế thêm gate, phải ghi rõ giả thuyết và giới hạn tìm kiếm trước khi xem kết quả mới.

## Kiểm chứng và tệp

7 kiểm thử đạt: thay dữ liệu tương lai không đổi tín hiệu; xử lý thiếu/invalid/qua tưới/qua biên phiên; phân biệt xu hướng đều và dao động; tín hiệu hằng hoặc thiếu quay về baseline; chọn chỉ theo phiên trước và trọng số chu kỳ; tính đầy đủ hàng gate tắt; giữ đúng tập timestamp R6.

Tái lập vào thư mục tạm để đối chiếu từng byte 7 tệp kết quả và báo cáo tự sinh; chi tiết trong `artifacts/causal-gate-20261222/verification.json`. Hash nguồn được kiểm tra trước và sau nghiên cứu.

- [Phương pháp và bảng điểm đầy đủ](README.md).
- Mã: `tools/study_causal_gate_20261222.py`.
- Kiểm thử: `tools/tests/test_causal_gate.py`.
- Protocol, bảng xếp hạng ngưỡng, tín hiệu quá khứ, dự báo và metrics: `artifacts/causal-gate-20261222/`.
