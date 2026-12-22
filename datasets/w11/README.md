# W11 — Kiểm định dữ liệu và đánh giá ứng viên đã đóng băng từ W10

Ngày báo cáo: **01/12/2026**, giờ Việt Nam UTC+07.

**Kết luận: W11 được giữ làm bằng chứng và chẩn đoán validation; CHƯA ĐỦ ĐIỀU KIỆN khóa mô hình. Không thay Persistence.** Có 79 mẫu ADC=0 sau tưới, thay đổi vị trí đầu dò và lịch sử chưa được xác nhận đầy đủ. Các bảng dự báo bên dưới là đánh giá có điều kiện, không phải kết quả validation đã nghiệm thu hoặc kiểm thử cuối.

## 1. Nguồn dữ liệu, trạng thái phiên và lịch sử

Đã đọc PostgreSQL qua giao dịch `REPEATABLE READ`, `READ ONLY`. Snapshot lưu tại `artifacts/w11-audit-20261201/database-snapshot.json`; không khởi tạo lại schema, không sửa DB, không gửi lệnh thiết bị.

- Session ID: `2a2288bfd4fe88b3f1098ff2755c28de`; revision **6**; `active=0`.
- Bắt đầu **13:05:49 ngày 30/11**, kết thúc **13:14:56 ngày 01/12**; **24 giờ 09 phút 07 giây**.
- Không còn phiên đang hoạt động tại snapshot.
- **`history_complete=false` trong PostgreSQL**. Nhật ký gốc chưa xác nhận đối soát đầy đủ; không tự đổi thành true.
- Lần tưới trước phiên: **null/chưa xác định**. Không gán lần tưới W10 cho W11.
- Tưới tay **15:35:05–15:35:57 ngày 30/11**, 52 giây, `volume_ml=null`, `actual_ms=null`. Không suy ra thể tích hay thời gian chạy bơm từ 52 giây này.
- Nhật ký ghi “di chuyển đầu dò sang vị trí khác lúc 22:13”; không có observation cấu trúc, ghi chú vẫn được giữ.
- 0 lệnh, 0 sự kiện bơm chồng phiên; toàn bộ mẫu OFF, bơm tắt. Điều này không chứng minh không tưới tay ngoài nhật ký.

Người dùng trả lời “khong” khi hỏi có thao tác lúc ADC=0. Khi hỏi toàn bộ lịch sử, người dùng chọn phương án có sự kiện khác/khoảng chưa rõ, rồi trả lời “bị lỗi hay sao ấy”. Không chuyển câu này thành xác nhận không có sự kiện khác. `user-evidence.json` lưu rõ mức chắc chắn, không ghi nhận lượng nước tưởng tượng.

## 2. Chất lượng dữ liệu toàn phiên

| Chỉ tiêu | Kết quả |
| --- | --- |
| Mẫu gốc | 2898 |
| Mẫu đất không hợp lệ / ADC=0 | 79 / 79 (2,7260%) |
| Mẫu đất qua kiểm tra kỹ thuật | 2.819 (97,2740%), chưa đồng nghĩa đúng vật lý |
| Thiếu mẫu giữa phiên theo sequence | 0 / 0% |
| Trùng định danh / timestamp, timestamp lùi | 0 / 0 / 0 |
| Khoảng mẫu >90 giây | 0 |
| Boot / hiệu chuẩn | 1 boot 43bf08cc85142607; soil-2511-979 xuyên suốt |
| Reset phát hiện / uptime giảm | 0 / 0 |
| Clock fault / storage fault | 0 / 0 |
| Độ ẩm đất (mẫu không null) | 0,2611–19,1253% |
| Nhiệt độ / độ ẩm không khí | 31,0–32,6°C / 61,1–74,6% |
| Ánh sáng ADC | 944–4.095; 1.267 mẫu bão hòa (43,72%) |
| Mẫu không hợp lệ cảm biến không khí | 0 |

Mẫu đầu đo lúc **13:06:15 ngày 30/11**, mẫu cuối **13:14:50 ngày 01/12**. Độ dài phủ giữa hai mẫu **24 giờ 08 phút 35 giây**. Khoảng từ bắt đầu phiên tới mẫu đầu là 26 giây, từ mẫu cuối tới kết thúc 6 giây; đây là biên pha lấy mẫu, không được gán thành mất kết nối. Trung vị nhịp đo 30 giây. Không nội suy mẫu giả cho các biên.

Đầu phiên: ADC2352, đất10,37859%; cuối phiên: ADC2416, đất6,201045%. Hai mức này thuộc vị trí đầu dò khác nhau nên **không lấy chênh lệch đầu–cuối làm mức khô tự nhiên toàn phiên**. Độ trễ nhận trừ thời gian đo: min0,465s, median2,500s, max8,117s; không phải độ trễ đến giao diện.

Tỷ lệ thiếu gói và tỷ lệ thiếu giá trị đất là hai đại lượng khác nhau: không thiếu sequence nhưng có 79 giá trị đất null. Không phát hiện reset không có nghĩa đã loại trừ mọi vấn đề nguồn điện. Dữ liệu liên tục chỉ chứng minh đường thu không có khoảng thiếu được phát hiện.

## 3. Sự cố ADC và di chuyển đầu dò

### 3.1. ADC=0 sau tưới

- Mẫu trước lỗi: **15:37:45**, ADC2218, đất19,12533%.
- ADC=0: **15:38:15–16:17:15**, 79 mẫu, 39 phút giữa mẫu lỗi đầu và cuối.
- Mẫu có giá trị trở lại: **16:17:45**, ADC2478, đất2,154047%.
- Khoảng đầu lỗi đến mẫu phục hồi: 39 phút 30 giây; 40 ô phút bị đánh dấu lỗi vì có ít nhất một mẫu đất không hợp lệ.
- Mức trước và sau lỗi giảm khoảng **16,97 điểm %**; không gọi đây là bước giảm trong 30 giây vì có khoảng dữ liệu đất mất giữa hai mẫu.
- Không có thao tác khắc phục được người dùng xác nhận. Nguyên nhân vật lý **chưa xác định**; không kết luận chắc chắn do đầu nối hoặc phần mềm.

Dãy 20 mẫu hợp lệ đầu tiên sau lỗi đạt quy tắc ổn định tín hiệu từ **16:18:16 đến16:27:45**, biên độ0,7833 điểm %, bước lớn nhất0,5222. Quy tắc: 20 mẫu liên tục, khoảng mẫu≤45s, biên độ≤2 điểm %, bước≤1 điểm %. Đây chỉ là phép kiểm tra dao động; mức đất gần0% sau tưới vẫn chưa được đối chiếu vật lý. Giữ đoạn này cho chẩn đoán, không bỏ toàn bộ nhưng không coi là nhãn chuẩn.

### 3.2. Di chuyển lúc khoảng22:13

Mẫu **22:13:17**: ADC2474, đất2,415143%; mẫu **22:13:47**: ADC2337, đất11,35770%. Chênh lệch **−137 ADC, +8,942557 điểm %** trong30s, phù hợp thời điểm di chuyển do người dùng báo. Đây là đổi vị trí đo, không phải bằng chứng tưới hoặc biến động tự nhiên.

20 mẫu sau bước nhảy đạt quy tắc trên từ22:13:47 đến**22:23:17**, biên độ1,10966 điểm %, bước lớn nhất0,71801. Chọn biên thực hành22:24 để bắt đầu đoạn vị trí mới. Thời gian9phút30 là độ dài khối kiểm tra; không chứng minh đất đã cân bằng vật lý. Dùng guard từ22:12 do mốc thao tác chỉ được báo xấp xỉ.

Không nối hai vị trí, không nội suy, không làm mượt qua sự kiện. Phần sau di chuyển vẫn được lưu và đánh giá riêng. Hai đoạn cùng chu kỳ tưới, **không phải hai thí nghiệm độc lập**. Hai bước nhảy giữa mẫu hợp lệ vượt3điểm % gồm:15:36:45 (+7,114885 điểm %, phù hợp sau tưới) và22:13:47 (+8,942557 điểm %, di chuyển).

![Chất lượng tín hiệu](sensor-quality.png)

## 4. Cửa sổ 30/60 phút và phạm vi sử dụng

Pipeline cũ được tái sử dụng: phút UTC đã hoàn thành, 16 phút đầu vào (t−15…t), nhãn tại t+h, đầy đủ cả đường tương lai và không đi qua tưới. Không thay tham số QC để tối ưu sai số mô hình.

**Theo nhật ký gốc đang lưu:0/0 cửa sổ đủ điều kiện đối soát.** Để không bỏ phí dữ liệu, chạy thêm phân tích có điều kiện với giả thiết chỉ có lần tưới đã ghi. Biến giả thiết chỉ tồn tại trong bản sao ngoại tuyến; không tạo `journal-reviewed.json` hay cập nhật DB. Kết quả phải gắn `conditional_not_selection_eligible`.

| Phạm vi | 30 phút | 60 phút |
| --- | --- | --- |
| Pipeline nghiêm ngặt, nhật ký gốc | 0 | 0 |
| Kỹ thuật có điều kiện, chưa chặn di chuyển — KHÔNG DÙNG | 1211 | 1181 |
| 16:28–22:12 trước di chuyển, sau lỗi (chẩn đoán) | 299 | 269 |
| 22:24–13:14 hôm sau, vị trí mới (chẩn đoán) | 845 | 815 |
| Tổng cửa sổ chẩn đoán tách vị trí | 1144 | 1084 |
| Cùng chính sách, bỏ bão hòa ánh sáng ở đầu vào | 418 | 358 |

Giữ **79,01% / 74,86%** trên1.448 mốc phút hoàn chỉnh cho phân tích có điều kiện. Mốc dự báo sớm nhất lần lượt16:43 trước di chuyển và22:39 sau di chuyển; mọi nhãn nằm trước cuối đoạn. Không dùng phần trước tưới vì `minutes_since_water` chưa xác định. Thời điểm tưới đã biết cho phép tính đặc trưng này sau15:35:57, nhưng vẫn cần xác nhận không có tưới khác.

Lượng nước không nằm trong bộ đặc trưng đã đóng băng, nên `volume_ml=null` không ngăn tính toán các dự báo này. Tuy vậy, không biết thể tích làm giảm khả năng so sánh đáp ứng tưới hoặc suy ra lượng tưới khuyến nghị.

### 4.1. Số mốc bị loại, không đếm trùng

| Lý do ưu tiên | 30 | 60 |
| --- | --- | --- |
| Thiếu lịch sử15 phút hoặc vượt biên cuối horizon | 45 | 75 |
| Chạm phần chưa biết lần tưới trước phiên | 149 | 149 |
| Đi qua phút tưới | 1 | 1 |
| ADC lỗi trong lịch sử/đường tới nhãn | 42 | 42 |
| Đi qua di chuyển và guard ổn định | 57 | 87 |
| Guard sau phục hồi ADC | 10 | 10 |
| Tổng loại | 304 | 364 |

Các lý do áp dụng theo thứ tự ưu tiên để mỗi mốc chỉ xuất hiện một lần; một cửa sổ có thể vi phạm nhiều điều kiện nhưng chỉ được tính vào lý do đầu tiên. Vì vậy, số42 do ADC không phải tổng tất cả cửa sổ chạm lỗi nếu đếm chồng. `window-ledger-30.csv` và `window-ledger-60.csv` có mốc đầu vào/nhãn và lý do từng mốc. Ngoài loại theo QC, toàn bộ cửa sổ còn bị chặn **lựa chọn chính thức** bởi lịch sử chưa đối soát và độ tin cậy vật lý chưa đủ.

## 5. Kiểm tra artifact và chống rò rỉ

- Checksum12 joblib và các input trong manifest W10 đều khớp trước và sau chạy.
- Artifact nguồn: `artifacts/w10-ai-20261129/horizon-30/` và `horizon-60/`.
- Số cửa sổ fit nguồn2.237/2.027; nhãn fit cuối **19:12 ngày28/11**, trước W11.
- Không gọi fit, fit_transform hoặc partial_fit trong script đánh giá. Không dùng W11 chọn lại siêu tham số rồi chấm lại như mô hình cũ.
- Ứng viên: Ridge/RF/HGB × control/light ×2horizon. Thêm Persistence và Linear Extrapolation15min làm baseline, không thêm thuật toán học mới.
- Phần trước tưới W11 chưa rõ thuộc chu kỳ nào nên bị loại; phần sau tưới là chu kỳ mới theo sự kiện ghi nhận, với điều kiện lịch sử đầy đủ. Tách vị trí nhưng không coi thành hai cycle độc lập.
- Cùng tập common có ánh sáng khả dụng cho tất cả mô hình. Không lọc bão hòa riêng cho light rồi so với baseline trên tập khác.
- Danh sách đặc trưng, tham số, SHA từng mô hình: `candidate-metadata.json`. Phiên bản thư viện: `environment.json`.

## 6. Toàn bộ kết quả so sánh có điều kiện

MAE/RMSE/Bias tính bằng điểm phần trăm; Bias=dự báo−nhãn. Skill=(1−MAE_model/MAE_Persistence)×100%; dương là cải thiện. Các cửa sổ chồng lấn, không phải hàng trăm thí nghiệm độc lập. Mọi bảng dưới đây **chỉ chẩn đoán**, không dùng tự động khóa mô hình.

### Trước di chuyển, sau phục hồi ADC — 30 phút, n=299

| Mô hình | MAE | RMSE | Bias | Skill MAE % |
| --- | --- | --- | --- | --- |
| persistence | 0.2658 | 0.3336 | -0.0584 | 0.00 |
| linear_extrapolation_15min | 0.5934 | 0.7400 | 0.0207 | -123.24 |
| ridge_control | 0.2707 | 0.3529 | 0.1313 | -1.83 |
| random_forest_control | 0.2544 | 0.3354 | 0.0704 | 4.29 |
| hist_gradient_boosting_control | 0.2620 | 0.3426 | 0.0619 | 1.41 |
| ridge_light | 0.2832 | 0.3682 | 0.1650 | -6.56 |
| random_forest_light | 0.2510 | 0.3231 | 0.0113 | 5.58 |
| hist_gradient_boosting_light | 0.2623 | 0.3382 | 0.0433 | 1.33 |

### Trước di chuyển, sau phục hồi ADC — 60 phút, n=269

| Mô hình | MAE | RMSE | Bias | Skill MAE % |
| --- | --- | --- | --- | --- |
| persistence | 0.3372 | 0.4085 | -0.1384 | 0.00 |
| linear_extrapolation_15min | 1.0290 | 1.2534 | 0.1780 | -205.18 |
| ridge_control | 0.3891 | 0.4964 | 0.3000 | -15.41 |
| random_forest_control | 0.3133 | 0.3971 | 0.0985 | 7.07 |
| hist_gradient_boosting_control | 0.3236 | 0.4160 | 0.0761 | 4.03 |
| ridge_light | 0.4177 | 0.5213 | 0.3647 | -23.89 |
| random_forest_light | 0.3139 | 0.3972 | 0.0955 | 6.89 |
| hist_gradient_boosting_light | 0.3411 | 0.4334 | 0.0812 | -1.18 |

### Sau di chuyển, vị trí mới — 30 phút, n=845

| Mô hình | MAE | RMSE | Bias | Skill MAE % |
| --- | --- | --- | --- | --- |
| persistence | 0.2395 | 0.3114 | 0.1650 | 0.00 |
| linear_extrapolation_15min | 0.4628 | 0.5925 | -0.0131 | -93.21 |
| ridge_control | 0.2452 | 0.3275 | 0.1698 | -2.39 |
| random_forest_control | 0.2542 | 0.3148 | 0.2084 | -6.13 |
| hist_gradient_boosting_control | 0.2674 | 0.3306 | 0.2236 | -11.66 |
| ridge_light | 0.2309 | 0.3185 | 0.1175 | 3.59 |
| random_forest_light | 0.2915 | 0.3567 | 0.2591 | -21.72 |
| hist_gradient_boosting_light | 0.3051 | 0.3657 | 0.2765 | -27.39 |

### Sau di chuyển, vị trí mới — 60 phút, n=815

| Mô hình | MAE | RMSE | Bias | Skill MAE % |
| --- | --- | --- | --- | --- |
| persistence | 0.3661 | 0.4807 | 0.3145 | 0.00 |
| linear_extrapolation_15min | 0.8226 | 1.0537 | -0.0447 | -124.71 |
| ridge_control | 0.4852 | 0.5961 | 0.4572 | -32.54 |
| random_forest_control | 0.5320 | 0.6380 | 0.5242 | -45.35 |
| hist_gradient_boosting_control | 0.6696 | 0.7253 | 0.6615 | -82.93 |
| ridge_light | 0.3767 | 0.5217 | 0.3022 | -2.91 |
| random_forest_light | 0.5364 | 0.6393 | 0.5293 | -46.52 |
| hist_gradient_boosting_light | 0.8287 | 0.8825 | 0.8212 | -126.38 |


**Nhận xét:** Trước di chuyển, RF-light30 phút giảm MAE5,58%; RF-control60 phút giảm7,07%. Sau di chuyển, Ridge-light30 phút giảm MAE3,59% nhưng RMSE xấu hơn Persistence (0,31855 so với0,31136). Ở60 phút sau di chuyển, **mọi ứng viên đều kém Persistence**. HGB-control tốt trên đoạn phát triển W10 nhưng không giữ được lợi thế tại đây. Không có căn cứ chốt một người thắng ổn định từ W11 hiện tại.

### 6.1. Ánh sáng và phân tích độ nhạy

1.267 mẫu ADC4095 (~43,72%) có thể mất thông tin cường độ tại biên ADC. Không quy đổi thành lux hoặc tự suy ra ánh sáng có ích cho cây. Trên tập common, thêm ánh sáng làm RF/HGB kém hơn sau đổi vị trí, trong khi Ridge hưởng lợi tương đối. Đây không phải kết luận nhân quả về ánh sáng.

Khi loại cửa sổ có bão hòa trong16 phút đầu vào, số cửa sổ còn160/130 trước di chuyển và258/228 sau di chuyển. Sau di chuyển, Ridge-light cải thiện MAE31,21%/39,83% trên tập con này. Không dùng riêng kết quả đẹp này làm kết luận: nó đo trên tập con khác về thời gian và điều kiện, không đại diện cả phiên. Toàn bộ64 dòng metrics gồm common và no_saturation được lưu trong `metrics-conditional.csv`.

![MAE các mô hình](model-mae.png)

Biểu đồ dự báo/nhãn và sai số từng mô hình:

- [Trước di chuyển,30 phút](prediction-error-before_move_recovered-30.png).
- [Trước di chuyển,60 phút](prediction-error-before_move_recovered-60.png).
- [Sau di chuyển,30 phút](prediction-error-after_move_new_position-30.png).
- [Sau di chuyển,60 phút](prediction-error-after_move_new_position-60.png).

## 7. Quyết định và những điểm chưa giải quyết

**Không chọn/khóa ứng viên mới.** `decision.json`: selected_model=null, NOT_READY_TO_FREEZE. Giữ Persistence phục vụ thực tế; không thay path model, firmware, cooldown hoặc hạn mức tưới. `can_trigger_pump=false`; cấu hình nguồn Backend đọc tại snapshot giữ `SG_AI_COMMANDS_ENABLED="false"`. Không truy cập được môi trường tiến trình đang chạy bằng chứng này, nên không gọi đây là kiểm thử live quyền bơm.

W11 không bị xóa hay bỏ toàn phiên. Giữ nguyên telemetry, nhật ký, đoạn sau đổi vị trí và dự báo để phân tích. Nhưng:

1. Nhật ký chưa được xác nhận đầy đủ; DB history_complete=false.
2. ADC=0 kéo dài sau tưới, sau đó mức gần0% chưa được đối chiếu vật lý; nguyên nhân chưa rõ.
3. Vị trí đầu dò mới không có bằng chứng tương thích với vị trí cũ.
4. Các ứng viên chưa cải thiện ổn định ở cả hai chân trời và hai đoạn.
5. Chỉ một chu kỳ sau tưới với nhiều cửa sổ chồng lấn; không đưa ra độ tin cậy thống kê giả.

Không sửa ô đối soát để mở khóa khi bằng chứng chưa đủ. Nếu người dùng xác nhận cụ thể toàn bộ lịch sử và kiểm tra được tính hợp lệ của vị trí mới, có thể tái phân loại đoạn sau di chuyển; không cần chạy lại thu/fit W10. Tuy nhiên xác nhận nhật ký không thể tự chứng minh cảm biến đo đúng trong quá khứ.

## 8. Việc cần làm tiếp: validation bổ sung trước W12

### 8.1. Phiên validation bổ sung (đề nghị W11-R1)

1. Kiểm tra đầu nối và phần mạch; giữ đầu dò cố định ở vị trí sẽ sử dụng dài hạn. Không thay mốc hiệu chuẩn chỉ để số đo đẹp. Nếu phải đổi hiệu chuẩn, tạo mã mới và đánh giá tương thích riêng.
2. Theo dõi trước thu khoảng60 phút: không ADC0, không rớt kết nối, không nhảy mức không giải thích được. Đây là kiểm tra vận hành, không chứng nhận hiệu chuẩn vật lý.
3. Ghi mốc tưới cuối **nếu biết thực tế**; không nhớ thì đểnull. Có thể lấy phần sau lần tưới được ghi trong phiên làm mốc lịch sử mới sau đối soát.
4. Thu một chu kỳ chăm sóc mới, mục tiêu khoảng24 giờ; có1–2giờ trước lần tưới dự kiến và12–18giờ sau tưới nếu phù hợp lịch chăm cây. Không tưới chỉ để tạo tín hiệu đẹp. Khi tưới theo nhu cầu thực tế, đo thể tích và ghi bắt đầu/kết thúc.
5. Không di chuyển đầu dò trong phiên. Nếu bắt buộc can thiệp, ghi giờ và lý do ngay; không che giấu lỗi hoặc giữ phiên giả liên tục.
6. Đóng phiên, rà soát toàn bộ tưới/sự cố; kiểm tra trạng thái lưu trong DB. Giữ các ứng viên W10 bất biến khi chấm validation bổ sung, chưa đưa W11 vào fit rồi đánh giá trên chính W11.

### 8.2. Tiêu chí đề xuất phải chốt trước lượt lựa chọn tiếp theo

Đây là tiêu chí thực hành mới cho lượt tiếp theo, **không tuyên bố đã đăng ký trước W11**: đánh giá cùng cửa sổ; ưu tiên MAE cải thiện≥10% và RMSE không xấu hơn Persistence cho từng horizon định triển khai, đồng thời không có giai đoạn đủ mẫu bị suy giảm MAE>5%. Báo cáo bias và các giai đoạn đầu/cuối khô riêng. Nếu không đạt, giữ Persistence cho horizon đó. Các ngưỡng là tiêu chí dự án, không phải định lý về khả năng tổng quát hóa.

### 8.3. W12 độc lập sau khi khóa ứng viên

Chưa bắt đầu gọi một phiên là “test cuối” khi chưa có ứng viên khóa. Sau validation bổ sung, khóa tên model theo horizon, checksum joblib, feature list, params, quy tắcQC, phiên bảncode và kế hoạch đánh giá thành một manifest; không fit lại sau khi nhìn W12.

W12 là chu kỳ tưới mới, cùng cấu hình và đầu dò cố định; thu khoảng24 giờ với nhật ký rõ. Mục tiêu tối thiểu300 cửa sổ cho mỗi horizon trên dữ liệu thật đủ điều kiện (mức thực hành, không thay số chu kỳ độc lập). Nếu không đủ hoặc gặp sự cố chưa giải thích, kết luận thiếu bằng chứng, không tự nới QC. Tiêu chí thành công dự kiến giống mục8.2, đánh giá một lần trên common và báo độ nhạy ánh sáng; không chọn lại mô hình theo kết quả W12. Nếu phải chỉnh sau đó, cần test mới.

## 9. Kiểm thử, tái lập và danh sách tệp

Kiểm thử bảo toàn dữ liệu gốc, nullvolume, lịch sử false, checksum12mô hình, không cófit, không vượt ranh giới di chuyển/lỗi, ledger khớp pipeline và tính lại MAE/RMSE/Bias/Skill từ predictions. Kết quả chính xác lưu ở `tests.txt`.

Tái lập ngoại tuyến (thư mục output phải chưa tồn tại):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=ai:tools .venv-ai/bin/python tools/audit_w11.py --snapshot artifacts/w11-audit-20261201/database-snapshot.json --output /tmp/w11-recheck
PYTHONPATH=ai:tools .venv-ai/bin/python -m pytest tools/tests/test_w11_audit.py tools/tests/test_w10_audit.py -q
```

Tệp mã nguồn mới: `tools/export_w11_snapshot.py`, `tools/audit_w11.py`, `tools/report_w11.py`, `tools/tests/test_w11_audit.py`. Không sửa các tệp ứng dụng/firmware/mô hình W10 đã tồn tại. Repository có thay đổi chưa commit từ trước; không reset hoặc gom vào commit lần này.

Dataset mới `datasets/w11/` chứa bản gốc/chuẩn hóa, session/revisions, journal, user-evidence, provenance, protocol, quality, minutes strict/conditional/từngđoạn, ledger loại từngcửasổ, counts, metrics, predictions, figures, decision, metadataứngviên và manifest. Backup: `artifacts/w11-audit-20261201/w11-audit-backup.zip`.
