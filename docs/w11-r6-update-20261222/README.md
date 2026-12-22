# R6 — cập nhật bản chụp 01:09 ngày 22/12/2026

Cutoff chính xác: 01:09:26 ngày 22/12/2026 UTC+7. Phiên vẫn mở trong DB. Bản trước đến 22:34:58 ngày 21/12; toàn bộ 3.152 mẫu cũ khớp nguyên vẹn, bổ sung 309 mẫu, tổng 3.461 mẫu. Chỉ chụp bằng giao dịch đọc; không đóng phiên hoặc sửa DB.

## Phương pháp

Giữ nguyên 16 mô hình gốc và hai cấu hình/α/gate đã chọn trước lần chụp mới. Không huấn luyện, không chọn lại tham số hoặc gate. Đây là đánh giá phát triển lặp lại trong cùng phiên, không phải kiểm thử mù độc lập. W12 không được sử dụng.

Đánh giá toàn bộ cửa sổ đủ lịch sử chung; newly_available gồm các cửa sổ mới đủ nhãn, có thể bắt đầu trước cutoff cũ. new_origins chỉ gồm dự báo từ 22:35 ngày 21/12 trở đi, có đủ nhãn quan sát trước cutoff mới. Không chấm tương lai chưa thu được.

## Chất lượng

Nhịp mẫu 29–31 giây; thiếu sequence 0; ADC=0 0; soil invalid 0; boot IDs 1; bước đất lớn nhất 2.0888 điểm %. Không có sự kiện bơm hoặc lệnh trong snapshot. Các chỉ số chi tiết lưu ở quality.json.

Nhật ký DB vẫn history_complete=false và không bị sửa. Người thu đã xác nhận không tưới, không tác động đầu dò/chậu và không có sự cố trong đoạn bổ sung đến cutoff mới. Đã lưu user-confirmation-20261222.json và review-addendum-20261222.json; điểm số giữ nguyên. Giờ tưới trước phiên vẫn là ước lượng 09–10h.

## Điểm các phương án đã chốt

MAE tính bằng điểm % cảm biến. Gate đã chọn là always nên trùng fixed blend. Kịch bản tham chiếu giờ tưới 09:30:44; ba mốc 09–10h nằm trong CSV.

| Phút | Phạm vi | N | Phương án | MAE | RMSE | Bias | Skill % |
|---:|---|---:|---|---:|---:|---:|---:|
| 30 | all | 1640 | persistence | 0.2343 | 0.3426 | +0.0321 | +0.00 |
| 30 | all | 1640 | fixed_blend | 0.3387 | 0.4293 | -0.2434 | -44.55 |
| 30 | newly_available | 155 | persistence | 0.5753 | 0.7355 | +0.1385 | +0.00 |
| 30 | newly_available | 155 | fixed_blend | 0.5944 | 0.7526 | -0.1694 | -3.32 |
| 30 | new_origins | 124 | persistence | 0.5659 | 0.7448 | +0.3143 | +0.00 |
| 30 | new_origins | 124 | fixed_blend | 0.5207 | 0.6843 | +0.0104 | +7.98 |
| 60 | all | 1610 | persistence | 0.2852 | 0.3914 | +0.0519 | +0.00 |
| 60 | all | 1610 | fixed_blend | 0.6743 | 0.7659 | -0.6273 | -136.44 |
| 60 | newly_available | 155 | persistence | 0.6426 | 0.7664 | +0.1550 | +0.00 |
| 60 | newly_available | 155 | fixed_blend | 0.7793 | 0.9256 | -0.5223 | -21.26 |
| 60 | new_origins | 94 | persistence | 0.6975 | 0.8304 | +0.5510 | +0.00 |
| 60 | new_origins | 94 | fixed_blend | 0.5335 | 0.6371 | -0.1147 | +23.52 |

## Kiểm chứng và phạm vi kết luận

Các dự báo cũ và nhãn cũ của cấu hình được chọn khớp nguyên vẹn trong phần chồng lấn. SHA256 kiểm tra snapshot, lựa chọn cố định và mã; không có bước fit/select. Các cửa sổ phút chồng lấn không phải các chu kỳ độc lập.

Tệp nguồn và kết quả: `artifacts/w11-r6-update-20261221T180926Z`. Mã đánh giá mô hình gốc giữ nguyên: `tools/evaluate_r6_interim_20261221.py`; báo cáo cập nhật: `tools/report_r6_update_20261222.py`. Đọc cùng phụ lục đối soát nếu có.
