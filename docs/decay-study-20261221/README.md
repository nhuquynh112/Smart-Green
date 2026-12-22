# Kiểm định W05 và thực nghiệm mô hình ít tham số — 21/12/2026

## Kết luận và phạm vi

Hoàn tất kiểm định offline, thống kê độ phủ và thử nghiệm có đối chứng trên dữ liệu đã lưu. Hàm mũ hai tham số không cải thiện ổn định. Ridge pha trộn cải thiện trung bình trên ba lượt tiến theo thời gian nhưng vẫn kém ở R4/30 phút và nhiều pha đầu sau tưới. Không đủ bằng chứng thay Persistence. Không thay backend, firmware, raw, cơ sở dữ liệu, mô hình triển khai hoặc quyền bơm.

W11-R6 được người dùng xác nhận đang thu. Không đọc dữ liệu phiên này, không dùng để fit/chọn tham số. Vai trò dự kiến: validation bổ sung sau kiểm định. W12 vẫn dành cho kiểm thử độc lập sau khi có ứng viên và protocol được chốt. Không tự đổi tên R6 thành W12.

## 1. W05: đối chiếu nhận định với bằng chứng

Các dự báo đã lưu của thí nghiệm delta 16/11 được đánh giá lại, không fit bằng W05. Phân nhóm theo soil tại thời điểm dự báo, không dùng giá trị tương lai để xếp nhóm. Tỷ trọng sai số là tổng sai số tuyệt đối của nhóm chia tổng sai số tuyệt đối trên cùng horizon. Các cửa sổ chồng lấn nên không phải 103 sự kiện độc lập.

| horizon | soil_bin | n | window_pct | mae | error_share_pct |
| --- | --- | --- | --- | --- | --- |
| 30 | [0,5) | 103 | 24.6411 | 1.8695 | 57.3428 |
| 30 | [10,20) | 94 | 22.4880 | 0.6569 | 18.3886 |
| 30 | [5,10) | 221 | 52.8708 | 0.3688 | 24.2686 |
| 60 | [0,5) | 103 | 26.5464 | 3.3499 | 61.7091 |
| 60 | [10,20) | 94 | 24.2268 | 1.3312 | 22.3792 |
| 60 | [5,10) | 191 | 49.2268 | 0.4658 | 15.9117 |

Ngưỡng điều tra cố định: soil hiện tại <5 và tăng >=3 điểm trong 30/60 phút. Có 30 cửa sổ 30 phút (hợp khoảng 15:03–16:02) và 60 cửa sổ 60 phút (14:33–16:32), giờ Việt Nam ngày 15/11. Tăng lớn nhất trong cửa sổ là 6,1031 và 6,2337 điểm. Đây là lát cắt chẩn đoán, không phải quy tắc loại tự động cho các phiên khác.

Toàn phiên: 927 mẫu, một boot, toàn bộ mode=OFF/pump_on=false. Từ cực tiểu lúc 15:28:42 (ADC2460, soil3,329%) tới cực đại sau đó lúc 18:39:13 (ADC2338, soil11,292%) tăng 7,963 điểm. Khoảng dài này khác mức tăng 6,2 điểm trong một cửa sổ 60 phút. Nhiệt độ hai đầu 31,7→31,5°C, RH69,7→71,7%. Hồ sơ người dùng xác nhận không tưới thêm trong W05.

![Đối chiếu W05](w05-context.png)

Bước nhảy rõ nhất ở telemetry lúc15:33:12: soil tăng4,8956điểm, ADC giảm75 mã so với mẫu trước; nhiệt độ tăng0,1°C, RHkhông đổi, pump_on=false và boot không đổi. Đến15:33:41 soil tăng thêm1,1097điểm. Chưa có bằng chứng thao tác vật lý để giải thích; chi tiết ở w05-raw-steps-over1pp.csv.

Tương quan Pearson giữa thay đổi soil và thay đổi nhiệt độ với lag1/5/30/60 phút chỉ khoảng 0,027–0,074. Đây không phải kiểm định bác bỏ mọi ảnh hưởng nhiệt; độ trễ, độ phân giải và một phiên quan sát hạn chế kết luận. Không tìm thấy bằng chứng xác định nguyên nhân trong các nguồn đã lưu. Chưa có phép đo nước rò, ẩm chuẩn hay nhiệt độ bản thân đầu dò; giữ nhãn “biến động chưa rõ nguyên nhân”. Không thêm bù nhiệt dựa riêng vào tương quan, không sửa raw và không loại cửa sổ chỉ vì model sai.

W04/W05 được ghi nhận là development/diagnostic từ lần nghiên cứu này; kết quả và nhãn holdout lịch sử giữ nguyên để truy xuất. Không dùng lại chúng làm test chưa nhìn thấy.

## 2. Độ phủ dữ liệu thực sự dùng được

Nguồn: các minute-frame đã kiểm định của W01–W03, W08-R1, W09, W10, R1, R2, R3, R4. Sáu nhóm chu kỳ vật lý: C1, C3, C4, R1, R2–R3, R4. R2/R3 là một chu kỳ; không tách hai nhóm để tăng cỡ mẫu độc lập. W06/W07 thiếu lịch sử, W08 lỗi, W11 có lỗi và thay vị trí, R5/wet-check chỉ phục vụ kiểm tra cảm biến: không đưa thêm vào fit trong nghiên cứu này.

Tái sử dụng cửa sổ v4: lịch sử60 phút liên tục, nhãn30/60 phút, không qua tưới/gap/quarantine, không nội suy. Vẫn yêu cầu đủ đặc trưng ánh sáng để so sánh cùng hàng với v4 mặc dù model mới không dùng ánh sáng; điều này có thể làm giảm độ phủ. “0–2h” ở đây không đại diện toàn bộ giờ đầu sau tưới.

| soil_bin | 30 | 60 |
| --- | --- | --- |
| [0,5) | 859 | 774 |
| [5,10) | 1154 | 1022 |
| [10,20) | 1592 | 1524 |
| [20,40) | 1664 | 1604 |
| [40,60) | 237 | 207 |
| [60,100] | 0 | 0 |

Tổng 5.506/5.131 cửa sổ trên sáu chu kỳ; đây là kho cửa sổ phát triển, không phải cỡ mẫu kiểm thử độc lập hay số hàng training của mỗi fold. Vùng20–60 đã có dữ liệu, vùng60–100 chưa có cửa sổ hợp lệ trong chính sách này. Không vì thiếu vùng cao mà tưới quá nhu cầu cây.

## 3. ADC và độ dao động quan sát

2511−979=1532, vì vậy 1 điểm soil tương ứng15,32 mã ADC trong vùng tuyến tính. Cải thiện MAE1,4411→1,4223 tương đương0,288 mã ADC, nhưng trung bình nhỏ hơn1 mã không tự chứng minh vô nghĩa thống kê.

Tính residual sau bỏ xu hướng tuyến tính riêng trong block10 phút, ít nhất15 mẫu, không gap>45 giây. R5: người dùng xác nhận không tác động; wet-check: chỉ phần trước tưới22:26:35. Đây là biến thiên quan sát, bao gồm nhiễu, trôi và thay đổi đất, không phải đo chuẩn độ chính xác hay phép xác lập dung sai tương đương.

| session | blocks | median_residual_SD_ADC | median_p95_abs_residual_ADC |
| --- | --- | --- | --- |
| R5 | 11 | 2.9918 | 4.9195 |
| wet_check_pre_water | 3 | 2.2091 | 3.6936 |

R5 SD residual trung vị2,992ADC≈0,195điểm; wet-check2,209ADC≈0,144điểm. Chỉ ở vùng khô, ít block; không suy rộng sang đất ướt hoặc thời gian60 phút. Chưa khóa dung sai “không kém hơn” từ các con số này. Cần phép đo lặp ổn định và đối chứng phù hợp nếu muốn tuyên bố tương đương theo độ bất định cảm biến.

## 4. Thực nghiệm có giới hạn và chống rò rỉ

Protocol được ghi và băm trước khi chạy. Hàm mũ b+(soil−b)exp(−h/τ): b trong0–100, τ trong5–10080 phút, fit riêng mỗi horizon bằng bình phương tối thiểu trọng số bằng nhau giữa chu kỳ. Đây là mô hình hồi quy về nền thực nghiệm; khi soil<b mô hình cho tăng, không phải mô hình vật lý đã được xác nhận. Giữ phiên bản này để báo cáo kết quả bất lợi, không tiếp tục sửa tham số dựa vào outer-fold.

Ridge dùng cấu hình v4 long_control_a1000_uniform. Với mỗi outer-fold, λ∈{0;0,25;0,5;0,75;1} được chọn theo MAE trên chu kỳ training cuối, fit trên các chu kỳ trước đó; hòa chọn λ nhỏ hơn. Sau chọn λ, fit lại toàn bộ training của outer-fold. Không dùng outer test chọn λ. Chỉ số đánh giá và clipping0–100 thống nhất.

Ba lượt forward: train các chu kỳ trước R1→đánh giáR1; bổ sungR1→R2–R3; bổ sungR2–R3→R4. Có kiểm tra nhãn training kết thúc trước đầu lịch sử test. Bổ sung LOCO sáu chu kỳ chỉ để phân tích độ nhạy hồi cứu: có thể train trên chu kỳ tương lai so với chu kỳ bị giữ lại, nên không phải kiểm thử tiến theo thời gian.

## 5. Kết quả forward

Skill=100×(1−MAE_model/MAE_Persistence). Trung bình và SD là giữa các chu kỳ (ddof=1), không tính hàng chồng lấn như thí nghiệm độc lập; không phải khoảng tin cậy. Trung bình skill khác tỷ lệ của hai MAE trung bình.

| horizon | model | cycles | mae_cycle_mean | mae_cycle_sd | skill_cycle_mean | skill_cycle_sd | worst_cycle_skill |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30 | decay | 3 | 0.5758 | 0.2549 | -10.7531 | 8.1947 | -17.1724 |
| 30 | decay_blend | 3 | 0.5573 | 0.2668 | -5.7241 | 9.9145 | -17.1724 |
| 30 | persistence | 3 | 0.5322 | 0.2763 | 0.0000 | 0.0000 | 0.0000 |
| 30 | ridge | 3 | 0.5402 | 0.3603 | 2.5196 | 15.6029 | -13.2587 |
| 30 | ridge_blend | 3 | 0.5174 | 0.3209 | 5.2256 | 11.7188 | -5.1409 |
| 60 | decay | 3 | 0.9931 | 0.5108 | -10.8182 | 8.2483 | -16.4708 |
| 60 | decay_blend | 3 | 0.9607 | 0.5344 | -4.8768 | 8.4469 | -14.6305 |
| 60 | persistence | 3 | 0.9228 | 0.5457 | 0.0000 | 0.0000 | 0.0000 |
| 60 | ridge | 3 | 0.8357 | 0.5766 | 11.3775 | 13.0408 | 1.9490 |
| 60 | ridge_blend | 3 | 0.8373 | 0.5793 | 11.2759 | 13.1517 | 1.6442 |

Ridge blend giảm tác hại R4/30 phút từ−13,26% xuống−5,14%, nhưng chưa hết suy giảm. 60 phút có skill trung bình11,28%, song R4 chỉ+1,64%; không đạt mức cải thiện rõ trên mọi chu kỳ. Hàm mũ blend quay về Persistence ở R2–R3 và R4 vì inner-validation chọn λ=0.

### MAE/RMSE/Bias/N theo chu kỳ

| horizon | cycle | model | n | mae | rmse | bias | skill_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30 | R1 | persistence | 1050 | 0.4383 | 0.6968 | 0.3806 | 0.0000 |
| 30 | R1 | decay | 1050 | 0.5136 | 0.7717 | 0.4741 | -17.1724 |
| 30 | R1 | decay_blend | 1050 | 0.5136 | 0.7717 | 0.4741 | -17.1724 |
| 30 | R1 | ridge | 1050 | 0.3597 | 0.5943 | 0.2547 | 17.9409 |
| 30 | R1 | ridge_blend | 1050 | 0.3597 | 0.5943 | 0.2547 | 17.9409 |
| 30 | R2_R3 | persistence | 1143 | 0.3150 | 0.4804 | 0.2255 | 0.0000 |
| 30 | R2_R3 | decay | 1143 | 0.3578 | 0.5197 | 0.2511 | -13.5641 |
| 30 | R2_R3 | decay_blend | 1143 | 0.3150 | 0.4804 | 0.2255 | 0.0000 |
| 30 | R2_R3 | ridge | 1143 | 0.3060 | 0.4315 | -0.0520 | 2.8767 |
| 30 | R2_R3 | ridge_blend | 1143 | 0.3060 | 0.4315 | -0.0520 | 2.8767 |
| 30 | R4 | persistence | 1391 | 0.8433 | 1.5454 | 0.1999 | 0.0000 |
| 30 | R4 | decay | 1391 | 0.8561 | 1.5355 | 0.2583 | -1.5228 |
| 30 | R4 | decay_blend | 1391 | 0.8433 | 1.5454 | 0.1999 | 0.0000 |
| 30 | R4 | ridge | 1391 | 0.9551 | 1.5865 | 0.3502 | -13.2587 |
| 30 | R4 | ridge_blend | 1391 | 0.8866 | 1.5575 | 0.2751 | -5.1409 |
| 60 | R1 | persistence | 1020 | 0.7771 | 1.1484 | 0.7643 | 0.0000 |
| 60 | R1 | decay | 1020 | 0.8908 | 1.2750 | 0.8810 | -14.6305 |
| 60 | R1 | decay_blend | 1020 | 0.8908 | 1.2750 | 0.8810 | -14.6305 |
| 60 | R1 | ridge | 1020 | 0.5730 | 0.9147 | 0.5412 | 26.2598 |
| 60 | R1 | ridge_blend | 1020 | 0.5730 | 0.9147 | 0.5412 | 26.2598 |
| 60 | R2_R3 | persistence | 1023 | 0.4647 | 0.6684 | 0.4104 | 0.0000 |
| 60 | R2_R3 | decay | 1023 | 0.5413 | 0.7363 | 0.3912 | -16.4708 |
| 60 | R2_R3 | decay_blend | 1023 | 0.4647 | 0.6684 | 0.4104 | 0.0000 |
| 60 | R2_R3 | ridge | 1023 | 0.4372 | 0.5547 | -0.1488 | 5.9237 |
| 60 | R2_R3 | ridge_blend | 1023 | 0.4372 | 0.5547 | -0.1488 | 5.9237 |
| 60 | R4 | persistence | 1361 | 1.5266 | 2.4601 | 0.4362 | 0.0000 |
| 60 | R4 | decay | 1361 | 1.5473 | 2.4253 | 0.5200 | -1.3533 |
| 60 | R4 | decay_blend | 1361 | 1.5266 | 2.4601 | 0.4362 | 0.0000 |
| 60 | R4 | ridge | 1361 | 1.4969 | 2.3215 | 0.4799 | 1.9490 |
| 60 | R4 | ridge_blend | 1361 | 1.5015 | 2.3833 | 0.4580 | 1.6442 |

### Theo pha của Ridge blend

| horizon | cycle | stratum | n | mae | rmse | bias | skill_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30 | R1 | 0-2h | 60 | 0.4211 | 0.4868 | 0.4200 | -22.4806 |
| 30 | R1 | 2-6h | 240 | 0.3911 | 0.4769 | 0.2885 | -6.0776 |
| 30 | R1 | over6h | 750 | 0.3447 | 0.6346 | 0.2307 | 26.3682 |
| 30 | R2_R3 | 0-2h | 60 | 0.3142 | 0.3814 | 0.2926 | -15.7713 |
| 30 | R2_R3 | 2-6h | 240 | 0.2401 | 0.3032 | 0.0889 | -5.9206 |
| 30 | R2_R3 | over6h | 843 | 0.3241 | 0.4647 | -0.1167 | 5.5800 |
| 30 | R4 | 0-2h | 60 | 0.5725 | 0.6538 | 0.5571 | 15.3225 |
| 30 | R4 | 2-6h | 240 | 0.6793 | 1.2181 | 0.5143 | 7.3384 |
| 30 | R4 | over6h | 1091 | 0.9495 | 1.6562 | 0.2069 | -8.3045 |
| 60 | R1 | 0-2h | 60 | 0.6833 | 0.7195 | 0.6833 | -6.4578 |
| 60 | R1 | 2-6h | 240 | 0.5387 | 0.6538 | 0.5259 | -16.7765 |
| 60 | R1 | over6h | 720 | 0.5753 | 0.9998 | 0.5344 | 35.6230 |
| 60 | R2_R3 | 0-2h | 60 | 0.4404 | 0.4947 | 0.4231 | 2.4595 |
| 60 | R2_R3 | 2-6h | 240 | 0.3479 | 0.4287 | 0.0721 | -13.9610 |
| 60 | R2_R3 | over6h | 723 | 0.4666 | 0.5950 | -0.2696 | 10.0585 |
| 60 | R4 | 0-2h | 60 | 0.9251 | 0.9849 | 0.9251 | 24.2459 |
| 60 | R4 | 2-6h | 240 | 1.1213 | 1.7344 | 0.9085 | 9.6466 |
| 60 | R4 | over6h | 1061 | 1.6201 | 2.5595 | 0.3297 | -0.7228 |

## 6. LOCO hồi cứu, sáu chu kỳ

| horizon | model | cycles | mae_cycle_mean | mae_cycle_sd | skill_cycle_mean | skill_cycle_sd | worst_cycle_skill |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 30 | decay | 6 | 0.5887 | 0.2614 | -9.2066 | 13.9688 | -35.3919 |
| 30 | decay_blend | 6 | 0.5398 | 0.2691 | 1.5014 | 6.6091 | -5.2772 |
| 30 | persistence | 6 | 0.5440 | 0.2525 | 0.0000 | 0.0000 | 0.0000 |
| 30 | ridge | 6 | 0.5841 | 0.2857 | -6.8413 | 13.3017 | -23.5792 |
| 30 | ridge_blend | 6 | 0.5520 | 0.2643 | -0.9452 | 2.0664 | -5.1409 |
| 60 | decay | 6 | 0.9562 | 0.4790 | -10.2839 | 16.5767 | -37.5015 |
| 60 | decay_blend | 6 | 0.8749 | 0.4927 | 1.2960 | 11.0040 | -13.2188 |
| 60 | persistence | 6 | 0.8750 | 0.4466 | 0.0000 | 0.0000 | 0.0000 |
| 60 | ridge | 6 | 0.8610 | 0.4063 | -3.2815 | 25.3040 | -34.4472 |
| 60 | ridge_blend | 6 | 0.8341 | 0.3963 | 2.3105 | 9.3534 | -7.8926 |

Kết quả LOCO không ổn định và không thay thế forward. Sáu chu kỳ ít, cùng cây/chậu/cảm biến; không suy rộng sang cây khác. Toàn bộ phân tầng theo soil, pha, MAE/RMSE/Bias và N ở metrics.csv, không chỉ trình bày các hàng có lợi.

## 7. Khóa nghiên cứu và W11-R6

Bốn artifact đối chứng cuối (Ridge blend và hàm mũ blend, mỗi loại hai horizon) fit trên dữ liệu cũ đã lưu trong frozen-research cùng frozen.json, checksum, phiên bản thư viện và λ chọn trên inner-validation. Chúng chưa được duyệt triển khai và không ghi đè model đang chạy. Không có ứng viên được tuyên bố vượt toàn bộ tiêu chí. can_trigger_pump=false; SG_AI_COMMANDS_ENABLED=false.

Trong lúc R6 thu: giữ đầu dò cố định, giữ nguồn/mạng, chỉ tưới khi cây cần, ghi mọi lần tưới hoặc sự cố. Không cần bắt đầu lại. Lần tưới đẫm20/12 khoảng09–10h là thông tin ước lượng do người dùng cung cấp; lượng chưa đo. Chưa xác minh từ DB rằng đây là mốc trước phiên R6; không tự điền giờ chính xác hoặc suy giờ tưới từ soil tăng.

Sau khi em kết thúc R6: xuất snapshot chỉ đọc, đối soát sự kiện, kiểm tra mã hiệu chuẩn/ADC/gap, phân đoạn và áp dụng protocol đã khóa. Nếu lịch sử tưới chỉ biết khoảng giờ, giữ khoảng bất định và báo phân tích độ nhạy theo hai đầu mốc; không chọn mốc cho sai số đẹp. Nếu không đủ điều kiện, giữ phiên ở vai trò kiểm tra cảm biến/coverage. R6 không tự trở thành W12. Không yêu cầu tưới thêm chỉ để lấp bin.

## 8. Kiểm thử, tái lập và giới hạn

9 kiểm thử offline đạt: nguồn bất biến, chu kỳ không trùng, purge thời gian, λ chọn bằng inner-validation, số liệu tính lại từ dự báo, hợp đồng hàm mũ, không đọc R6/W12, quyền bơm false. Đây không phải nghiệm thu phần cứng hoặc kiểm thử Backend. Input/output manifests lưu checksum. Thực nghiệm tạo đầu ra riêng và từ chối ghi đè kết quả đã có.

Lệnh từ gốc repo: `.venv-ai/bin/python tools/study_decay_20261221.py`, sau đó `tools/freeze_decay_study.py`, `tools/report_decay_study.py`; muốn chạy lại phải dùng thư mục output mới trong bản sao script/protocol có phiên bản. Kiểm tra: `.venv-ai/bin/python -m unittest discover -s tools/tests -p test_decay_study.py -v`.

Không có dữ liệu mới giả lập, không đổi nhãn lỗi để tăng điểm, không mở quyền bơm. Còn thiếu nguyên nhân W05, độ bất định cảm biến đủ tin cậy, dữ liệu sạch pha ẩm cao/giờ đầu sau tưới, kiểm thử độc lập W12 và nghiệm thu phần cứng.

## 9. Tệp tạo và chỉnh sửa

- Công cụ mới: `tools/study_decay_20261221.py`, `tools/freeze_decay_study.py`, `tools/report_decay_study.py`.
- Kiểm thử mới: `tools/tests/test_decay_study.py`.
- Đầu ra riêng: `artifacts/decay-study-20261221/` — nguồn và checksum, chẩn đoán W05, độ phủ, biến thiên, metrics, predictions, lựa chọn lambda, splits, model và khóa nghiên cứu.
- Báo cáo chuyên đề: thư mục này (`README.md`, `w05-context.png`).
- Cập nhật báo cáo chính: `docs/bao-cao-do-an-20261130/build_report.py`, Word, navigation manifest/page map và biên bản rà soát. Thêm mục 6.16–6.20; 41 trang chưa bìa, đã kiểm tra render và số trang.
- Không có sửa đổi dịch vụ, firmware, DB, raw, model đang triển khai hoặc nội dung W11-R6 trong lượt làm việc này.

Bộ đối chứng cuối chọn lambda Ridge 30/60 phút bằng 0/1, hàm mũ bằng 0/0. 30 phút quay về Persistence theo đúng validation, không ép model tạo khác biệt để trình diễn.
