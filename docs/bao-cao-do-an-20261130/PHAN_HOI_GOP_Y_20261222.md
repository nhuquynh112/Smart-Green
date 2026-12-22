# Đối chiếu góp ý và các đoạn đã sửa — 22/12/2026

Các góp ý A và B hợp lý và đã đối chiếu số liệu nguồn. Nhóm C được chỉnh trong phạm vi có bằng chứng; không xác nhận thay người thu điện áp trên mạch hoặc nghiệm thu từng ca.

## A. Các lỗi đã sửa

### 1. Mục 6.22.1

> Không cấu hình nào cải thiện ở cả ba fold cho đồng thời hai horizon trên tập chung; VPD không cải thiện nhất quán.

Câu cũ sai phạm vi: Ridge control lịch sử 60 phút có skill dương trên cả ba fold ở horizon 60 phút, nhưng không đồng thời ở horizon 30 phút. Đối chiếu artifacts/history-vpd-20261221/metrics.csv, phase=all, cohort=common.

### 2. Mục 6.5.2, sau Bảng 6.5

> RF-control kém Persistence ở 30 phút và gần như ngang ở 60 phút (1,5346 so với 1,5362).

Đối chiếu datasets/w10/development-metrics.csv, experiment=prior_cycles_eval_W10. Không mô tả lợi thế khoảng 0,1% ở 60 phút là cải thiện ổn định.

### 3. Bảng 4.4, W11-R6

> Không tưới (người thu xác nhận). Lần tưới trước phiên khoảng 09–10h ngày 20/12, chưa đo lượng.

Nội dung này phản ánh phạm vi báo cáo gốc đến 21/12 và xác nhận đã có; không biến kế hoạch tưới ngày 22/12 thành sự kiện thực tế. Lần sửa này không bổ sung các bảng kết quả R6 ngày 22/12 vào phạm vi thực nghiệm của báo cáo.

### 4. Bảng 3.3 và danh mục bảng

> Thông số bảo vệ bơm trong cấu hình nguồn

Tên bảng phản ánh cấu hình mã nguồn, không khẳng định là cấu hình đã nghiệm thu trên thiết bị.

## B. Nội dung đã bổ sung

### 5. Bảng 6.2

| Mô hình | W04 30′ | W04 60′ | W05 30′ | W05 60′ |
|---|---:|---:|---:|---:|
| Ridge Δ – control | 2,5018 | 3,8340 | 1,9429 | 2,7703 |
| Ridge Δ – light | 2,8138 | 3,9750 | 3,0201 | 3,2141 |
| HGB Δ – control | 0,5578 | 0,8334 | 1,5816 | 1,4329 |

Cả 12 giá trị được tính lại từ CSV dự báo, không nhập số chỉ theo góp ý. Mã tạo báo cáo tính trực tiếp từ artifacts/delta-experiment-20261116/evaluation/.

### 6. Tóm tắt, trước kết quả W10

> Trong đánh giá tiến theo chu kỳ (v4), Ridge giảm MAE so với Persistence 17,94%, 2,88% và −13,26% ở 30 phút; 26,26%, 5,92% và 1,95% ở 60 phút. Mô hình chưa đạt tiêu chí ổn định. Đối chứng HGB/VPD cũng chưa tạo ưu thế ổn định.

### 7. Mục 6.14, sau Bảng 6.13

> Ridge chỉ học dữ liệu nội bộ có MAE thấp hơn Persistence ở cả hai lượt và hai chân trời. Đây là kết quả hồi cứu trên hai lượt, khác protocol v4, nên chưa đủ để kết luận mô hình ổn định.

Kiểm tra bốn tổ hợp Lượt 1/Lượt 2 × 30/60 phút trong artifacts/public-pilot-20261204/metrics.csv.

### 8. Mục 3.4.4, bảng nghiệm thu phần cứng

Đã thêm đúng năm cột: Ca thử; Cách thử; Kết quả mong đợi; Kết quả thực tế; Ảnh/log. Sáu ca gồm OFF khi khởi động, phao thiếu nước, giới hạn xung, cooldown/ngân sách, lưu lượng qua ống và mất Wi-Fi.

Không ca nào bị tự đánh “Đạt”: hồ sơ hiện có chỉ có xác nhận thử nghiệm chung ngày 21/12, chưa có biên bản/ảnh/log đủ để xác nhận từng ca. Thử mất Wi-Fi ghi “Chưa thực hiện”. Kiểm thử phần mềm không được dùng thay phép thử mạch thật.

## C. Tinh chỉnh đã thực hiện

- Giải thích 38%/45% lấy từ SG_LOW/SG_HIGH trong site_config.h, là cấu hình thử có giám sát, chưa phải ngưỡng nông học đã xác lập.
- Làm rõ 20.000 ms tính theo cửa sổ 86.400 giây khởi tạo/reset tại lần kiểm tra đủ hạn; không phải mỗi ngày lịch hay cửa sổ trượt liên tục. AUTO/MANUAL có ngân sách riêng; dừng sớm không hoàn lại thời gian đã đặt trước. AUTO bị giới hạn số lần, MANUAL không giới hạn số lần theo cấu hình hiện tại nhưng vẫn chịu ngân sách thời gian.
- Mục 4.1 bổ sung W11, W11-R5 và wet-check, phân biệt dữ liệu phát triển với kiểm tra cảm biến.
- Đổi nhãn hiển thị các phiên lặp sang W11-R1…W11-R6; giữ W08-R1. Mục 6.14 dùng Lượt 1/Lượt 2. Không đổi khóa CSV hoặc đường dẫn nguồn.
- Tên Bảng 6.24 ghi rõ HGB control, lịch sử 15 phút.
- Bỏ câu phân công TV1/TV2 tại 5.1; thay “Việc tiếp theo…” bằng giới hạn nghiệm chứng. B.1/B.3 chuyển thành mô tả phạm vi hồ sơ và quy ước truy xuất, bỏ chỗ trống và “Sinh viên tự chèn bìa”. Giữ tên tài liệu TV1 nếu đó là tên nguồn tham khảo có thật.
- Cập nhật lại mục lục, danh mục bảng và số trang sau khi render.

## Việc trước khi nộp còn cần bằng chứng

Nguồn 3V3 trên mạch thật chưa thể đối chiếu chỉ từ sơ đồ/mã nguồn; chú thích giới hạn được giữ. Cần người thực nghiệm xác nhận hoặc cung cấp ảnh/phép đo.

HEAD hiện tại: d12515184c56e6424fca6d021db80f1735e0a43c. Workspace còn nhiều thay đổi chưa commit từ các công việc trước, nên không gọi HEAD này là bản bàn giao đã chốt và không gom các thay đổi ngoài báo cáo vào một commit. Bản sửa báo cáo có bản sao trước chỉnh và manifest riêng trong artifacts/report-review-20261222/.
