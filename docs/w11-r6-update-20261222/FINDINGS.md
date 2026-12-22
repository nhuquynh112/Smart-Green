# Kết luận cập nhật R6 — 01:09 ngày 22/12/2026

Đã lấy snapshot PostgreSQL bằng giao dịch chỉ đọc đến **01:09:26 ngày 22/12/2026 UTC+7**. Phiên còn active, end=null. Thêm **309 mẫu**, tổng **3.461 mẫu**, thời lượng phiên khoảng **28 giờ 50 phút 42 giây**. Toàn bộ 3.152 mẫu cũ khớp nguyên vẹn.

## Kết quả sau đối soát nhật ký

Người thu đã xác nhận “không có” khi được hỏi về tưới, tác động đầu dò/chậu hoặc sự cố sau 22:34 ngày 21/12. Xác nhận được áp dụng cho đoạn bổ sung đến cutoff 01:09:26 ngày 22/12. Nhật ký đoạn này đã được đối soát; không mở rộng kết luận sang dữ liệu sau cutoff. Giờ tưới trước phiên vẫn là ước lượng 09–10h ngày 20/12.

Không thay mô hình hoặc chọn lại tham số: giữ Ridge control lịch sử 15 phút, α=0,5 cho dự báo 30 phút; Ridge control lịch sử 60 phút, α=0,75 cho dự báo 60 phút. Gate đã chọn là always nên trùng mô hình kết hợp.

| Phạm vi | Dự báo | Số cửa sổ | MAE Persistence | MAE kết hợp | Skill |
|---|---:|---:|---:|---:|---:|
| Toàn bộ phiên đến cutoff | 30 phút | 1.640 | **0,2343** | 0,3387 | −44,55% |
| Toàn bộ phiên đến cutoff | 60 phút | 1.610 | **0,2852** | 0,6743 | −136,44% |
| Tất cả cửa sổ mới đủ nhãn | 30 phút | 155 | **0,5753** | 0,5944 | −3,32% |
| Tất cả cửa sổ mới đủ nhãn | 60 phút | 155 | **0,6426** | 0,7793 | −21,26% |
| Dự báo bắt đầu từ 22:35 ngày 21/12 | 30 phút | 124 | 0,5659 | **0,5207** | +7,98% |
| Dự báo bắt đầu từ 22:35 ngày 21/12 | 60 phút | 94 | 0,6975 | **0,5335** | +23,52% |

MAE tính bằng điểm % trên thang cảm biến. Ba phạm vi đã được định nghĩa trong update-protocol.json trước tính điểm, không chọn mốc theo sai số quan sát được. “Mới đủ nhãn” còn gồm dự báo bắt đầu trước cutoff cũ nhưng mới thu đủ tương lai. “Bắt đầu từ 22:35” loại nhóm chuyển tiếp này; nhãn của tất cả cửa sổ đều trước phút cutoff mới.

**Có lợi thế cục bộ trên đoạn bắt đầu dự báo sau cutoff cũ, nhưng chưa thắng toàn phiên hoặc toàn bộ cửa sổ mới đủ nhãn.** Không xem hai nhóm có lợi thế là hai chu kỳ độc lập, không tuyên bố AI đã khái quát tốt hoặc đủ triển khai. Đây vẫn là phát triển lặp lại trong cùng R6, không phải kiểm thử mù mới.

Đổi giờ tưới trong ba mốc đã định 09:00, 09:30:44, 10:00 không đổi dấu lợi thế trên nhóm bắt đầu từ 22:35: khoảng 7,97–7,99% ở 30 phút và 23,50–23,54% ở 60 phút. Không chỉnh lại lựa chọn theo kịch bản có điểm đẹp nhất.

## Dữ liệu và kiểm chứng

Toàn snapshot không mất sequence, không ADC=0/soil invalid, một boot ID, nhịp mẫu 29–31 giây. Soil mẫu cuối 37,14099%, so với mẫu cuối bản trước 38,25065%; không suy ra độ ẩm đất thực tuyệt đối hoặc nhu cầu tưới từ thang phần trăm này.

Kiểm tra lại nguồn dữ liệu cũ khớp nguyên vẹn; dự báo và nhãn cũ của cấu hình đã chọn khớp ở phần giao nhau. Tính lại độc lập MAE/RMSE và số hàng cho cả sáu tổ hợp chân trời/kịch bản; kiểm tra mọi nhãn trước cutoff phút đã đóng. Mã đánh giá gốc và mô hình gốc được giữ nguyên, không chạy fit/select, không dùng W12, không đóng phiên hoặc đổi quyền điều khiển bơm.

Giữ Persistence trên hệ thống hiện tại. Đã đối soát đoạn bổ sung theo xác nhận của người thu; số liệu và kết luận không thay đổi. Protocol ban đầu giữ nguyên, đọc cùng review-addendum-20261222.json.

[Chi tiết phương pháp và bảng điểm](README.md). Artifacts: `artifacts/w11-r6-update-20261221T180926Z/` (tên thư mục dùng UTC; báo cáo dùng UTC+7).
