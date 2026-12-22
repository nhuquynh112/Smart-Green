# W11-R4 — chốt đối soát ngày 06/12/2026

Người thu xác nhận: “xác nhật các hành động đều đax ghi vào nhật kí hết rồi”. Xác nhận áp dụng cho lịch sử trong W11-R4; không suy diễn thời điểm tưới trước phiên.

Bản nhật ký dẫn xuất đặt history_complete=true dựa trên xác nhận này. Nhật ký PostgreSQL và các file gốc không bị sửa; giá trị false trong bản xuất gốc vẫn phản ánh trạng thái đã lưu khi xuất.

## Cửa sổ đã đối soát

| Horizon | Cơ bản | Có ánh sáng | Loại bão hòa ánh sáng |
|---|---:|---:|---:|
| 30 phút | 1436 | 1436 | 497 |
| 60 phút | 1406 | 1406 | 467 |

Các cửa sổ này đều nằm sau lần tưới đã ghi; không sử dụng phần trước tưới thiếu lịch sử. Không loại mẫu hay nội suy để cải thiện điểm số.

## Kết quả và quyết định

Đã xây dựng lại phút/cửa sổ bằng nhật ký được xác nhận và kiểm tra trùng khớp dữ liệu đầu vào, timestamp và nhãn của lần đánh giá trước. Vì thế các chỉ số trong artifacts/w11-r4-evaluation-20261206/metrics.csv giữ nguyên, không cần fit hoặc chấm lại.

Không ứng viên W10 nào vượt Persistence về MAE toàn phiên ở cả hai horizon. Xác nhận nhật ký không biến R4 thành kiểm thử độc lập: chưa tìm thấy bản khóa lựa chọn riêng cho R4 trước phiên. Dùng R4 để validation/phân tích sai số và công khai việc đã xem kết quả. Giữ W12 chưa sử dụng, Persistence triển khai và can_trigger_pump=false.

Báo cáo trước đó là kết quả tại thời điểm chưa xác nhận; bản bổ sung này thay thế trạng thái “chờ xác nhận lịch sử”, không sửa lại lịch sử kiểm định.
