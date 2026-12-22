# Bộ chọn AI theo lịch sử quá khứ — 22/12/2026

Nghiên cứu ngoại tuyến trên các phiên đã xem. R6 chỉ đến 22:34:58 ngày 21/12 (UTC+7); không lấy dữ liệu live, không đóng phiên, không dùng W12.

## Bộ chọn

Dùng cửa sổ 15 hoặc 60 phút đã đóng. Mức giảm = giá trị đầu − giá trị cuối; tổng dao động = tổng trị tuyệt đối thay đổi giữa các phút; độ nhất quán = mức giảm / tổng dao động. Khi mức giảm đạt 0,1 hoặc 0,3 điểm % và độ nhất quán đạt 0,25 hoặc 0,5, cho phép điều chỉnh AI hướng giảm. Nếu không, giữ nguyên giá trị hiện tại. Lịch sử thiếu, vượt biên phiên/hiệu chuẩn hoặc qua tưới quay về Persistence.

Có tám bộ ngưỡng, cộng hai đối chứng luôn bật/luôn tắt. Không dùng nhãn tương lai để bật AI. Bản tính dùng thời điểm phút đã đóng tương ứng các dự báo trước; không giả định giá trị của phút đang thu đã biết.

## Chọn bằng phiên trước

Đầu tiên chọn cấu hình và α theo lưới cũ, sau đó chọn gate bằng MAE tương đối trung bình đều theo nhóm chu kỳ. Chỉ dùng R1 để chọn cho R2/R3; R1 + R2/R3 để chọn cho R4; thêm R4 để chọn cho R6. Tất cả hàng gate tắt vẫn được tính trong kết quả toàn phiên.

| Phút | Phiên chấm | Cấu hình / lịch sử | α | Gate |
|---:|---|---|---:|---|
| 30 | R2_R3 | ridge/control/15 | 1.0 | always |
| 30 | R4 | ridge/control/60 | 0.75 | always |
| 30 | R6 | ridge/control/15 | 0.5 | always |
| 60 | R2_R3 | ridge/control/60 | 1.0 | always |
| 60 | R4 | ridge/control/60 | 0.75 | always |
| 60 | R6 | ridge/control/60 | 0.75 | always |

## Kết quả toàn phiên

Đơn vị sai số là điểm % trên thang cảm biến; skill dương tốt hơn Persistence. Fixed blend là cùng cấu hình/α nhưng không có bộ chọn.

| Phút | Phiên | Phương án | MAE | RMSE | Bias | Skill % | Tỷ lệ bật AI |
|---:|---|---|---:|---:|---:|---:|---:|
| 30 | R2_R3 | persistence | 0.3150 | 0.4804 | +0.2255 | +0.00 | 0.00% |
| 30 | R2_R3 | fixed_blend | 0.3138 | 0.4392 | -0.0668 | +0.39 | 100.00% |
| 30 | R2_R3 | selected_gate | 0.3138 | 0.4392 | -0.0668 | +0.39 | 100.00% |
| 30 | R4 | persistence | 0.8433 | 1.5454 | +0.1999 | +0.00 | 0.00% |
| 30 | R4 | fixed_blend | 0.9192 | 1.5699 | +0.3126 | -9.00 | 100.00% |
| 30 | R4 | selected_gate | 0.9192 | 1.5699 | +0.3126 | -9.00 | 100.00% |
| 30 | R6 | persistence | 0.1987 | 0.2705 | +0.0210 | +0.00 | 0.00% |
| 30 | R6 | fixed_blend | 0.3120 | 0.3801 | -0.2511 | -57.01 | 100.00% |
| 30 | R6 | selected_gate | 0.3120 | 0.3801 | -0.2511 | -57.01 | 100.00% |
| 60 | R2_R3 | persistence | 0.4647 | 0.6684 | +0.4104 | +0.00 | 0.00% |
| 60 | R2_R3 | fixed_blend | 0.4372 | 0.5547 | -0.1488 | +5.92 | 100.00% |
| 60 | R2_R3 | selected_gate | 0.4372 | 0.5547 | -0.1488 | +5.92 | 100.00% |
| 60 | R4 | persistence | 1.5266 | 2.4601 | +0.4362 | +0.00 | 0.00% |
| 60 | R4 | fixed_blend | 1.4975 | 2.3505 | +0.4690 | +1.91 | 100.00% |
| 60 | R4 | selected_gate | 1.4975 | 2.3505 | +0.4690 | +1.91 | 100.00% |
| 60 | R6 | persistence | 0.2471 | 0.3271 | +0.0409 | +0.00 | 0.00% |
| 60 | R6 | fixed_blend | 0.6631 | 0.7469 | -0.6385 | -168.35 | 100.00% |
| 60 | R6 | selected_gate | 0.6631 | 0.7469 | -0.6385 | -168.35 | 100.00% |

## Giới hạn

Đây là chọn tham số hồi cứu trên số ít chu kỳ, không phải kiểm thử mù hoặc xác nhận gate triển khai. Các mô hình gốc và hướng thử đã chịu ảnh hưởng từ kết quả nghiên cứu trước. Không báo ý nghĩa thống kê từ các cửa sổ phút chồng lấn. Nếu gate luôn tắt hoặc α=0, không được coi kết quả bằng baseline là đóng góp AI.

Ba mốc giờ tưới R6 được chấm với cùng lựa chọn từ các phiên trước. Bảng theo pha và theo bật/tắt gate nằm trong metrics.csv; không lựa riêng nhóm thắng để kết luận toàn bộ. Giữ nguyên tiêu chí phát triển trước đây và Persistence trên hệ thống đang chạy.

## Tái lập

Chạy `.venv-ai/bin/python tools/study_causal_gate_20261222.py` khi thư mục đầu ra chưa tồn tại. Có thể import rồi đổi OUT/DOC sang thư mục tạm để tái lập. Protocol lưu trước tính điểm; source hashes kiểm tra nguyên vẹn; không fit thêm mô hình gốc.

Artifacts: `artifacts/causal-gate-20261222/`; kiểm thử: `tools/tests/test_causal_gate.py`.
