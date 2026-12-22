# W09 — Kiểm định và định hướng AI

## Kết luận: CẦN ĐỐI SOÁT CHẤT LƯỢNG VẬT LÝ

Phiên đã đóng và dữ liệu lưu đầy đủ. Không đủ cơ sở gọi toàn bộ W09 là dữ liệu đất khô tự nhiên sạch: ba bước nhảy đất lớn xảy ra khi người dùng xác nhận không tác động. Không thay mô hình triển khai, không huấn luyện lại. AI vẫn can_trigger_pump=false; cấu hình SG_AI_COMMANDS_ENABLED=false được kiểm tra từ nguồn cấu hình.

## Dữ liệu gốc

- Session4b15d40d66258a2268678facbb8d99d4, revision6, active0; không còn phiên mở tại snapshot.
- Bắt đầu10:35:15, kết thúc22:35:29 ngày25/11/2026, **12 giờ00 phút14 giây**.
- Lần tưới trước phiên15:58:09 ngày24/11/**2026**; DB hiện tại đúng năm, không dùng mốc2016. history_complete=true, không có events/unknown_intervals/observations; người dùng xác nhận không thao tác.
- **1440 bản ghi**,1 boot, calibrationsoil-2511-979 toàn bộ; sample_seq46–1485 liên tục.
- Mẫu đầu đo10:35:27, nhận10:35:29.510532; mẫu cuối đo22:34:59, nhận22:35:02.013209. Thời gian đo thực tế11 giờ59 phút32 giây.
- Mẫu đầu thật38.3812%, ADC1923; mẫu cuối39.29504%, ADC1909,32°C,RH66.1%,light2556,phao đủ nước,modeOFF. Số37.86% do người dùng ghi là quan sát đầu phiên, không phải mẫu đầu trong khoảng đã lưu.
- Min/max đất28.32898–45.56136%; ADC1813–2077. Đầu→cuối **+0.91384 điểm%**, không phải giảm đều.
- Nhiệt31.9–34.2°C,RH54–67.1%,light985–4095. Không có lux.
-0 ADCzero,0invalidsoil,0invalidair,0clock/storagefault,0trùng định danh/timestamp,0timestamp quay ngược,0reset phát hiện trong phiên,0gaps>90s. Nhịp đo trung vị30s.
- **100% vượt kiểm tra cờ/miền số**, KHÔNG đồng nghĩa100% chính xác vật lý. Có79 mẫu ánh sáng bão hòa4095, giữ nguyên và thống kê độ nhạy.
- Bộ đếm telemetry_failures55→211:156lần tăng bộ đếm lỗi gửi; không được gọi là156mẫu mất. Sequence đầy đủ, không thấy mất bản ghi trong phiên. Không kết luận mạng không có lỗi.
- Mẫu trước phiên nhận10:35:00.088010; không ghép dữ liệu trước phiên để lấp lịch sử. Phút10:35không đầy đủ coverage bị loại.
- ModeOFF/pumpOFF toàn bộ; không có command hay watering_event thiết bị trong phiên. Tưới tay không thể bị loại trừ chỉ bằng điều này; xác nhận người thực nghiệm đã được lưu riêng.

## Sự cố và quyết định xử lý

| Giờ Việt Nam | Biến động liên tiếp |
|---|---|
|19:49:59|+17.10183điểm% lên45.56136%|
|20:03:29|−11.29243điểm% xuống30.87467%|
|21:16:30|+12.66318điểm% lên42.36292%|

Không có tưới/di chuyển được xác nhận tại các mốc này; không có reset đồng thời trong telemetry. Chưa biết nguyên nhân cảm biến, tiếp xúc, nguồn hay đọc ADC. Ngưỡng cảnh báo20điểm% trước đây bỏ sót các bước nhảy này; không dùng việc thiếu cảnh báo làm bằng chứng bình thường.

Giữ nguyên telemetry-raw.jsonl,telemetry.jsonl,journal.json. Bản minutes-conservative.csv tạm loại từ19:49đến hết phiên (166phút). Đây là chính sách phân tích bảo thủ sau phát hiện chất lượng, không phải bằng chứng mọi mẫu trong đoạn đó đều hỏng. Đoạn trước19:49là ứng viên phát triển; độ chính xác vật lý chưa được xác nhận bằng cảm biến tham chiếu. Không tự thêm sự kiện tưới hoặc sửa hiệu chuẩn để khớp dữ liệu.

## Cửa sổ AI

| Phạm vi |30 phút|60 phút|
|---|---:|---:|
|Toàn phiên, chỉ điều kiện kỹ thuật|674|644|
|Trước19:49, không qua vùng cách ly|508|478|
|Trước19:49, thêm loại bão hòa ánh sáng trong lịch sử|451|423|

Phút đã đóng, median;16phút lịch sử đầy đủ và đủ nhãn tương lai. Không nội suy, không nối W08-R1vớiW09 qua đêm. Cửa sổ chồng lấn không phải các quan sát độc lập. Các counts dựa trên nhật ký đã lưu và xác nhận không tưới.

## Đóng góp của W09 và vai trò dữ liệu

Vai trò W09 được ghi trước khi tính metrics trong protocol.json: development/training candidate, **cùng chu kỳ với phần sau lần tưới cuối W08-R1**. Không gọi W09 là holdout độc lập mới.

Toàn bộ cửa sổ W09 có độ ẩm hiện tại ngoài miền độ ẩm trainW01–W03 của các artifact đang kiểm tra. W09 bổ sung vùng28–46%, diễn biến ban ngày–ban đêm và xu hướng có cả tăng/giảm. Tuy nhiên đoạn nhảy chưa rõ nguyên nhân không được dùng để tạo nhãn học máy. Giá trị thực tế là mở rộng coverage và phát hiện vấn đề phép đo, chưa phải chứng minh mô hình cải thiện sau huấn luyện.

W06/W07 có1237/868mẫu nhưng0cửa sổ pipeline do thiếu mốc tưới trước phiên. R1có962mẫu,338/253cửa sổ sau đối soát di chuyển đầu dò. W09có lịch sử tưới rõ và nhiều cửa sổ hơn, nhưng có các bước nhảy không giải thích được nên không được coi tốt hơn chỉ nhờ số lượng.

|Dataset|Vai trò|
|---|---|
|W01–W03|Chu kỳC1, train lịch sử; validation trước đây cùng chu kỳ có hạn chế|
|W04–W05|Chu kỳC2, kết quả kiểm thử lịch sử đã xem; không còn là test mới để chọn lại|
|W06–W07|Giữ raw, thiếu lịch sử tưới nên không đủ điều kiện pipeline hiện tại|
|W08|Cách ly vì lỗi ADC và lịch sử chưa đủ|
|W08-R1 + W09|Nhóm phát triển cùng chu kỳ sau tưới24/11; chỉ dùng đoạn qua kiểm định|
|W10|Chu kỳ tưới mới cho train|
|W11|Chu kỳ khác cho validation/chọn mô hình|
|W12|Chu kỳ tương lai sau khi freeze, test cuối; không chỉnh theo kết quả|

## Chẩn đoán mô hình đóng băng — KHÔNG huấn luyện/chọn mô hình

Tái sử dụng artifact đã fitW01–W03, hash được kiểm tra. Thêm baseline ngoại suy tuyến tính15phút, không fit. Metrics dưới đây là chẩn đoán trên dữ liệu phát triển. Bảng toàn phiên giữ cả bất thường, không dùng để promote:

| horizon | model | n | mae | rmse | mae_improvement_pct | rmse_improvement_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 30 | persistence | 674 | 1.615 | 3.651 | 0.000 | 0.000 |
| 30 | linear_extrapolation_15min | 674 | 3.391 | 8.616 | -110.056 | -135.960 |
| 30 | ridge_control | 674 | 5.142 | 5.894 | -218.474 | -61.414 |
| 30 | random_forest_control | 674 | 1.499 | 3.714 | 7.151 | -1.717 |
| 30 | hist_gradient_boosting_control | 674 | 1.534 | 3.684 | 4.981 | -0.889 |
| 30 | linear_regression_control | 674 | 5.737 | 6.403 | -255.351 | -75.367 |
| 30 | ridge_light | 674 | 4.989 | 5.765 | -208.968 | -57.897 |
| 30 | random_forest_light | 674 | 1.563 | 3.648 | 3.198 | 0.088 |
| 30 | hist_gradient_boosting_light | 674 | 1.494 | 3.657 | 7.484 | -0.162 |
| 30 | linear_regression_light | 674 | 5.550 | 6.236 | -243.764 | -70.786 |
| 60 | persistence | 644 | 2.528 | 4.528 | 0.000 | 0.000 |
| 60 | linear_extrapolation_15min | 644 | 5.801 | 13.998 | -129.493 | -209.136 |
| 60 | ridge_control | 644 | 10.481 | 11.148 | -314.650 | -146.197 |
| 60 | random_forest_control | 644 | 2.481 | 4.490 | 1.847 | 0.843 |
| 60 | hist_gradient_boosting_control | 644 | 2.249 | 4.548 | 11.027 | -0.433 |
| 60 | linear_regression_control | 644 | 12.358 | 12.901 | -388.894 | -184.914 |
| 60 | ridge_light | 644 | 10.236 | 10.918 | -304.938 | -141.110 |
| 60 | random_forest_light | 644 | 2.480 | 4.491 | 1.894 | 0.819 |
| 60 | hist_gradient_boosting_light | 644 | 2.269 | 4.529 | 10.237 | -0.023 |
| 60 | linear_regression_light | 644 | 11.651 | 12.234 | -360.917 | -170.174 |

Độ nhạy trên đoạn trước19:49, sau quyết định loại theo chất lượng (không phải holdout mới):

| horizon | model | n | mae | rmse |
| --- | --- | --- | --- | --- |
| 30 | persistence | 508 | 0.618 | 0.741 |
| 30 | linear_extrapolation_15min | 508 | 0.692 | 1.062 |
| 30 | ridge_control | 508 | 4.364 | 4.421 |
| 30 | random_forest_control | 508 | 0.440 | 0.641 |
| 30 | hist_gradient_boosting_control | 508 | 0.511 | 0.664 |
| 30 | linear_regression_control | 508 | 5.085 | 5.152 |
| 30 | ridge_light | 508 | 4.199 | 4.259 |
| 30 | random_forest_light | 508 | 0.546 | 0.683 |
| 30 | hist_gradient_boosting_light | 508 | 0.462 | 0.622 |
| 30 | linear_regression_light | 508 | 4.893 | 4.965 |
| 60 | persistence | 478 | 1.026 | 1.148 |
| 60 | linear_extrapolation_15min | 478 | 1.112 | 1.430 |
| 60 | ridge_control | 478 | 9.617 | 9.678 |
| 60 | random_forest_control | 478 | 0.974 | 1.113 |
| 60 | hist_gradient_boosting_control | 478 | 0.611 | 0.720 |
| 60 | linear_regression_control | 478 | 11.739 | 11.828 |
| 60 | ridge_light | 478 | 9.361 | 9.423 |
| 60 | random_forest_light | 478 | 0.972 | 1.111 |
| 60 | hist_gradient_boosting_light | 478 | 0.647 | 0.751 |
| 60 | linear_regression_light | 478 | 11.023 | 11.118 |

MAE/RMSE đơn vị điểm% độ ẩm tương đối. Mức cải thiện dương là tốt hơnPersistence. Không chọn mô hình chỉ theo MAE khi RMSE xấu hơn. Bảng theo mức ẩm nằm trong development-moisture-bins.csv (toàn phiên, gồm đoạn chưa rõ nguyên nhân). Không có giai đoạn tưới trongW09 để báo sai số đáp ứng tưới. Không thể kết luận bổ sungW09 làm giảm sai số mô hình vì chưa fit lại và chưa có chu kỳ kiểm thử mới.

## Đặc trưng và phần còn thiếu

Giữsoil hiện tại/lag5/15/slope15,nhiệt,RH,thời gian từ tưới,giờ trong ngày; so sánh ánh sángADC/lag/mean/slope có và không ánh sáng. Ánh sáng4095là bão hòa, khônglux. Không tự điền lượng nước; chưa thêm volume làm đặc trưng vì lượng đo ít và nhiều lịch sử không rõ. Chưa thêm nhiều đặc trưng/độ phức tạp khi dữ liệu chu kỳ độc lập còn ít.

Thiếu: nguyên nhân bước nhảy đất, kiểm chứng độ lặp lại cảm biến, thêm chu kỳ tưới–khô độc lập, nhiều vùng độ ẩm với lịch sử đầy đủ, và test tương lai chưa sử dụng chọn mô hình. Chưa đo lại độ trễ phao hoặc kiểm thử phần cứng bằng audit này.

## Cách thu W10–W12

1. TrướcW10: cố định đầu nối và đầu dò, quan sátADC khi không tác động. Nếu tái xuất bước nhảy, lưuSerialMonitor và giờDashboard; xử lý phép đo trước khi tiếp tục huấn luyện. Kiểm tra/chỉnh dây khi không thu; ghi nhận mọi thay đổi. Không đổi mã hiệu chuẩn nếu chưa hiệu chuẩn lại.
2. W10: bắt đầu trước lần tưới thực tế khi cây cần nước; cố gắng có30–60phút nền ổn định nếu phù hợp chăm cây. Ghi giờ/khối lượng hoặc thể tích nước đo, tưới tay, AUTO OFF. Tiếp tục12–24giờ hoặc lâu hơn theo chu kỳ thực tế. Không tưới chỉ để tạo sự kiện hoặc cố làm cây khô.
3. W11: một chu kỳ tưới mới khácW10, điều kiện chăm cây bình thường. Dùng chọn biến thể, tham số và quy tắc xử lý. Nhiều phiên trong cùng chu kỳ vẫn thuộc một nhóm; không randomsplit.
4. SauW11: freeze danh sáchfeatures,preprocessing,model,hyperparameters và tiêu chí soPersistence30/60. Có thểfit lại trên toàn bộ development đã qua kiểm định, không chạmW12.
5. W12: chu kỳ mới saufreeze, không xem nhãn để sửa mô hình. BáoMAE,RMSE,n và theo giai đoạn. Một chu kỳ mới chỉ là bằng chứng ban đầu; cần thêm chu kỳ để khẳng định ổn định. Nếu tinh chỉnh theoW12, cần test mới.

GiữPersistence triển khai; AI không có quyền bơm. Không thay Dashboard, firmware, AUTO hoặc dữ liệu các phiên cũ trong lần xử lý này.

## Tệp và khả năng tái lập

Nguồn snapshot chỉ đọc:artifacts/w09-audit-20261125/database-snapshot.json. tools/audit_w09.py xuất dataset và chẩn đoán đóng băng. Dataset gồm telemetry nguyên gốc/chuẩn hóa,session/revisions,journal,quality,provenance,protocol,incident-review,minutes gốc/phân tích bảo thủ,metrics/predictions và sensor-quality.png. verify.py kiểm tra hash,định danh,sequence và cửa sổ bảo thủ. Không sửaDB và không tạo dữ liệu giả.


## Hoàn tất kiểm định — 27/11/2026

- **46 kiểm thử pipeline PASS**: tổng hợp phút, cửa sổ nhân quả, ánh sáng và thí nghiệm ΔSoil. Chi tiết trong `pipeline-tests.txt`.
- `verify.py`: kiểm tra hash toàn bộ file, 1.440 mẫu có định danh duy nhất và sequence liên tục; đếm lại cửa sổ 30/60 phút; không có cửa sổ phân tích bảo thủ vượt mốc cách ly. PASS.
- ZIP sao lưu đã kiểm tra CRC. Không thay model triển khai, firmware hoặc logic bơm.
- `excluded-records.json` chỉ ghi mẫu lỗi theo cờ/miền số, nên có thể rỗng. Vùng cách ly vật lý chưa rõ nguyên nhân được ghi riêng trong `incident-review.json` và `minutes-conservative.csv`; không hiểu file rỗng là toàn phiên đã được xác nhận sạch.
- Kết quả đo đầu/cuối là hai mẫu thật trong phiên. Các số quan sát trước khi bắt đầu có thể khác và được giữ như thông tin người dùng, không sửa dữ liệu để khớp.

### Kết quả đáng chú ý trên đoạn trước 19:49

| Mô hình đóng băng | MAE 30 phút | RMSE 30 phút | MAE 60 phút | RMSE 60 phút |
|---|---:|---:|---:|---:|
| Persistence | 0,618 | 0,741 | 1,026 | 1,148 |
| Random Forest ΔSoil không ánh sáng | 0,440 | 0,641 | 0,974 | 1,113 |
| HistGradientBoosting ΔSoil có ánh sáng | 0,462 | 0,622 | 0,647 | 0,751 |

Đây là tín hiệu phát triển tích cực, không phải kết quả chọn mô hình trên test độc lập mới. Chưa đo được lợi ích của **huấn luyện thêm W09**, vì lần này chỉ chạy các mô hình đã đóng băng. Cần W10 cho huấn luyện, W11 cho lựa chọn và một chu kỳ tương lai sau khi chốt mô hình để kiểm thử.

### Bước tiếp theo của người thực nghiệm

1. Trước W10, xác nhận lần tưới gần nhất thực tế. Không tự dùng mốc 24/11 nếu có tưới thêm sau W09.
2. Khi chưa thu, kiểm tra và cố định dây/đầu dò. Ghi mọi sửa chữa, thay cảm biến hoặc hiệu chuẩn mới.
3. Thu một đoạn nền ổn định; nếu số đo lại nhảy mạnh khi không tác động, giữ log và thời điểm để chẩn đoán trước khi dùng cho AI.
4. W10 ghi cả trước/sau một lần tưới cây cần thật sự; đo lượng nước, giờ bắt đầu/kết thúc và lưu nhật ký. Không chọn lượng nước chỉ để tăng độ biến thiên dữ liệu.
5. Giữ AUTO OFF trong thực nghiệm tưới tay; AI tiếp tục chỉ tư vấn. Không cần nạp firmware để chạy bước kiểm định này.
