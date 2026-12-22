# Thử nghiệm giảm mức điều chỉnh AI — 22/12/2026

Nghiên cứu ngoại tuyến trên dự báo đã lưu. R6 dùng bản chụp đến 22:34:58 ngày 21/12 (UTC+7), vẫn đang thu theo xác nhận người dùng. Không đọc DB, không đóng phiên, không thay mô hình triển khai và không dùng W12.

## Thiết kế

Dự báo kết hợp = Persistence + α × (dự báo mô hình đã chặn trong [0,100] − Persistence). Thử α = 0; 0,1; 0,25; 0,5; 0,75; 1 cho tám cấu hình Ridge/HGB × control/VPD × lịch sử 15/60 phút. α=0 chính là Persistence, không được coi là đóng góp AI.

Chọn cấu hình và α bằng trung bình MAE tương đối so với Persistence, mỗi nhóm chu kỳ có trọng số bằng nhau. R1 dùng chọn cho R2/R3; R1 và R2/R3 chọn cho R4; cả ba nhóm trước chọn cho R6. Không dùng nhãn của phiên đang được chấm để chọn. Mọi cấu hình được so trên cùng timestamp đủ lịch sử 60 phút.

Đây là phân tích phát triển hồi cứu: đã xem kết quả R6 và các nghiên cứu trước. Các mô hình gốc dùng huấn luyện mở rộng qua các fold; riêng R6 tái sử dụng mô hình fold R4, chưa huấn luyện thêm bằng R4. Không gọi kết quả này là kiểm thử mù hoặc chứng nhận gate triển khai.

## Cấu hình được chọn từ các phiên trước

| Chân trời | Phiên chấm | Phiên chọn | Mô hình | Lịch sử | α |
|---:|---|---|---|---:|---:|
| 30 | R2_R3 | R1 | ridge/control | 15 | 1.0 |
| 30 | R4 | R1, R2_R3 | ridge/control | 60 | 0.75 |
| 30 | R6 | R1, R2_R3, R4 | ridge/control | 15 | 0.5 |
| 60 | R2_R3 | R1 | ridge/control | 60 | 1.0 |
| 60 | R4 | R1, R2_R3 | ridge/control | 60 | 0.75 |
| 60 | R6 | R1, R2_R3, R4 | ridge/control | 60 | 0.75 |

## Sai số trên phiên kế tiếp

MAE/RMSE/Bias tính bằng điểm % trên thang cảm biến. Skill dương là tốt hơn Persistence. Unshrunk là cùng cấu hình được chọn nhưng α=1.

| Phút | Phiên | Mô hình | MAE | RMSE | Bias | Skill % |
|---:|---|---|---:|---:|---:|---:|
| 30 | R2_R3 | persistence | 0.3150 | 0.4804 | +0.2255 | +0.00 |
| 30 | R2_R3 | unshrunk | 0.3138 | 0.4392 | -0.0668 | +0.39 |
| 30 | R2_R3 | selected_blend | 0.3138 | 0.4392 | -0.0668 | +0.39 |
| 30 | R4 | persistence | 0.8433 | 1.5454 | +0.1999 | +0.00 |
| 30 | R4 | unshrunk | 0.9551 | 1.5865 | +0.3502 | -13.26 |
| 30 | R4 | selected_blend | 0.9192 | 1.5699 | +0.3126 | -9.00 |
| 30 | R6 | persistence | 0.1987 | 0.2705 | +0.0210 | +0.00 |
| 30 | R6 | unshrunk | 0.5435 | 0.6231 | -0.5232 | -173.46 |
| 30 | R6 | selected_blend | 0.3120 | 0.3801 | -0.2511 | -57.01 |
| 60 | R2_R3 | persistence | 0.4647 | 0.6684 | +0.4104 | +0.00 |
| 60 | R2_R3 | unshrunk | 0.4372 | 0.5547 | -0.1488 | +5.92 |
| 60 | R2_R3 | selected_blend | 0.4372 | 0.5547 | -0.1488 | +5.92 |
| 60 | R4 | persistence | 1.5266 | 2.4601 | +0.4362 | +0.00 |
| 60 | R4 | unshrunk | 1.4969 | 2.3215 | +0.4799 | +1.95 |
| 60 | R4 | selected_blend | 1.4975 | 2.3505 | +0.4690 | +1.91 |
| 60 | R6 | persistence | 0.2471 | 0.3271 | +0.0409 | +0.00 |
| 60 | R6 | unshrunk | 0.8772 | 0.9684 | -0.8650 | -254.99 |
| 60 | R6 | selected_blend | 0.6631 | 0.7469 | -0.6385 | -168.35 |

## Chẩn đoán R6

So sánh phân bố phút hợp lệ từng biến với các nguồn huấn luyện của mô hình fold R4, không bao gồm R4. Đây là phân bố nguồn, không phải chỉ những hàng đủ cửa sổ huấn luyện; trọng số theo số phút. Ngoài khoảng 5–95% không đồng nghĩa ngoài toàn bộ miền huấn luyện và không chứng minh nguyên nhân.

| Biến | Trung vị nguồn train | Khoảng 5–95% train | Trung vị R6 | R6 ngoài khoảng 5–95% |
|---|---:|---|---:|---:|
| soil_pct | 15.062 | 3.557–40.863 | 39.295 | 0.0% |
| temperature_c | 32.000 | 29.700–33.100 | 31.500 | 0.0% |
| humidity_pct | 67.650 | 57.850–76.400 | 62.850 | 41.7% |
| minutes_since_water | 888.900 | 62.005–3186.700 | 1436.267 | 0.0% |

`delta-diagnostics.csv` lưu mức thay đổi thực đo và mức điều chỉnh của từng mô hình. `metrics.csv` tách đoạn thay đổi thực ≤0,2 hoặc >0,2 điểm %; phân nhóm dùng nhãn tương lai chỉ để chẩn đoán, tuyệt đối không làm tín hiệu chọn mô hình khi dự báo. Phân nhóm theo pha sau tưới cũng được báo cáo.

## Giới hạn và quyết định

Không chọn tiếp α bằng điểm R6 sau khi xem bảng. Đánh giá ba mốc giờ tưới 09:00, 09:30:44 và 10:00 nằm trong metrics.csv, dùng cùng cấu hình/α đã chọn từ lịch sử. Không xem các cửa sổ chồng lấn là quan sát độc lập, không công bố ý nghĩa thống kê.

Giữ mô hình triển khai Persistence. Kết quả của phép giảm điều chỉnh là bằng chứng phát triển, chưa chứng minh tiết kiệm nước hoặc lợi ích cho cây. Gate phát triển cũ không bị hạ thấp. Muốn đánh giá độc lập phải khóa ứng viên, pipeline và tiêu chí trước dữ liệu mới; W12 vẫn dành riêng.

## Tái lập

Chạy `.venv-ai/bin/python tools/study_shrinkage_20261222.py` khi thư mục đầu ra chưa tồn tại. Script từ chối ghi đè. Protocol được lưu trước tính điểm; manifest kiểm tra nguồn và kết quả. Có thể tái lập ở thư mục tạm bằng cách đổi OUT và DOC khi import module.

Artifacts: `artifacts/shrinkage-20261222/`; mã: `tools/study_shrinkage_20261222.py`.
