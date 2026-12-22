# Hoàn thiện Bước 2–4 ngày 22/12/2026

## Phần đã chỉnh

- Thay tóm tắt bằng nguyên văn đoạn được đề xuất trong kế hoạch mới.
- Chương 6 có ba phần chính: 6.1 Dữ liệu có dùng được không; 6.2 Học máy có hơn Persistence không; 6.3 Hệ thống chạy thế nào.
- Thêm hai biểu đồ W11-R1/W11-R4, bảng kết quả v4 trên cùng cửa sổ và bảng sai số theo pha của đúng Ridge v4, không nhầm với Ridge pha trộn.
- Giữ phân tích W05 trong phần chính, một ví dụ lỗi ADC và bảng tổng hợp phiên; chuyển chi tiết sang phụ lục.
- Phụ lục C: so sánh lịch sử W04–W05 và W10. Phụ lục D: dữ liệu công khai. Phụ lục E: hàm mũ/pha trộn. Phụ lục F: lịch sử 15/60 phút, HGB/VPD. Phụ lục G: kiểm định W10, MAE/RMSE/Bias v4, độ phủ và biến thiên cảm biến.
- Chương 7 trả lời lần lượt ba câu hỏi tại mục 1.5, sau đó nêu hạn chế và hướng phát triển.
- Đổi mã ứng viên sang tên “Ridge v4” trong diễn giải, giữ ánh xạ khóa nguồn ở phần truy xuất. Đánh lại số bảng, hình, mục và danh mục sau khi di chuyển.
- Bổ sung nội dung có đối chiếu tài liệu học thuật tại 4.6.2; ghi rõ phạm vi đã đọc trong nhật ký tài liệu đi kèm.

## Những thay đổi số mục quan trọng

| Vị trí trước | Vị trí mới |
|---|---|
| 6.1.1 và Bảng 6.2, so sánh W04–W05 | C.1 và Bảng C.1 |
| 6.5.2, RF-control trên W10 | C.2.2 |
| 6.9, bảng skill v4 | 6.2.1 |
| 6.10–6.11, Dashboard | 6.3.1–6.3.2 |
| 6.14, thử nghiệm dữ liệu công khai | D.1 |
| 6.15, MAE/RMSE/Bias v4 | G.2 |
| 6.16, phân tích W05 | 6.2.5 |
| 6.18–6.20, hàm mũ và pha trộn | E.1–E.3 |
| 6.21–6.22, HGB/VPD | F.1–F.2 |

## Phạm vi bàn giao

Đây là bản biên tập Bước 2–4, chờ thông tin Bước 1. Bộ bằng chứng có danh sách tệp và hash; COMMIT.txt ghi commit biên tập. Commit này không chứng nhận toàn bộ mã Backend/firmware đang chạy và không xác nhận nghiệm thu phần cứng. Không gộp thay đổi ứng dụng ngoài phạm vi báo cáo vào commit.

## Chưa hoàn tất do chờ Bước 1

Thông tin cây/đất/chậu/cảm biến và độ sâu cắm; ảnh lắp đặt thật/nguồn 3V3; ba lần đo lưu lượng; biên bản từng ca an toàn, gồm mất Wi-Fi; phân công được xác nhận; rubric chính thức nếu có. Không tự điền Đạt hoặc số đo. Khi nhận bằng chứng, cần cập nhật phần liên quan, mục lục và tạo phiên bản bàn giao mới trước khi nộp.

Phạm vi số liệu báo cáo vẫn đến hồ sơ 21/12/2026. Không tự nhập các kết quả W11-R6 ngày 22/12 vào lần sắp xếp này. W12 ghi rõ chưa kiểm thử độc lập.
