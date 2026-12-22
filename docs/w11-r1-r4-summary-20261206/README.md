# Tổng hợp thực nghiệm W11-R1–R4 — 06/12/2026

## 1. Kết luận chính
Chưa có bằng chứng mô hình học máy thắng Persistence ổn định qua các chu kỳ. R1 có tín hiệu tốt cho Ridge; R2 bộc lộ sai số giai đoạn sớm; R3 thuận lợi cho HGB trong đoạn khô muộn; R4 không lặp lại lợi thế HGB. Không thay mô hình triển khai.

## 2. Dữ liệu và tính độc lập
Các nhật ký dẫn xuất đã có xác nhận của người dùng; không đồng nghĩa cờ đối soát PostgreSQL đã được sửa. Dữ liệu gốc không thay đổi. Đơn vị đất là phần trăm tương đối theo soil-2511-979, không phải VWC.

| Phiên | Mẫu gốc | Cửa sổ hậu tưới 30/60 | Vấn đề chính |
|---|---:|---:|---|
| R1 | 2856 | 1095 / 1065 | Không biết lần tưới trước phiên; chỉ dùng hậu tưới; mốc giây phản ứng không chứng minh giờ tưới chính xác |
| R2 | 2507 | 841 / 781 | Thiếu 230 sequence do mất mạng; loại cửa sổ qua khoảng trống |
| R3 | 1204 | 482 / 422 | 36 mẫu lỗi đất do chạm dây; cách ly và đệm phục hồi; không tưới mới |
| R4 | 2974 | 1436 / 1406 | Không ADC=0/gap lớn; ánh sáng bão hòa 55,08%; thiếu lịch sử trước phiên |

Tổng 9,541 mẫu gốc; 3,854/3,674 cửa sổ hậu tưới được đánh giá. Đây là cửa sổ chồng lấn, không phải từng thí nghiệm độc lập.
R2 trước tưới có thêm 274/244 cửa sổ hợp lệ, nhưng thuộc chu kỳ R1 nên không đưa vào bảng so sánh hậu tưới. R3 tiếp tục chu kỳ R2: bốn phiên chỉ đại diện ba chu kỳ có tưới ghi nhận, không coi R3 là chu kỳ thứ tư. Không nội suy qua sự cố.

## 3. Phương pháp tổng hợp
Chấm cùng 12 artifact W10 đã kiểm tra checksum, không fit lại. Cùng lưới phút, 15 phút lịch sử, toàn đường đến nhãn hợp lệ; tất cả mô hình trên cùng tập cửa sổ từng phiên/horizon. Đã tái lập actual, Persistence và Ridge-light khớp các tệp dự báo đã công bố. Bổ sung điểm RF/HGB cho R2 chỉ là chẩn đoán hồi cứu, không sửa kết luận prospective ban đầu.

## 4. Kết quả tổng thể theo phiên
MAE/RMSE/Bias: điểm phần trăm; Bias = dự báo − thực tế; cải thiện MAE dương là tốt hơn. Bảng đầy đủ 7 phương án trong metrics.csv.

| Phiên | Phút | Mô hình | N | MAE | RMSE | Bias | Cải thiện MAE % |
|---|---:|---|---:|---:|---:|---:|---:|
| R1 | 30 | persistence | 1095 | 0.4664 | 0.7319 | 0.4110 | 0.00 |
| R1 | 30 | ridge_light | 1095 | 0.3850 | 0.6416 | 0.2451 | 17.45 |
| R1 | 30 | hist_gradient_boosting_light | 1095 | 0.4699 | 0.7033 | 0.4093 | -0.75 |
| R1 | 60 | persistence | 1065 | 0.8154 | 1.1890 | 0.8032 | 0.00 |
| R1 | 60 | ridge_light | 1065 | 0.5874 | 0.9268 | 0.5231 | 27.96 |
| R1 | 60 | hist_gradient_boosting_light | 1065 | 0.9543 | 1.1864 | 0.9438 | -17.03 |
| R2 | 30 | persistence | 841 | 0.4091 | 0.6761 | 0.3401 | 0.00 |
| R2 | 30 | ridge_light | 841 | 0.3971 | 0.6220 | 0.2114 | 2.94 |
| R2 | 30 | hist_gradient_boosting_light | 841 | 0.4702 | 0.6806 | 0.4398 | -14.92 |
| R2 | 60 | persistence | 781 | 0.6860 | 1.0871 | 0.6426 | 0.00 |
| R2 | 60 | ridge_light | 781 | 0.6564 | 0.9375 | 0.4538 | 4.32 |
| R2 | 60 | hist_gradient_boosting_light | 781 | 1.0232 | 1.1921 | 1.0028 | -49.16 |
| R3 | 30 | persistence | 482 | 0.3020 | 0.3942 | 0.1142 | 0.00 |
| R3 | 30 | ridge_light | 482 | 0.4277 | 0.5067 | -0.3195 | -41.63 |
| R3 | 30 | hist_gradient_boosting_light | 482 | 0.2718 | 0.3492 | -0.0625 | 10.00 |
| R3 | 60 | persistence | 422 | 0.4096 | 0.5120 | 0.2537 | 0.00 |
| R3 | 60 | ridge_light | 422 | 0.6647 | 0.7515 | -0.6038 | -62.30 |
| R3 | 60 | hist_gradient_boosting_light | 422 | 0.2939 | 0.3786 | 0.0027 | 28.24 |
| R4 | 30 | persistence | 1436 | 0.8370 | 1.5264 | 0.2094 | 0.00 |
| R4 | 30 | ridge_light | 1436 | 0.9844 | 1.5135 | 0.4064 | -17.61 |
| R4 | 30 | hist_gradient_boosting_light | 1436 | 1.0428 | 1.6246 | 0.5501 | -24.59 |
| R4 | 60 | persistence | 1406 | 1.5179 | 2.4328 | 0.4621 | 0.00 |
| R4 | 60 | ridge_light | 1406 | 1.7023 | 2.2789 | 0.9209 | -12.15 |
| R4 | 60 | hist_gradient_boosting_light | 1406 | 1.9313 | 2.6284 | 1.2391 | -27.23 |

## 5. Tính ổn định từng giai đoạn
Phân pha theo thời điểm đầu dự báo và số phút từ cuối tưới; mục tiêu có thể nằm ở pha kế tiếp. R3 chỉ có pha sau 6 giờ, không chứng minh năng lực ngay sau tưới.

| Phiên | Phút | Pha | N | Ridge-light cải thiện % | HGB-light cải thiện % |
|---|---:|---|---:|---:|---:|
| R1 | 30 | 0-2h | 104 | -21.28 | -0.52 |
| R1 | 30 | 2-6h | 240 | -10.25 | -6.66 |
| R1 | 30 | over6h | 751 | 32.22 | 0.68 |
| R1 | 60 | 0-2h | 104 | -12.96 | -0.41 |
| R1 | 60 | 2-6h | 240 | -41.11 | -58.89 |
| R1 | 60 | over6h | 721 | 47.08 | -12.76 |
| R2 | 30 | 0-2h | 104 | -30.87 | -19.22 |
| R2 | 30 | 2-6h | 240 | -18.63 | -63.69 |
| R2 | 30 | over6h | 497 | 16.98 | -2.22 |
| R2 | 60 | 0-2h | 104 | -41.08 | -57.75 |
| R2 | 60 | 2-6h | 240 | -40.59 | -211.96 |
| R2 | 60 | over6h | 437 | 23.84 | -14.93 |
| R3 | 30 | over6h | 482 | -41.63 | 10.00 |
| R3 | 60 | over6h | 422 | -62.30 | 28.24 |
| R4 | 30 | 0-2h | 104 | 50.80 | 23.96 |
| R4 | 30 | 2-6h | 240 | 10.80 | 11.15 |
| R4 | 30 | over6h | 1092 | -27.76 | -34.67 |
| R4 | 60 | 0-2h | 104 | 62.07 | 33.15 |
| R4 | 60 | 2-6h | 240 | 13.50 | 10.50 |
| R4 | 60 | over6h | 1062 | -22.22 | -38.38 |

## 6. Những gì đã thử và giới hạn
- ΔSoil v2 thêm đặc trưng thời gian sau tưới/tương tác; v3 thử cân bằng chu kỳ–pha và target tương đối. Có cải thiện điểm tổng ở R1/R2 nhưng chưa đạt tính ổn định theo pha. Đây là các mô hình khác, có lượt fit bổ sung R1 khi đánh giá R2; không gộp điểm với bảng W10 như cùng một mô hình.
- Pilot dữ liệu công khai dùng lưới 3 phút và lịch sử 60 phút, khác bộ cửa sổ ở đây. Các nhánh public/mixed đều kém Persistence trên lượt pilot đã báo cáo; chưa có lý do ưu tiên trộn thêm dữ liệu ngoài để triển khai.
- Ánh sáng bão hòa, thay đổi điều kiện giữa ngày/đêm, nhiễu tín hiệu và ít chu kỳ là các giới hạn. Chưa chứng minh yếu tố nào là nguyên nhân duy nhất. Không có cờ lỗi không đồng nghĩa cảm biến đúng vật lý.
- Kết quả cùng horizon chồng lấn mạnh; không tính khoảng tin cậy giả định mỗi cửa sổ độc lập. cycle-metrics.csv gộp R2/R3 theo chu kỳ để tránh đếm đôi số chu kỳ.
- R1–R4 đã được xem và dùng để phát triển ý tưởng; không còn là tập kiểm thử độc lập cuối. R2 có đánh giá Ridge theo protocol trước phiên; các so sánh hồi cứu mới không được gắn nhãn prospective. Chưa tìm thấy khóa lựa chọn riêng trước R4.

## 7. Kế hoạch cải thiện đề xuất, chưa huấn luyện trong bản tổng hợp
1. Ưu tiên dữ liệu nội bộ và đặc trưng ổn định: ΔSoil với xu hướng dài hơn, thời gian sau tưới, nhiệt/RH; ánh sáng là ablation có/không, không diễn giải ADC thành lux.
2. Ghi trước một thí nghiệm giới hạn: Ridge dự báo delta với regularization; so với Persistence và bộ đặc trưng hiện tại. Kiểm tra thêm giới hạn trọng số chu kỳ, không thêm quy tắc chọn mô hình theo pha chỉ vì thấy đoạn đó thắng.
3. Chia forward theo chu kỳ: không chia R2/R3 thành train và validation. Nếu dùng R1–R4 để fit/chọn, công khai vai trò development và purge các cửa sổ có lịch sử/nhãn xuyên ranh giới. Không dùng W12 để chọn tham số.
4. Đánh giá MAE, RMSE, Bias toàn chu kỳ và từng pha. Mục tiêu đề xuất giữ như trước: MAE cải thiện ít nhất 10%, RMSE không kém, từng pha đủ mẫu không kém quá 5%; đây là tiêu chí cần khóa trước kiểm thử, không phải lời hứa sẽ đạt.
5. Chỉ sau khi có ứng viên ổn định mới khóa artifact, checksum, đặc trưng và tiền xử lý; sau đó thu W12 độc lập. Nếu chưa đạt thì giữ Persistence và báo cáo kết quả âm, không thu liên tục chỉ để tìm phiên thắng.

## 8. Việc người dùng cần làm
Chưa cần thu phiên mới hoặc thay firmware. Giữ cấu hình cảm biến ổn định. Nhật ký R4 đã được xác nhận đầy đủ; bản tổng hợp không yêu cầu xác nhận lại. Phần tiếp theo có thể làm bằng dữ liệu hiện có là thí nghiệm cải thiện giới hạn đã mô tả; chưa được thực hiện trong lượt tổng hợp này.

## 9. An toàn và tái lập
Không sửa firmware/backend, mô hình production, cấu hình bơm hay dữ liệu gốc. Persistence tiếp tục là mô hình triển khai theo trạng thái đã ghi; lượt tổng hợp offline không kiểm tra tiến trình live. can_trigger_pump=false; không thay SG_AI_COMMANDS_ENABLED. W12 chưa dùng.
Chạy tools/summarize_w11_repeats.py để tái lập. Đầu vào và mã được lưu checksum trong manifest.json; predictions.csv, metrics.csv, cycle-metrics.csv và protocol.json là kết quả dẫn xuất.
