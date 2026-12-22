# Hoàn thiện AI Smart Garden — 24/11/2026

## Kết luận

Chọn **Persistence trên dữ liệu thực** làm phương án dự báo cơ sở có nhãn rõ ràng. Chưa có bằng chứng để thay bằng mô hình học máy: RF có ánh sáng tốt hơn nhẹ ở 30 phút nhưng kém hơn Persistence ở 60 phút. AI chỉ tư vấn, `can_trigger_pump=false`; không thay firmware, AUTO hoặc cơ chế an toàn bơm.

## Dữ liệu và nguồn bằng chứng

Đã đọc PostgreSQL bằng snapshot nhất quán, đối chiếu toàn bộ định danh và giá trị cảm biến của các bản xuất W01–W08-R1: không thiếu định danh hoặc lệch giá trị so với snapshot. Không sửa raw telemetry hoặc nhật ký gốc. Snapshot SHA-256: `af63d3217e8f16191618d8da2518a7a3a27f30e2db2833a9f605a05ed3af93cb`.

W08 đóng **13:22:13.019822**, W08-R1 đóng **21:26:53 ngày 24/11/2026**, R1 dài **8 giờ 00 phút 28 giây**. Snapshot không có phiên đang mở. W08 và R1 giữ riêng. Trong hai phiên không thấy command hoặc sự kiện bơm thiết bị chồng lấn; tưới tay do người thực nghiệm xác nhận, không suy ra từ việc thiếu sự kiện bơm.

Người dùng xác nhận đã chỉnh đầu nối giữa W08 và R1, và **tháo/di chuyển đầu dò khoảng 14:38 trong R1**. Đây là tác động thực nghiệm, không phải quá trình đất tự khô. Vì thời gian vật lý chỉ xấp xỉ, phân tích đặt vùng loại bảo thủ **14:37 đến trước 14:41**, chặn mọi cửa sổ có lịch sử 15 phút hoặc tương lai 30/60 phút đi qua vùng này. Không sửa mẫu gốc và không huấn luyện lại theo kết quả holdout. Kết quả ban đầu vẫn lưu trong `metrics-before-intervention-review.csv`.

| Phiên | Mẫu | 30 phút | 60 phút | ADC=0 | ADC<979 |
| --- | --- | --- | --- | --- | --- |
| W01 | 1061 | 483 | 453 | 0 | 0 |
| W02 | 952 | 385 | 325 | 0 | 0 |
| W03 | 956 | 433 | 403 | 0 | 0 |
| W04 | 1313 | 485 | 455 | 0 | 0 |
| W05 | 927 | 418 | 388 | 0 | 0 |
| W06 | 1237 | 0 | 0 | 6 | 6 |
| W07 | 868 | 0 | 0 | 0 | 0 |
| W08 | 424 | 0 | 0 | 15 | 145 |
| W08-R1 | 962 | 338 | 253 | 0 | 0 |

Tổng cộng **8700 mẫu**, **2542 cửa sổ30 phút và 2277 cửa sổ60 phút** sau đối soát. Không cộng hai horizon để gọi là mẫu độc lập.

Các số cửa sổ trên là đủ điều kiện kỹ thuật theo quy tắc đã nêu, không có nghĩa mọi mẫu đã được xác nhận vật lý. R1 còn đoạn đầu ADC vượt mốc khô, bị chặn về 0%; không kết luận đoạn đó chính xác. Báo riêng phân tích độ nhạy sau lần tưới cuối trong `post-last-watering-sensitivity.csv` (từ 16:14, đủ 15 phút lịch sử sau tưới). Không dùng phân tích hậu kiểm này để chọn mô hình rồi gọi đó là kiểm thử độc lập mới.

W06–W07 thiếu giờ tưới trước phiên nên không có cửa sổ đủ lịch sử. R1 có giờ tưới trước phiên 13:16:45 và lần tưới 15:57:35–15:58:09 ~20mL nên khắc phục điều kiện này cho chính R1, không khôi phục lịch sử W06–W07. DB R1 vẫn `history_complete=false`; xác nhận người dùng được lưu ở bản đối soát dẫn xuất, không tự đánh dấu DB.

W08 loại khỏi AI vì ADC lỗi/lệch hiệu chuẩn, thiếu lịch sử trước phiên và đối soát chưa đầy đủ. Không xóa W08. W02 có một khoảng nhận mẫu gián đoạn khoảng234 giây và hai boot. Các phiên khác không có khoảng nhận mẫu >90 giây bên trong chuỗi được xuất; điều này không phủ nhận khoảng offline trước mẫu đầu W07. Không thấy timestamp trùng hoặc quay ngược trong kiểm tra đã chạy. Xem quality.json của từng phiên để biết phạm vi cảm biến và số mẫu lỗi.

## Tiền xử lý và chia tập

Tạo phút UTC đã đóng; dùng trung vị, không nội suy qua mất mẫu/tưới/reset. Cần đủ 16 phút lịch sử và đầy đủ tương lai, không có tưới trong khoảng dự báo. ADC dưới979 bị loại trong bản phân tích vì ngoài miền hiệu chuẩn ướt; dữ liệu gốc giữ nguyên. Dùng đặc trưng độ ẩm hiện tại, trễ5/15 phút, xu hướng15 phút, nhiệt độ, RH, thời gian từ tưới, giờ; thêm đặc trưng ánh sáng cho biến thể light. Ánh sáng là ADC thô, không phải lux. Bão hòa ánh sáng được thống kê riêng.

Huấn luyện lại các mô hình ΔSoil trên W01–W03, tham số Ridge/RF/HGB giữ lựa chọn W02–W03 đã đóng băng từ thí nghiệm trước; Linear không dò tham số. Đây là đánh giá theo thời gian, không phải chia ngẫu nhiên. W04–W05 là đối chiếu lịch sử đã từng xem; W08-R1 là phiên holdout mới, hoàn toàn không dùng để fit/chọn tham số. Các phiên cùng chu kỳ/chậu không được coi là nhiều thí nghiệm vật lý độc lập. Đầu ra `clip(soil_current + predicted_delta, 0, 100)`.

## Kết quả R1 sau đối soát tác động đầu dò

MAE/RMSE tính bằng **điểm phần trăm độ ẩm tương đối**.

| horizon | model | n | mae | rmse |
| --- | --- | --- | --- | --- |
| 30 | persistence | 338 | 0.3773 | 0.5630 |
| 30 | ridge_control | 338 | 5.3448 | 5.5219 |
| 30 | random_forest_control | 338 | 0.5135 | 0.6611 |
| 30 | hist_gradient_boosting_control | 338 | 0.4615 | 0.6207 |
| 30 | linear_regression_control | 338 | 6.1654 | 6.3732 |
| 30 | ridge_light | 338 | 5.1464 | 5.3145 |
| 30 | random_forest_light | 338 | 0.3485 | 0.5438 |
| 30 | hist_gradient_boosting_light | 338 | 0.4107 | 0.5907 |
| 30 | linear_regression_light | 338 | 5.9385 | 6.1368 |
| 60 | persistence | 253 | 0.4261 | 0.5164 |
| 60 | ridge_control | 253 | 12.9086 | 12.9186 |
| 60 | random_forest_control | 253 | 0.5181 | 0.6119 |
| 60 | hist_gradient_boosting_control | 253 | 0.4701 | 0.5528 |
| 60 | linear_regression_control | 253 | 15.5794 | 15.5954 |
| 60 | ridge_light | 253 | 12.5659 | 12.5758 |
| 60 | random_forest_light | 253 | 0.5152 | 0.6092 |
| 60 | hist_gradient_boosting_light | 253 | 0.4376 | 0.5173 |
| 60 | linear_regression_light | 253 | 14.6792 | 14.6977 |

Bảng đầy đủ W04/W05/R1, mô hình cũ/mới: `metrics-reviewed.csv`; sai số theo khoảng độ ẩm: `moisture-bins.csv`; số đặc trưng nằm ngoài miền train: `diagnostics.json`. Ridge/Linear ngoại suy kém trên phiên mới; RF/HGB bị giới hạn bởi phân bố huấn luyện. ΔSoil giảm rủi ro dự đoán độ ẩm tuyệt đối ngoài miền, nhưng không tự đảm bảo tổng quát hóa. Ánh sáng có lợi nhỏ với RF30, không đủ kết luận lợi ích ổn định ở cả hai horizon.

## Tích hợp và giới hạn vận hành

Thêm endpoint `/api/v1/web/devices/{device_id}/predict-real`, xác thực quản trị, Persistence real, hai horizon, lưu/truy xuất lịch sử; không ghi commands. UI phân biệt xem lại phiên lịch sử và dự báo hiện tại, hiển thị tên mô hình/nguồn/trạng thái. Checkbox chỉ xác nhận cho request và revision đang lưu, không sửa nhật ký gốc. Chặn thiếu lịch sử, mẫu lỗi, offline/cũ, reset, tưới gần đây, revision sai.

Đường dẫn mô hình cũ theo cấu hình launcher: `artifacts/offline-demo-v2/model/candidate.joblib`, LinearRegression synthetic30, SIM-ONLY/SIM-v1. Giữ nguyên file này; UI real sử dụng đường dẫn Persistence riêng thay vì trình bày chỉ số synthetic như thực nghiệm. `SG_AI_COMMANDS_ENABLED=false` trong cấu hình đã kiểm tra. Persistence30 và60 bằng nhau theo định nghĩa, không phải lỗi UI.

**Giới hạn:** endpoint hiện yêu cầu phiên đã kết thúc để đối soát; live chỉ nhận phiên vừa kết thúc còn đủ mới. Phiên cũ dùng replay, không được gọi là dự báo cây hiện tại. Chưa có khoảng tin cậy hay xác nhận nhiều chu kỳ độc lập; các cửa sổ chồng lấn không phải các mẫu độc lập. Chưa xác nhận phần cứng bằng các unit test. Không hứa độ chính xác 9.5 hoặc mô hình mới vượt baseline.

## Tệp thay đổi và kiểm thử

- `tools/audit_w08.py`, `tools/review_r1_intervention.py`: xuất/audit và đối soát tác động đầu dò.
- `ai/smart_green_ai/final_experiment.py`: fit đóng băng và đánh giá riêng.
- `backend/real_forecast.py`, `backend/app.py`, `backend/static/index.html`: endpoint/UI real hai horizon.
- `backend/backup_db.py`, `.gitignore`: tránh backup trùng tên, thêm float_status, tránh đưa backup bí mật vào Git.
- Tests backend/JS: dự báo, xác thực, lưu/lấy lịch sử, invalid/offline/reset, checkbox/revision và giữ bản nháp nhật ký.

Kết quả chạy cuối xem `pytest.txt`, `pytest.xml`, `dashboard-tests.txt`, `auto-tests.txt`. Các ca PostgreSQL chỉ được coi là PASS nếu thực sự chạy; SKIP không phải PASS. Kiểm thử mô phỏng không kích hoạt relay thật.

## Trình diễn bảo vệ

1. Chọn phiên W08-R1 đã lưu, đối chiếu hai lần tưới và mốc di chuyển đầu dò.
2. Chọn **Xem lại phiên đã kết thúc**, tích xác nhận nhật ký rồi chạy dự báo. Nêu rõ đây là dự báo tại cuối phiên lịch sử; không tuyên bố đã đo được độ ẩm tương lai ngoài phiên.
3. Giải thích baseline Persistence và hai horizon, nguồn real, khuyến nghị chỉ tư vấn, lịch sử dự báo lưu được.
4. Trình bày bảng so sánh và vì sao chưa triển khai mô hình phức tạp.
5. Minh họa từ chối dự báo với checkbox chưa xác nhận/dữ liệu không đủ bằng bộ test, không gây lỗi thiết bị đang vận hành.

## Xác nhận bàn giao ngày 25/11/2026

Đã khởi động backend bản mới với cấu hình hiện có, kiểm tra PostgreSQL không có phiên đang mở, AI commands vẫn false. Gọi API thật replay R1 revision8 thành công: 30/60 phút đều **41.677545%**, mốc dữ liệu khả dụng21:26 ngày24/11. Lưu hai bản ghi dự báo và đọc lại Dashboard thành công. Danh sách command trả về không tăng; endpoint không có thao tác tạo command. Bằng chứng `live-api-check.json`.

Đã xem Dashboard bằng trình duyệt: hiển thị **Xem lại dữ liệu lịch sử**, cả hai horizon, Persistence, dữ liệu thực và dòng “Không phải dự báo hiện tại”. Thiết bị đang Offline và dữ liệu cảm biến cũ được cảnh báo. Không mở AUTO hoặc kích hoạt relay. Luồng nút/checkbox được kiểm thử tự động38 ca; chưa thao tác đăng nhập và bấm dự báo bằng tay trong trình duyệt ở lần kiểm tra này.

Kiểm thử cuối: **221 Python PASS, 8 SKIP, 8 subtests PASS; 40 Dashboard PASS; 36 AUTO mô phỏng PASS**. Firmware native chạy riêng và manifest/hash, ZIP gốc, cửa sổ không vượt mốc di chuyển đều kiểm tra PASS. 8SKIP là các biến thể PostgreSQL cần database test riêng, không được coi là đã vượt qua.

Việc em cần làm: tải lại Dashboard, đăng nhập, chọn W08-R1 đã kết thúc, chọn xem lại lịch sử, xác nhận nhật ký và chạy dự báo. Chụp màn hình kết quả, dùng bảngmetrics trong báo cáo/slide. Trước nộp sao lưu PostgreSQL theo công cụ sẵn có và lưu code/báo cáo; không đưa runtime-env.json/backup chứa khóa vào Git. Không cần thu thêm gấp hoặc chỉnh firmware để chạy theo chỉ số tốt hơn. Nếu trình diễn cảm biến trực tiếp, kiểm tra Online và độ ổn định đầu dò trước, giữ AUTO OFF trong phần trình diễn AI.

## Sửa hồi quy checkbox ngày 25/11/2026

Người dùng phát hiện ô xác nhận dự báo tự bỏ tích sau nhịp refresh. Nguyên nhân: render() ghi đè bằng device.watering_history_complete. Đã bỏ việc ghi đè; polling không thay xác nhận của người dùng và không tự tích từ backend. Đổi phiên/thiết bị/chế độ hoặc hoàn tất request sẽ bỏ tích; sửa nhật ký chưa lưu vẫn bị chặn. Hai test hồi quy mới đạt PASS, tổng40 Dashboard tests PASS. Đây là chỉnh HTML/JavaScript, cần tải lại trang, không cần restart backend hay nạp firmware.

## Bảng so sánh trên Dashboard

Đã hiển thị MAE30/60 của9 biến thể trên W08-R1, 338/253 cửa sổ. Bảng cố định ghi rõ không đi theo phiên đang chọn và giới hạn dữ liệu đầu phiên; chỉ hiện cho garden-01 real. Script tools/publish_ai_comparison.py sinh số liệu từ metrics-reviewed.csv, nhúng SHA-256 nguồn. Không thay mô hình hoặc bơm. Test Dashboard41 PASS.
