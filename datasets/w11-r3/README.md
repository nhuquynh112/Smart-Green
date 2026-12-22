# W11-R3 — kiểm định và lưu dữ liệu, 04/12/2026

## A. Trạng thái: CẦN XÁC MINH cho AI, đã đóng và sao lưu
Đã đối chiếu lại PostgreSQL sau khi Docker khởi động. Session `716106fbaf31811d0e79098ed5a8ade5`, revision 4, active=0. Không còn phiên đang thu của garden-01. Bản xuất mới khớp chính xác 1.204 hàng telemetry đã kiểm định. Giữ nguyên dữ liệu gốc.

## B. Số mẫu và thời lượng
- Phiên: 08:58:25–19:00:00 ngày 04/12/2026, UTC+7; **10 giờ 01 phút 35 giây**.
- Dữ liệu đo: 08:58:27–18:59:59; **10 giờ 01 phút 32 giây**, 1.204 mẫu.
- Median khoảng đo 30 giây. Không gap >90 giây trong khoảng quan sát; không trùng boot_id/sample_seq; một boot_id. Không suy diễn “không thiếu bất kỳ mẫu nào” từ ngưỡng gap này.
- Hiệu chuẩn `soil-2511-979`.

## C. Lỗi và bằng chứng thao tác
36 mẫu đất không hợp lệ, chiếm **2,99%**, từ 16:13:59 đến 16:31:29. Người dùng xác nhận chỉ chạm dây, không di chuyển đầu dò. Khoảng lỗi không phải giờ bắt đầu/kết thúc thao tác chính xác.

Bản dẫn xuất cách ly các phút 16:13–16:41 (đến trước 16:42), gồm lỗi và khoảng đệm phục hồi 10 phút sau phút lỗi cuối. Đây là lựa chọn bảo thủ cho kiểm định, không khẳng định phần cứng hồi phục chính xác lúc 16:42. Không nội suy hoặc làm mượt qua lỗi.

Người dùng xác nhận không tưới trong phiên. PostgreSQL không có command hoặc watering_event trong khoảng phiên; tất cả mẫu bơm OFF. Lần tưới gần nhất **trước phiên** vẫn chưa xác định. `history_complete=false` được giữ nguyên; không tự đánh dấu đối soát.

## D. Cửa sổ 30/60 phút
Lịch sử 15 phút, nhãn sau 30/60 phút, kiểm tra liên tục toàn bộ support; median một phút. Bỏ phút đầu không đầy đủ và mọi cửa sổ chạm đoạn cách ly.

| Horizon | Cửa sổ đạt kiểm tra cảm biến | Loại do lỗi/đệm/phút không đầy đủ | Loại do biên | Đủ điều kiện pipeline hiện tại |
|---|---:|---:|---:|---:|
| 30 phút | 482 | 75 | 45 | 0 |
| 60 phút | 422 | 105 | 75 | 0 |

Không đồng nhất “0 đủ điều kiện pipeline” với “toàn bộ dữ liệu hỏng”. Pipeline hiện tại yêu cầu đối soát và thời gian từ lần tưới gần nhất; cả hai chưa đầy đủ. Các cửa sổ cảm biến chỉ là khả năng sử dụng cho thiết kế không cần đặc trưng lịch sử tưới, chưa phải mẫu validation được chấp nhận.

## E. Vai trò AI
R3 có thể bổ sung đoạn khô tự nhiên sau khi hoàn thiện nhật ký, nhưng không kiểm tra được phản ứng đầu chu kỳ tưới vì không tưới trong phiên. Chưa đánh giá/chọn mô hình trên R3. Chưa có bằng chứng khóa cấu hình ứng viên mới trước R3, nên không gọi đây là kiểm thử độc lập cuối. Không đưa vào train hay thay Persistence, giữ can_trigger_pump=false và không mở W12.

## F. Những việc còn thiếu
1. Xác nhận lần tưới thực tế gần nhất trước 08:58:25 ngày 04/12. Không tự lấy lần tưới R2 nếu chưa biết có tưới thêm giữa hai phiên hay không.
2. Nếu còn sự cố khác chưa kể, bổ sung nhật ký. Không cần bật lại thiết bị để hoàn tất phiên này.
3. Khóa ứng viên/quy trình trước phiên validation tiếp theo; không thu thêm chỉ để tăng số hàng. Cần chu kỳ có tưới thực tế khi cây cần, đầu dò cố định và ghi lượng/giờ tưới.

## G. Tệp và xác minh
- `database-snapshot.json`: bản chụp PostgreSQL chỉ đọc mới; session, revisions, telemetry, commands, watering_events và active_sessions.
- `telemetry-raw.jsonl`, `telemetry.jsonl`: raw và schema chuẩn hóa.
- `journal-original.json`, `session.json`, `revisions.json`: nhật ký và lịch sử chỉnh sửa, không giả định prior watering.
- `minutes-strict.csv`: đầu ra pipeline hiện tại; `minutes-sensor-only.csv`: kiểm tra cảm biến riêng, không bịa water-age.
- `window-ledger-30.csv`, `window-ledger-60.csv`: lý do loại theo từng mốc; `quality.json`, `provenance.json`, `manifest.json`.
- Script `tools/audit_w11_r3.py` tái lập kiểm định từ bản chụp trước đóng và readback đóng phiên. Bước đối chiếu live bổ sung đã kiểm tra khớp từng hàng và session; provenance ghi riêng nguồn này.

Kiểm tra: tổng ledger mỗi horizon = 602 phút; cửa sổ giữ lại không cắt qua lỗi/đệm; raw đối chiếu PostgreSQL khớp; manifest SHA256 và ZIP CRC kiểm tra đạt. Không thực hiện huấn luyện trong lượt này.
