# Đối chứng lịch sử 15/60 phút, HGB và VPD — 21/12/2026



## Kết luận

Đã hoàn thành 48 lượt fit cố định trên dữ liệu cũ. Chưa có cấu hình thắng Persistence ở cả ba lượt forward tại từng horizon trên tập cửa sổ chung. VPD không cải thiện nhất quán; HGB không thay thế được Ridge/Persistence tổng thể. Lịch sử 15 phút mở lại một số cửa sổ đầu sau tưới và sau gián đoạn. HGB control 15 phút có tín hiệu thuận lợi ở horizon 60 phút trong khoảng 15–60 phút sau tưới, nhưng chỉ ba chu kỳ phát triển đã được xem, mỗi chu kỳ 45 cửa sổ chồng lấn. Chưa có kiểm thử độc lập.

Giữ mô hình triển khai Persistence; can_trigger_pump=false và SG_AI_COMMANDS_ENABLED=false. Không thay firmware, Backend hoặc dữ liệu gốc. Không đọc W11-R6/W12 hay PostgreSQL live.

## Thiết kế đã ghi trước lượt chạy

Protocol: artifacts/history-vpd-20261221/protocol.json; băm lưu trong completion.json. Hai horizon × hai lịch sử × hai nhóm đặc trưng × hai thuật toán × ba fold = 48 fit. Ridge alpha=1000; HGB 100 vòng, 3 lá tối đa, learning rate=0,05, min leaf=20, L2=10, seed42, không early stopping ngẫu nhiên. Không tìm thêm tham số theo kết quả.

Các lượt forward: train C1/C3/C4 → R1; thêm R1 → R2–R3; thêm R2–R3 → R4. Không tách R2/R3 thành hai chu kỳ. Có kiểm tra nhãn train trước lịch sử test và chu kỳ không giao nhau. Đây vẫn là đánh giá phát triển hồi cứu.

Giữ chính sách chất lượng cũ và yêu cầu ánh sáng hợp lệ của cohort v4 để đối chiếu. Không loại thêm mẫu dựa trên sai số. VPD được tính từ nhiệt độ/độ ẩm khí cùng thời điểm: 0,6108·exp(17,27T/(T+237,3))·(1−RH/100), đơn vị kPa, cộng trung bình 16 mốc và xu hướng 15 phút quá khứ. Không dùng VPD tương lai, không đồng nhất với bốc thoát hơi thực tế hoặc VPD tại lá. Cơ sở: [FAO-56, chương 3](https://www.fao.org/4/x0490e/x0490e07.htm).

Lịch sử 15 phút có thêm mẫu train; so sánh trên test chung kiểm soát tập đánh giá nhưng không phải ablation chỉ thay đặc trưng với train giữ nguyên. Kết quả trên phần bổ sung được báo riêng; không gộp để làm đẹp mức cải thiện. Lượng tưới và tổng ADC ánh sáng chưa thêm do thiếu lượng đo ở một số phiên và ADC chưa phải bức xạ.

## 1. R4: sai số nằm ở đâu?

Ridge v4 control không dùng ánh sáng. Ở 30 phút, phần sau 6 giờ có MAE 1,0513 so với Persistence 0,8767, skill −19,91%; hai pha trước đó cải thiện 29,92% và 12,97%. Phần sau 6 giờ đóng góp thêm 190,48 tổng sai số tuyệt đối, bù trừ một phần bởi mức giảm 34,95 ở hai pha đầu. Như vậy suy giảm tổng thể chủ yếu ở pha muộn.

Nhóm có ít nhất một mẫu ADC ánh sáng=4095 trong lịch sử 60 phút có 1.063 cửa sổ, skill −11,89%; nhóm còn lại 328 cửa sổ, skill −22,08%. Đây là tỷ lệ cửa sổ có bão hòa trong lịch sử, khác tỷ lệ mẫu bão hòa 55,08%. Không đủ cơ sở kết luận ánh sáng gây sai số. Không có bước soil theo phút ≥3 điểm trong tương lai của các cửa sổ đang chấm; điều này không loại trừ biến động tích lũy nhiều phút.

Bảng theo giờ, mức soil, bão hòa và pha: r4-diagnostics.csv. Timestamps và giá trị từng cửa sổ: r4-diagnostic-windows-{30,60}.csv. Đặc trưng bước nhảy tương lai chỉ dùng để chẩn đoán, không đưa vào mô hình hay chính sách loại mẫu.

## 2. Số cửa sổ

| horizon | history | fold | cohort | n |
| --- | --- | --- | --- | --- |
| 30 | 15 | R1 | all | 1095 |
| 30 | 15 | R1 | common | 1050 |
| 30 | 15 | R1 | extra15 | 45 |
| 30 | 60 | R1 | all | 1050 |
| 30 | 60 | R1 | common | 1050 |
| 30 | 15 | R2_R3 | all | 1323 |
| 30 | 15 | R2_R3 | common | 1143 |
| 30 | 15 | R2_R3 | extra15 | 180 |
| 30 | 60 | R2_R3 | all | 1143 |
| 30 | 60 | R2_R3 | common | 1143 |
| 30 | 15 | R4 | all | 1436 |
| 30 | 15 | R4 | common | 1391 |
| 30 | 15 | R4 | extra15 | 45 |
| 30 | 60 | R4 | all | 1391 |
| 30 | 60 | R4 | common | 1391 |
| 60 | 15 | R1 | all | 1065 |
| 60 | 15 | R1 | common | 1020 |
| 60 | 15 | R1 | extra15 | 45 |
| 60 | 60 | R1 | all | 1020 |
| 60 | 60 | R1 | common | 1020 |
| 60 | 15 | R2_R3 | all | 1203 |
| 60 | 15 | R2_R3 | common | 1023 |
| 60 | 15 | R2_R3 | extra15 | 180 |
| 60 | 60 | R2_R3 | all | 1023 |
| 60 | 60 | R2_R3 | common | 1023 |
| 60 | 15 | R4 | all | 1406 |
| 60 | 15 | R4 | common | 1361 |
| 60 | 15 | R4 | extra15 | 45 |
| 60 | 60 | R4 | all | 1361 |
| 60 | 60 | R4 | common | 1361 |

Common: cùng timestamps giữa hai lịch sử. Extra15: phần chỉ lịch sử 15 phút dùng được. R1 và R4 mỗi phiên thêm 45 cửa sổ/horizon, đều pha đầu; R2–R3 thêm 180, gồm 45 pha đầu và 135 pha muộn sau các ranh giới/gián đoạn. Không gọi cả 180 là dữ liệu ngay sau tưới.

## 3. Skill trên tập cửa sổ chung (%)

### Horizon 30 phút

| history | variant | model | R1 | R2_R3 | R4 |
| --- | --- | --- | --- | --- | --- |
| 15 | control | hgb | -2.4193 | 5.3696 | -15.1132 |
| 15 | control | ridge | 19.0626 | 0.3900 | -9.1763 |
| 15 | vpd | hgb | -2.6753 | 7.4363 | -20.4576 |
| 15 | vpd | ridge | 17.8828 | -0.7392 | -10.4199 |
| 60 | control | hgb | -13.4434 | -0.4916 | -16.3121 |
| 60 | control | ridge | 17.9409 | 2.8767 | -13.2587 |
| 60 | vpd | hgb | -12.0963 | 0.8604 | -22.6248 |
| 60 | vpd | ridge | 15.9033 | 1.2980 | -16.0874 |

### Horizon 60 phút

| history | variant | model | R1 | R2_R3 | R4 |
| --- | --- | --- | --- | --- | --- |
| 15 | control | hgb | -7.3635 | 7.4745 | -10.4524 |
| 15 | control | ridge | 22.9525 | 0.8202 | -2.5945 |
| 15 | vpd | hgb | -10.6441 | 8.3720 | -14.2886 |
| 15 | vpd | ridge | 19.8167 | -1.5015 | -4.2983 |
| 60 | control | hgb | -25.5162 | 4.9700 | 0.5083 |
| 60 | control | ridge | 26.2598 | 5.9237 | 1.9490 |
| 60 | vpd | hgb | -14.8946 | 5.5877 | -1.7170 |
| 60 | vpd | ridge | 22.7313 | 4.0178 | -1.0920 |

Dương là giảm MAE; âm là tăng MAE. Không ứng viên nào thắng cả ba chu kỳ ở một horizon trên tập chung. MAE/RMSE/Bias/N đầy đủ cho mọi cấu hình và từng pha nằm trong metrics.csv.

## 4. Phần đầu sau tưới được bổ sung

| horizon | fold | n | mae | rmse | bias | skill_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 30 | R1 | 45 | 1.1214 | 1.3044 | 1.1214 | -0.0129 |
| 30 | R2_R3 | 45 | 0.7010 | 0.7647 | 0.6964 | 28.8242 |
| 30 | R4 | 45 | 0.5542 | 0.7413 | -0.4966 | 13.8457 |
| 60 | R1 | 45 | 1.5355 | 1.7943 | 1.5355 | 8.8196 |
| 60 | R2_R3 | 45 | 0.8717 | 1.0001 | 0.8681 | 36.0332 |
| 60 | R4 | 45 | 0.7004 | 0.8918 | -0.6409 | 44.1468 |

HGB control 15 phút tại 60 phút cải thiện 8,82% / 36,03% / 44,15% trên R1 / R2–R3 / R4 ở phần bổ sung đầu sau tưới. Ở 30 phút, R1 gần như hòa và hơi kém (−0,013%). Không coi các cửa sổ chồng lấn là 45 chu kỳ độc lập; không triển khai bộ chọn theo pha sau khi nhìn kết quả này. Cần khóa giả thuyết, cách chọn mô hình và kiểm chứng trên chu kỳ mới có tưới được ghi nhận.

## 5. W11-R6 và công việc tiếp theo

Người thu xác nhận không tưới trong R6; xem R6_USER_CONFIRMATION.md. Phiên vẫn có thể kiểm tra giai đoạn không tưới, nhưng không kiểm chứng được lợi thế trên pha ngay sau một lần tưới mới. Không tự xem R6 là chu kỳ độc lập nếu cùng lần tưới trước với phiên khác. Không yêu cầu tưới để tạo dữ liệu.

Ưu tiên giữ cảm biến cố định và ghi nhật ký đúng thực tế. Khi R6 đóng, kiểm định metadata, dữ liệu và lịch sử trước phiên; giữ giới hạn kết luận theo pha có dữ liệu. Nghiên cứu thêm cơ chế pha muộn của R4 trước khi chọn ứng viên. Không đổi W12 thành tập chỉnh tham số.

## 6. Kiểm chứng và tệp

7 kiểm thử đạt: đơn vị VPD; số cửa sổ sớm được khôi phục; sửa dữ liệu tương lai không đổi đặc trưng quá khứ; loại cửa sổ qua tưới/khoảng thiếu; khớp cohort và đặc trưng 60 phút v4; công thức chỉ số; tách chu kỳ/thời gian và checksum input, không dùng R6/W12. Dữ liệu synthetic trong test chỉ kiểm tra logic, không góp vào kết quả mô hình.

Mã nguồn: tools/study_history_vpd_20261221.py, tools/report_history_vpd_20261221.py, tools/tests/test_history_vpd.py. Artifact: protocol.json, completion.json, splits.json, coverage.csv, metrics.csv, predictions-*.csv, r4-diagnostics.csv, các model nghiên cứu *.joblib. Các kết quả âm được giữ. Không tự sửa báo cáo cũ hoặc manifest mô hình đã khóa.
