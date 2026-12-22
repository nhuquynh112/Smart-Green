# W10 — Kiểm định, tái huấn luyện ΔSoil và kế hoạch W11

Ngày chốt: 29/11/2026. Kết luận: **ĐẠT CÓ ĐIỀU KIỆN cho phát triển, không đạt để coi toàn bộ 24 giờ là tín hiệu đất đã xác minh.** Đã tái huấn luyện 12 artifact ứng viên; không triển khai, không lựa chọn người thắng theo W10. Persistence giữ nguyên.

## 1. Nguồn và thời gian thực tế

PostgreSQL được đọc bằng giao dịch repeatable-read, read-only. Session `4fe989ffda735df63a8e6ca8c66ea96e`, revision 8, active=0, history_complete=true. Không có phiên đang mở tại snapshot. Bắt đầu **10:44:01 28/11**, kết thúc **10:45:34 29/11**, đúng **24 giờ 01 phút 33 giây**. Tưới tay 20 mL đã lưu: **16:01:26–16:01:59 28/11**. Trước tưới 5 giờ 17 phút 25 giây; sau kết thúc tưới 18 giờ 43 phút 35 giây.

Nhật ký DB gốc để trống lần tưới trước phiên. Người dùng sau đó xác nhận lần cuối trước W10 chính là W08-R1, kết thúc **15:58:09 ngày 24/11**, không tưới thêm đến sự kiện W10. `journal-reviewed.json` ghi mốc này và nguồn xác nhận; `journal.json`, telemetry và PostgreSQL không bị sửa. Không suy đoán mốc từ câu “hai ngày trước”. Các số cửa sổ kỹ thuật cuối báo cáo dùng nhật ký đã xác nhận; lần tính cũ khi chưa biết lịch sử chỉ có 984/894 cửa sổ, không còn là số cuối cùng.

## 2. Chất lượng toàn phiên

| Chỉ tiêu | Kết quả |
| --- | --- |
| Bản ghi gốc | 2883 |
| Mẫu hợp lệ theo cờ đất | 2878 |
| Mẫu ADC=0 / soil_valid=false | 5 |
| Mẫu ngoài miền ADC phân tích, gồm ADC=0 | 6 |
| Mẫu đạt các quy tắc kỹ thuật | 2877 |
| Tỷ lệ đạt kỹ thuật (%) | 99.7919 |
| Mẫu ánh sáng bão hòa 4095 | 784 |
| Trùng định danh | 0 |
| Mất thứ tự sequence | 0 |
| Khoảng đo >90 giây | 0 |
| Lỗi clock / storage | {'clock_fault': 0, 'storage_fault': 0} |
| Sai lệch quy đổi ADC lớn nhất (điểm %) | 0.0000 |

Một boot xuyên suốt (`79575673ce3f5dc3`), calibration `soil-2511-979` toàn bộ. Median nhịp đo 30 giây. Không timestamp quay ngược/trùng, không sequence thiếu, không reset phát hiện. Không suy diễn “không có lỗi gửi mạng” từ tính liên tục này.

Mẫu đầu đo 2026-11-28 03:44:23+00:00, mẫu cuối 2026-11-29 03:45:27+00:00 (UTC; cộng 7 giờ để đổi sang Việt Nam). Mẫu đầu đất 4.4386%, cuối 3.1984%. Nhiệt 28.9–32.5°C; RH 65.1–80.0%; light ADC 747–4095. Không có lux. ADC đất 0–2477; 100% tại ADC 182 là kết quả cắt ngưỡng của công thức, không phải bằng chứng đất thực sự bão hòa.

Tất cả 2.883 mẫu mode OFF, pump_running=false. Có 0 lệnh và 0 sự kiện bơm chồng thời gian phiên. Tưới tay được xác nhận bởi nhật ký, không dựa vào việc không có sự kiện bơm.

## 3. Sự cố, đoạn loại và mức chắc chắn

- Trước tưới: bước tăng khoảng 11:35–11:42 và giảm lúc 12:04; chưa có xác nhận thao tác tương ứng. Không gọi là tưới hay hỏng phần cứng khi chưa có bằng chứng.
- **19:13:24–19:15:24 28/11:** 5 mẫu ADC=0. Mẫu trước lỗi 19:12:54; mẫu có tín hiệu trở lại 19:15:54 (ADC 2281, 15,013%). Đây là mốc lấy mẫu, không phải thời điểm vật lý bắt đầu/kết thúc chính xác. 19:14:02 và 19:15:57 trong bàn giao là mốc quan sát Dashboard.
- Người dùng xác nhận chỉ gắn/ấn lại đầu nối khi thiết bị chạy khoảng 19 giờ; **không rút thiết bị, không reset**. Độ ẩm sau phục hồi giảm tiếp khoảng 6,40 điểm % lúc 19:16:24. Không khẳng định đã khôi phục mức đo đúng chỉ vì cờ hợp lệ.
- **23:04:55–23:05:55 28/11:** tăng khoảng 16,51 điểm %, rồi giảm khoảng 11,10 điểm %. Thao tác tại mốc này chưa được xác nhận riêng.
- **00:56:25–00:59:55 29/11:** ADC 182 cho 100%, rồi xuống 5,42%, lên 19,97–50,85%, rồi xuống 5,48%. Người dùng xác nhận ngày 29 không tác động. Sau đó tín hiệu ổn định ở mức thấp hơn trước sự cố, chưa chứng minh sự thay đổi là độ ẩm thật.

Không xóa mẫu hoặc nội suy qua lỗi. Bản huấn luyện chính chỉ giữ **16:02–19:13 28/11** (khoảng nửa mở, không gồm 19:13). Đây là ứng viên ổn định theo dữ liệu, vẫn chưa được kiểm chứng bằng thiết bị tham chiếu. Chỉ 382 mẫu nằm trong khoảng này, tương đương 13,25% toàn phiên; **không được hiểu 86,75% còn lại đều đã được chứng minh hỏng**.

## 4. Tận dụng thêm dữ liệu: phân đoạn thay vì coi toàn bộ phần còn lại hỏng

Sau yêu cầu rà lại, đã tạo `minutes-segmented-sensitivity.csv`. Các khoảng bên dưới không nối qua lỗi hoặc tưới. Ngoài post_A, chúng chỉ dùng phân tích khả năng tận dụng; chưa thêm vào huấn luyện chính vì tín hiệu ổn định không đảm bảo mức đo đúng sau chỉnh đầu nối.

| block | start | end_exclusive | cycle | horizon | n | no_light_saturation |
| --- | --- | --- | --- | --- | --- | --- |
| pre_A | 2026-11-28T10:45+07:00 | 2026-11-28T11:35+07:00 | C3 | 30 | 5 | 5 |
| pre_A | 2026-11-28T10:45+07:00 | 2026-11-28T11:35+07:00 | C3 | 60 | 0 | 0 |
| pre_B | 2026-11-28T12:06+07:00 | 2026-11-28T16:01+07:00 | C3 | 30 | 190 | 135 |
| pre_B | 2026-11-28T12:06+07:00 | 2026-11-28T16:01+07:00 | C3 | 60 | 160 | 135 |
| post_A | 2026-11-28T16:02+07:00 | 2026-11-28T19:13+07:00 | C4 | 30 | 146 | 49 |
| post_A | 2026-11-28T16:02+07:00 | 2026-11-28T19:13+07:00 | C4 | 60 | 116 | 19 |
| post_B | 2026-11-28T19:18+07:00 | 2026-11-28T23:04+07:00 | C4 | 30 | 181 | 70 |
| post_B | 2026-11-28T19:18+07:00 | 2026-11-28T23:04+07:00 | C4 | 60 | 151 | 70 |
| post_C | 2026-11-28T23:08+07:00 | 2026-11-29T00:56+07:00 | C4 | 30 | 63 | 11 |
| post_C | 2026-11-28T23:08+07:00 | 2026-11-29T00:56+07:00 | C4 | 60 | 33 | 11 |
| post_D | 2026-11-29T01:02+07:00 | 2026-11-29T10:45+07:00 | C4 | 30 | 538 | 538 |
| post_D | 2026-11-29T01:02+07:00 | 2026-11-29T10:45+07:00 | C4 | 60 | 508 | 508 |

Tổng cửa sổ theo ba mức:

| Chính sách | 30 phút | 60 phút |
|---|---:|---:|
| Chỉ kiểm tra kỹ thuật + nhật ký đã xác nhận | 1255 | 1135 |
| Phân đoạn độ nhạy, loại vùng bất thường cục bộ | 1123 | 968 |
| Huấn luyện chính: post_A trước lỗi đầu tiên | 146 | 116 |
| Huấn luyện chính, thêm loại lịch sử light bão hòa | 49 | 19 |

Như vậy dữ liệu 24 giờ đã được kiểm tra và lưu đầy đủ; chưa “vứt bỏ” phần còn lại. Đoạn sau 01:02 kéo dài 9 giờ 43 phút có 538/508 cửa sổ theo kỹ thuật, nhưng cần xác minh mức đo sau bước nhảy trước khi coi là nhãn thật. Khôi phục đoạn này chỉ để tăng số mẫu có thể khiến mô hình học lỗi cảm biến.

## 5. Tiền xử lý, chu kỳ và chống rò rỉ

Dùng phút đã đóng, median mẫu hợp lệ, không nội suy. Cần 16 phút lịch sử đủ dữ liệu và toàn bộ đoạn đến nhãn 30/60 phút hợp lệ, không tưới mới. Không lấy giờ tưới tương lai làm đầu vào. Ánh sáng giữ ADC thô, báo độ nhạy bão hòa; không đổi sang lux giả.

- C1: W01–W03.
- C3: W08-R1 **sau lần tưới cuối** và W09 trước cách ly. Nếu sau này dùng W10 trước tưới, phần đó cũng thuộc C3 theo xác nhận lịch sử mới; không tạo chu kỳ độc lập chỉ vì đổi tên phiên.
- C4: W10 sau tưới 28/11. Những đoạn trước/sau sự cố vẫn cùng C4, không chia ngẫu nhiên thành train/test.
- W04/W05 không được fit, không dùng để chọn tham số trong thí nghiệm này. W06/W07/W08 không thêm vào train.
- W11 dành validation chu kỳ mới; W12 dành test sau freeze. Chưa có kết quả W11/W12 trong báo cáo này.

Ridge, RF, HGB với/không ánh sáng đều dùng tham số đã đóng băng từ artifact cũ. Không tìm siêu tham số theo W10. Target ΔSoil, kết quả = độ ẩm hiện tại + delta, cắt [0,100]. Đặc trưng gồm soil hiện tại, lag5/15, slope15, nhiệt, RH, thời gian từ tưới, giờ trong ngày; bản ánh sáng thêm các đặc trưng ADC ánh sáng có sẵn. Chưa thêm lượng nước vì số sự kiện đo thể tích còn quá ít.

| session | horizon | n |
| --- | --- | --- |
| W01 | 30 | 483 |
| W02 | 30 | 385 |
| W03 | 30 | 433 |
| W08-R1 | 30 | 282 |
| W09 | 30 | 508 |
| W10 | 30 | 146 |
| W01 | 60 | 453 |
| W02 | 60 | 325 |
| W03 | 60 | 403 |
| W08-R1 | 60 | 252 |
| W09 | 60 | 478 |
| W10 | 60 | 116 |

## 6. Kết quả trên cùng đoạn W10 trước khi fit W10

Mô hình fit C1+C3 rồi dự báo đoạn C4 giữ lại; chưa dùng C4 trong lượt fit này. Dữ liệu W10 đã được xem để kiểm định chất lượng nên đây là chẩn đoán phát triển, không phải chứng nhận prospective test. Đơn vị MAE/RMSE/Bias: điểm phần trăm độ ẩm tương đối. Bias âm là dự báo thấp hơn thực tế.

| horizon | model | n | mae | rmse | bias | mae_improvement_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 30 | persistence | 146 | 0.8515 | 1.1421 | -0.6767 | 0.0000 |
| 30 | linear_extrapolation_15min | 146 | 1.6898 | 2.1428 | 0.0624 | -98.4510 |
| 30 | ridge_control | 146 | 0.8245 | 1.0855 | -0.6716 | 3.1648 |
| 30 | random_forest_control | 146 | 1.0191 | 1.3209 | -0.9971 | -19.6877 |
| 30 | hist_gradient_boosting_control | 146 | 0.8034 | 1.0706 | -0.6877 | 5.6450 |
| 30 | ridge_light | 146 | 0.8213 | 1.0820 | -0.6648 | 3.5397 |
| 30 | random_forest_light | 146 | 0.8811 | 1.1755 | -0.7547 | -3.4799 |
| 30 | hist_gradient_boosting_light | 146 | 0.9034 | 1.1755 | -0.8272 | -6.0938 |
| 60 | persistence | 116 | 1.5362 | 1.6771 | -1.5092 | 0.0000 |
| 60 | linear_extrapolation_15min | 116 | 2.9553 | 3.7659 | -0.0765 | -92.3809 |
| 60 | ridge_control | 116 | 1.4077 | 1.5101 | -1.3974 | 8.3622 |
| 60 | random_forest_control | 116 | 1.5346 | 1.6780 | -1.5080 | 0.1037 |
| 60 | hist_gradient_boosting_control | 116 | 1.1660 | 1.2939 | -1.0706 | 24.0996 |
| 60 | ridge_light | 116 | 1.4100 | 1.5147 | -1.4005 | 8.2169 |
| 60 | random_forest_light | 116 | 1.5400 | 1.6827 | -1.5136 | -0.2460 |
| 60 | hist_gradient_boosting_light | 116 | 1.3150 | 1.4294 | -1.2779 | 14.4017 |

HGB không ánh sáng tốt hơn Persistence trên đoạn W10 này ở cả hai mốc; RF có/không ánh sáng không cải thiện ổn định. Ngoại suy tuyến tính kém hơn Persistence. Phần sau tưới giữ lại còn có xu hướng tăng chậm nên baseline giữ nguyên thường dự báo thấp; không đại diện cho cả quá trình khô qua đêm. Ánh sáng không mặc định có lợi (nhiều mẫu bão hòa).

## 7. Đóng góp W10: so sánh trước/sau trên đúng cùng tập đánh giá

Để đo ảnh hưởng của thêm C4, giữ nguyên các cửa sổ đánh giá C1 hoặc C3, thêm C4 vào train của mô hình có cùng tham số. Toàn bộ chu kỳ đánh giá luôn bị loại khỏi train. Đây là leave-cycle-out **hồi cứu**, có lượt học dữ liệu thời gian muộn để đánh giá chu kỳ sớm, không giả làm dự báo tương lai. Các cửa sổ chồng lấn không phải số lần thử độc lập. Không báo CI giả hoặc coi 3 chu kỳ là đủ khẳng định tổng quát hóa.

| test_cycle | horizon | model | n | mae_before | mae_after | rmse_before | rmse_after | mae_change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | 30 | persistence | 1301 | 0.3043 | 0.3043 | 0.4320 | 0.4320 | 0.0000 |
| C1 | 30 | linear_extrapolation_15min | 1301 | 0.5964 | 0.5964 | 0.8137 | 0.8137 | 0.0000 |
| C1 | 30 | ridge_control | 1301 | 0.4535 | 0.6089 | 0.6089 | 0.7553 | 0.1554 |
| C1 | 30 | random_forest_control | 1301 | 0.6213 | 1.1244 | 0.7445 | 1.1986 | 0.5031 |
| C1 | 30 | hist_gradient_boosting_control | 1301 | 0.3831 | 0.9523 | 0.5381 | 1.0554 | 0.5691 |
| C1 | 30 | ridge_light | 1301 | 0.4731 | 0.6255 | 0.6327 | 0.7753 | 0.1524 |
| C1 | 30 | random_forest_light | 1301 | 0.5837 | 1.1130 | 0.7085 | 1.1900 | 0.5294 |
| C1 | 30 | hist_gradient_boosting_light | 1301 | 0.3934 | 0.8615 | 0.5426 | 0.9761 | 0.4681 |
| C1 | 60 | persistence | 1181 | 0.4146 | 0.4146 | 0.5670 | 0.5670 | 0.0000 |
| C1 | 60 | linear_extrapolation_15min | 1181 | 1.0733 | 1.0733 | 1.4813 | 1.4813 | 0.0000 |
| C1 | 60 | ridge_control | 1181 | 0.9119 | 1.0168 | 1.1220 | 1.2421 | 0.1049 |
| C1 | 60 | random_forest_control | 1181 | 1.1015 | 0.4255 | 1.2955 | 0.5767 | -0.6760 |
| C1 | 60 | hist_gradient_boosting_control | 1181 | 1.0736 | 0.8103 | 1.2774 | 0.9375 | -0.2633 |
| C1 | 60 | ridge_light | 1181 | 0.8252 | 1.0502 | 0.9990 | 1.2776 | 0.2250 |
| C1 | 60 | random_forest_light | 1181 | 1.0733 | 0.4145 | 1.2626 | 0.5666 | -0.6588 |
| C1 | 60 | hist_gradient_boosting_light | 1181 | 1.0259 | 0.8212 | 1.2034 | 0.9542 | -0.2046 |
| C3 | 30 | persistence | 790 | 0.5016 | 0.5016 | 0.6353 | 0.6353 | 0.0000 |
| C3 | 30 | linear_extrapolation_15min | 790 | 0.6575 | 0.6575 | 0.9842 | 0.9842 | 0.0000 |
| C3 | 30 | ridge_control | 790 | 4.9297 | 0.4130 | 5.0223 | 0.5575 | -4.5168 |
| C3 | 30 | random_forest_control | 790 | 0.4407 | 0.3974 | 0.5996 | 0.5542 | -0.0433 |
| C3 | 30 | hist_gradient_boosting_control | 790 | 0.4701 | 0.5034 | 0.6028 | 0.6284 | 0.0333 |
| C3 | 30 | ridge_light | 790 | 4.7433 | 0.3968 | 4.8354 | 0.5424 | -4.3465 |
| C3 | 30 | random_forest_light | 790 | 0.4411 | 0.5030 | 0.5838 | 0.6315 | 0.0619 |
| C3 | 30 | hist_gradient_boosting_light | 790 | 0.4153 | 0.5063 | 0.5576 | 0.6218 | 0.0910 |
| C3 | 60 | persistence | 730 | 0.8197 | 0.8197 | 0.9773 | 0.9773 | 0.0000 |
| C3 | 60 | linear_extrapolation_15min | 730 | 1.1208 | 1.1208 | 1.5229 | 1.5229 | 0.0000 |
| C3 | 60 | ridge_control | 730 | 10.7627 | 0.7822 | 10.9144 | 0.9255 | -9.9805 |
| C3 | 60 | random_forest_control | 730 | 0.8173 | 0.8270 | 0.9698 | 0.9926 | 0.0096 |
| C3 | 60 | hist_gradient_boosting_control | 730 | 0.5626 | 0.6887 | 0.6671 | 0.8066 | 0.1261 |
| C3 | 60 | ridge_light | 730 | 10.4766 | 0.8592 | 10.6254 | 1.0186 | -9.6174 |
| C3 | 60 | random_forest_light | 730 | 0.8150 | 0.8270 | 0.9680 | 0.9926 | 0.0120 |
| C3 | 60 | hist_gradient_boosting_light | 730 | 0.5751 | 0.6666 | 0.6796 | 0.7781 | 0.0915 |

`mae_change` âm nghĩa là tốt hơn sau thêm W10. Kết quả không đồng đều: Ridge trên C3 cải thiện rõ, nhưng HGB trên C3 kém đi; một số RF 60 phút trên C1 cải thiện nhưng các mô hình 30 phút trên C1 kém đi. Do đó **chưa kết luận thêm W10 giúp mọi mô hình tốt hơn hay AI đã thắng Persistence ổn định**. Bảng MAE/RMSE/Bias theo từng phiên nằm trong `development-metrics-by-session.csv`, gồm cả kết quả xấu. Các mẫu sai nhiều/ít theo từng mô hình nằm trong `prediction-examples.csv`; chỉ là ví dụ mô tả, không phải tập chọn tham số.

## 8. Artifact và triển khai

Đã fit lại 12 artifact ứng viên: Ridge/RF/HGB × 2 bộ đặc trưng × 2 horizon, trong `artifacts/w10-ai-20261129/horizon-30` và `horizon-60`. Train toàn bộ C1+C3+C4 hợp lệ; **không báo training error như test error**. Các model này chờ W11/W12, chưa phải mô hình được chọn. Manifest chứa SHA256 đầu vào, model mới và model cũ. Sau bổ sung xác nhận lịch sử, hai frame feature/target dùng train được kiểm tra bằng `assert_frame_equal`: hoàn toàn không đổi; giữ bản đầu vào đúng lúc fit tại `training-input-W10.csv`.

Persistence triển khai không bị đổi. File cấu hình runtime lưu `SG_AI_COMMANDS_ENABLED=false`; code real_forecast trả `can_trigger_pump=false`, model mới cũng ghi false. Không gửi lệnh thiết bị, không nạp firmware, không đổi AUTO/STOP/phao/cooldown/giới hạn tưới. Không kiểm tra được biến đã nạp trong tiến trình backend đang chạy từ sandbox; kiểm tra cấu hình lưu và mã nguồn không được trình bày như phép đo runtime live. Không khởi động lại server để kiểm tra.

## 9. Mã nguồn và kiểm thử

- `tools/audit_w10.py`: xuất chỉ đọc từ snapshot, QC, nhật ký phân tích, phút/cửa sổ và biểu đồ.
- `tools/train_w10.py`: tái sử dụng pipeline ΔSoil, fit cố định tham số, đánh giá tách chu kỳ, model ứng viên.
- `tools/review_w10_segments.py`: phân đoạn độ nhạy, không nối lỗi, không cấp nhãn vật lý “đã đúng”.
- `tools/report_w10.py`: tổng hợp kết quả tính thực tế, theo phiên và bảng đóng góp trước/sau.
- `tools/tests/test_w10_audit.py`: bảo vệ dữ liệu gốc và chặn cửa sổ xuyên lỗi/tưới.
- `datasets/w10/verify.py`: kiểm tra hash, định danh, số cửa sổ, biên cách ly và artifact cũ không đổi.

Kết quả kiểm thử cuối nằm trong `tests-completed.txt` và `http-test-host.txt`; quy trình xác minh ở `verification.txt`. Bộ test có 64 bài chạy thành công trong sandbox; 1 bài ASGI bị treo trong sandbox được chạy riêng ngoài sandbox với SQLite trong bộ nhớ và PASS (2,76 giây), không gọi thiết bị hoặc PostgreSQL. Tổng 65 kiểm thử PASS. Lượt chạy ban đầu bị dừng/timeout được giữ trong evidence; không tính chúng là PASS. Không sửa UI/backend/firmware trong task này. Việc lưu lịch sử lỗi tự động và tô vùng lỗi live trên Dashboard chưa triển khai trong audit; hiện đã có bằng chứng ngoại tuyến đầy đủ, còn tính năng live cần task riêng và kiểm thử tích hợp.

## 10. W11: chuẩn bị cụ thể

1. Trước thu: kiểm tra và cố định đầu nối, dây nguồn/GND/tín hiệu khi không thu. Ghi mọi thay đổi. Không tự đổi mốc 2511/979 nếu chưa hiệu chuẩn lại. Cần kiểm tra thực tế vì lỗi tái diễn ngay cả khi bơm OFF.
2. Theo dõi ít nhất 1–2 giờ sau xử lý trong điều kiện bình thường, kiểm tra ADC liên tục và thử độ chắc đầu nối trước phiên. Nếu còn ADC=0 hoặc bước nhảy vô cớ, xử lý phép đo trước; không dùng làm phẳng để che lỗi.
3. Bắt đầu W11 trước một lần tưới cây thực sự cần. Ghi **lần tưới gần nhất thực tế**, không tự sao chép 28/11 nếu sau đó có tưới. Đo lượng nước, giờ bắt đầu/kết thúc. Không cố làm cây khô hay áp lượng 20 mL bất kể nhu cầu.
4. W11 phải có chu kỳ mới sau lần tưới, không lấy tiếp dữ liệu cùng C4 làm validation độc lập. Có nền trước tưới, theo dõi sau tưới 12–24 giờ nếu phù hợp; giữ vị trí đầu dò/chậu, nguồn và kết nối ổn định. Mọi thao tác phải có mốc giờ.
5. Kết thúc, lưu nhật ký và đối soát; kiểm định QC **trước** nhìn sai số model. Dùng W11 lựa chọn bộ đặc trưng/mô hình theo MAE và RMSE cả 30/60, độ ổn định theo giai đoạn; không chỉ chọn ô đẹp nhất.
6. Khóa pipeline, tham số, model và tiêu chí trước W12. W12 là chu kỳ tưới khác sau freeze. Nếu dùng kết quả W12 để chỉnh thì cần tập test mới. Sau đó chạy song song tư vấn với Persistence; không cấp quyền bơm dù MAE tốt hơn.

## Hạn chế còn lại

Nguyên nhân phần cứng chưa chứng minh; không có cảm biến tham chiếu để xác nhận mức đo sau sự cố. W10 chỉ bổ sung **một** chu kỳ tưới có một đoạn ổn định rõ để fit chính. Ba nhóm phát triển chưa đủ đa dạng cây/chậu/môi trường. Lịch sử trước W10 là xác nhận người dùng, chưa ghi trở lại DB. Không nội suy hoặc tạo dữ liệu giả. Không tuyên bố toàn bộ W10 hỏng, cũng không coi ổn định sau sự cố là bằng chứng đã chính xác.
