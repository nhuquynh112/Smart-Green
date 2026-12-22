# W11-R6 — phân tích tạm thời, phiên vẫn đang thu

Hoàn tất báo cáo ngày 22/12/2026 (UTC+7). Phạm vi: bản chụp **20:18:45 ngày 20/12 → 22:34:58 ngày 21/12/2026**, dài 26 giờ 16 phút 14 giây. Không lấy thêm dữ liệu live trong lần hoàn tất này. `active=true` tại mốc chụp; người thu xác nhận phiên chưa kết thúc. Không đóng phiên hoặc suy diễn dữ liệu sau mốc chụp.

## Kết luận

Trong bản chụp này, Persistence (dự báo bằng giá trị hiện tại) có MAE tổng thể thấp hơn cả 16 cấu hình Ridge/HGB đã lưu. Đây là đánh giá ngoại tuyến trên một đoạn không tưới, chưa đủ để thay mô hình triển khai hoặc kết luận khả năng điều khiển tưới. Không huấn luyện trên R6, không chỉnh tham số theo R6, không dùng W12. Giữ quyết định dùng Persistence; không thay backend, firmware, mô hình đang chạy hoặc quyền điều khiển bơm.

## Đối soát nhật ký

Người thu đã xác nhận không tưới trong R6. Ngày 22/12 tiếp tục xác nhận: “Không có tác động/sự cố; giờ tưới ước lượng 09–10h”, áp dụng từ đầu phiên đến mốc chụp trên. Lần tưới trước phiên là khoảng 09–10h ngày 20/12; mốc DB 09:30:44 chỉ dùng làm kịch bản giữa, không coi chính xác đến giây. Đã lưu xác nhận riêng, không sửa DB hoặc protocol/kết quả cũ.

DB gốc vẫn có `history_complete=false`, nên pipeline dùng nguyên nhật ký DB tạo **0 cửa sổ đầy đủ**. Kết quả AI bên dưới dùng nhật ký dẫn xuất giả định không có can thiệp; giả định này nay đã được người thu xác nhận cho đúng phạm vi bản chụp. Bất định giờ tưới vẫn được giữ qua ba kịch bản 09:00, 09:30:44 và 10:00. Đây không phải bằng chứng lịch sử DB đã tự hoàn thiện.

## Chất lượng dữ liệu

- 3.152 mẫu, một boot ID, cùng hiệu chuẩn `soil-2511-979`; nhịp 29–31 giây, trung vị 30 giây.
- Không mất sequence, trùng mẫu, timestamp lùi, uptime giảm, ADC=0 hoặc mẫu soil/air invalid; không khoảng trống trên 90 giây, không cờ lỗi clock/storage.
- Độ ẩm đất tương đối 37,72846–41,25327%; đầu 38,12011%, cuối 38,25065%. Chênh đầu–cuối +0,13054 điểm %, không phải đường khô dần đơn điệu. Bước lớn nhất giữa hai mẫu 2,08877 điểm %; không bước trên 3 điểm %.
- Nhiệt độ 30,5–32,7°C; RH 53,4–73,5%; ánh sáng ADC 461–4095, **1.641/3.152 mẫu (52,06%) bão hòa**. Không diễn giải ADC thành lux; bão hòa vẫn được giữ theo tiêu chí nghiên cứu trước. Các mô hình control/VPD ở đây không dùng ADC ánh sáng làm đầu vào, nhưng có yêu cầu dữ liệu ánh sáng hợp lệ để giữ cùng tập so sánh.
- Tất cả mẫu ở chế độ OFF, không mẫu pump-on, không sự kiện bơm/lệnh trong snapshot. Tưới tay được đối soát bằng xác nhận của người thu.

Dữ liệu không xuất hiện các lỗi vừa liệt kê trong phạm vi này; chưa chứng minh độ chính xác tuyệt đối của cảm biến. Phần trăm đất là thang hiệu chuẩn tương đối, không phải VWC và không đủ để suy ra cây cần tưới.

## Phương pháp và kết quả AI

Chấm 16 mô hình đóng băng thuộc fold R4 của nghiên cứu history/VPD: 2 loại mô hình × 2 bộ đặc trưng × 2 độ dài lịch sử × 2 chân trời. “Fold R4” là các mô hình từng dùng để đánh giá R4, không có nghĩa huấn luyện trên R4. Nhãn huấn luyện cuối cùng là 18:59 ngày 04/12/2026 UTC+7, trước R6. Không fit thêm. Dùng trung vị phút đã đóng, không nội suy, nhãn tương lai nằm hoàn toàn trước cutoff.

So sánh chính dùng cùng timestamp đủ lịch sử 60 phút: **1.485 cửa sổ dự báo 30 phút**, **1.455 cửa sổ dự báo 60 phút**. Lịch sử 15 phút có thêm 45 cửa sổ sớm ở mỗi chân trời; điểm all/extra15 nằm trong metrics.csv. Các cửa sổ chồng lấn, không được coi là hàng nghìn chu kỳ độc lập.

MAE/RMSE/Bias tính bằng điểm phần trăm trên thang cảm biến; nhỏ hơn tốt hơn với MAE/RMSE. Bias = dự báo − thực đo; skill = 100 × (1 − MAE mô hình / MAE Persistence), âm là kém hơn. Bảng dùng kịch bản tham chiếu 09:30:44:

| Dự báo (phút) | Lịch sử (phút) | Mô hình | MAE | RMSE | Bias | Skill (%) |
|---:|---:|---|---:|---:|---:|---:|
| 30 | 15 | persistence | 0.1987 | 0.2705 | +0.0210 | +0.00 |
| 30 | 15 | ridge_control | 0.5435 | 0.6231 | -0.5232 | -173.46 |
| 30 | 15 | ridge_vpd | 0.5453 | 0.6286 | -0.5234 | -174.37 |
| 30 | 15 | hgb_control | 0.3507 | 0.4343 | -0.3058 | -76.47 |
| 30 | 15 | hgb_vpd | 0.3564 | 0.4385 | -0.3132 | -79.31 |
| 30 | 60 | persistence | 0.1987 | 0.2705 | +0.0210 | +0.00 |
| 30 | 60 | ridge_control | 0.4823 | 0.5551 | -0.4578 | -142.68 |
| 30 | 60 | ridge_vpd | 0.4954 | 0.5734 | -0.4701 | -149.24 |
| 30 | 60 | hgb_control | 0.3453 | 0.4244 | -0.2953 | -73.76 |
| 30 | 60 | hgb_vpd | 0.3550 | 0.4342 | -0.3035 | -78.64 |
| 60 | 15 | persistence | 0.2471 | 0.3271 | +0.0409 | +0.00 |
| 60 | 15 | ridge_control | 1.0266 | 1.1349 | -1.0153 | -315.46 |
| 60 | 15 | ridge_vpd | 1.0271 | 1.1424 | -1.0126 | -315.67 |
| 60 | 15 | hgb_control | 0.7122 | 0.8448 | -0.6416 | -188.21 |
| 60 | 15 | hgb_vpd | 0.6984 | 0.8364 | -0.6791 | -182.65 |
| 60 | 60 | persistence | 0.2471 | 0.3271 | +0.0409 | +0.00 |
| 60 | 60 | ridge_control | 0.8772 | 0.9684 | -0.8650 | -254.99 |
| 60 | 60 | ridge_vpd | 0.8904 | 0.9882 | -0.8766 | -260.35 |
| 60 | 60 | hgb_control | 0.6558 | 0.7662 | -0.6185 | -165.40 |
| 60 | 60 | hgb_vpd | 0.6566 | 0.7675 | -0.6234 | -165.70 |

Lịch sử 60 phút có sai số thấp hơn 15 phút với các mô hình học trên cùng tập timestamp, nhưng vẫn kém Persistence. So sánh này không tách riêng tác dụng của đặc trưng vì các mô hình lịch sử 15/60 phút đã được huấn luyện trên lượng hàng khác nhau.

VPD không đem lại cải thiện nhất quán: với lịch sử 60 phút, thêm VPD làm MAE cao hơn ở cả Ridge/HGB và cả hai chân trời. Ở lịch sử 15 phút, HGB+VPD có cải thiện nhỏ tại 60 phút nhưng vẫn kém Persistence. Các mô hình học đều có bias âm tổng thể, tức dự báo độ ẩm thấp hơn thực đo. Điều này phù hợp với xu hướng dự báo khô nhanh quá mức trên đoạn dữ liệu này; chưa xác định được nguyên nhân vật lý chỉ từ sai số.

## Độ nhạy và các đoạn thời gian

Thay giờ tưới trong khoảng người thu xác nhận không đảo ngược kết luận: trên tập timestamp chung, cả 16 cấu hình đều kém Persistence trong cả ba kịch bản. Chênh MAE lớn nhất giữa các kịch bản dưới 0,004 điểm %. Đây là kiểm tra ba mốc đại diện, không phải chứng minh cho mọi thời điểm liên tục trong khoảng.

Các khối 6 giờ tính từ đầu phiên chỉ để mô tả. Với lịch sử 60 phút, HGB control dự báo 30 phút tốt hơn Persistence khoảng 1,65% ở khối đầu nhưng kém trong ba khối giữa. Khối cuối chỉ có 105/75 cửa sổ (30/60 phút), HGB có lợi thế khoảng 12–13% / 43–44%. Không chọn đoạn cuối để tuyên bố thành công; kết quả tổng thể vẫn kém, các khối không phải chu kỳ độc lập.

Toàn bộ dữ liệu quan sát thuộc pha hơn 6 giờ sau tưới (phiên bắt đầu khoảng 10–11 giờ sau lần tưới trước). R6 hiện không kiểm chứng pha ngay sau tưới hoặc đáp ứng trước/sau một lần tưới mới. Độ ổn định quan sát được cũng không giải thích duy nhất vì sao mô hình học thua.

## Kiểm chứng và bước tiếp theo

Tái chạy evaluator vào thư mục tạm và so byte các file chất lượng, metrics, số cửa sổ, dữ liệu phút và 12 file dự báo. Kiểm tra hash snapshot, 16 mô hình và evaluator theo protocol gốc. Kết quả: 16 tệp tái lập khớp từng byte, hash nguồn giữ nguyên; 7/7 kiểm thử history/VPD đạt. Chi tiết lưu ở `verification-20261222.json`. Các kiểm thử bao gồm tính nhân quả, cửa sổ qua tưới/khoảng thiếu và phân tách lịch sử.

Tiếp tục thu theo diễn biến thật, giữ nhật ký về tưới/tác động/sự cố. Khi có lần đánh giá tiếp theo, tạo snapshot mới với cutoff mới, không ghi đè bản này. Khi người thu kết thúc phiên, kiểm định toàn bộ phiên trước khi đưa vào nghiên cứu tiếp. Các lần chấm R6 sau đã có thông tin từ lần này nên không coi là kiểm thử mù mới. Không tự mở hoặc dùng W12 để chỉnh tham số.

## Tệp liên quan

- Dữ liệu và toàn bộ chỉ số: `artifacts/w11-r6-interim-20261221/`.
- Xác nhận: `user-confirmation-20261222.json`; phụ lục đối soát: `review-addendum-20261222.json` trong thư mục artifacts trên.
- Mã đánh giá: `tools/evaluate_r6_interim_20261221.py` (giữ nguyên).
- Protocol và completion cũ được giữ nguyên để thể hiện trạng thái khi đánh giá lần đầu; đọc cùng phụ lục ngày 22/12.
