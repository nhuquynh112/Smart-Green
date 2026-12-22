# W11-R2 — báo cáo kết thúc ngày 03/12/2026

## Trạng thái và nguồn

PostgreSQL xác nhận phiên 4675028b673172c27d66253434801044 đã đóng, revision 14, active=0; không còn phiên active ở snapshot. Bắt đầu **16:09:03 ngày 02/12**, kết thúc **14:57:16 ngày 03/12/2026**, UTC+7: **22 giờ 48 phút 13 giây**. 2.507 bản ghi gốc. Mẫu đo cuối 14:57:07 (16,64491%, ADC2256), nhận lúc 14:57:08.979831. Dữ liệu gốc và snapshot được giữ nguyên.

## Nhật ký

Tưới tay 30 mL, **21:29:30–21:30:06 ngày 02/12** đã lưu trong DB; lần trước kết thúc 19:03:10 ngày 01/12. Người dùng xác nhận mất điện gây mất Wi-Fi/mạng, không thao tác thêm trong khoảng đó; sau khi có mạng đến khi kết thúc cũng không tưới/chỉnh dây/di chuyển hoặc sự cố khác.

DB vẫn history_complete=false và chưa ghi sự cố trong notes. `journal-original.json` giữ nguyên; `journal-reviewed.json` là bản đối soát riêng theo xác nhận hội thoại, bổ sung sự cố. Không sửa cờ DB hoặc dữ liệu gốc. Vai trò W11-R2 là validation bổ sung, không phải test W12 hay dữ liệu fit của mô hình đang đánh giá.

## Mất mạng và chất lượng

Mẫu cuối trước khoảng trống **09:01:36**, mẫu đầu sau **10:57:06 ngày 03/12**: cách 1 giờ 55 phút 30 giây, thiếu 230 sequence. Đây là biên mẫu, không suy ra giờ mất/có điện chính xác. Boot_id không đổi; không chứng cứ reset ESP32. Không ADC=0, mẫu đất/không khí bị gắn invalid hoặc mẫu trùng trong snapshot. Các bước nhảy >3 điểm % giữa hai mẫu nằm quanh lần tưới đã ghi nhận; không tự coi mọi biến động nhỏ là đo đúng vật lý.

Không nội suy khoảng mất mạng. Loại tất cả cửa sổ có bất kỳ phần nào từ lịch sử đầu vào 15 phút đến nhãn tương lai đi xuyên khoảng thiếu. Giữ phần trước và sau độc lập về tính liên tục. Thu thiếu mốc 24 giờ không làm mất toàn bộ giá trị phiên; thời lượng không thay thế kiểm định cửa sổ.

Ánh sáng có nhiều mẫu bão hòa ADC4095; giữ cách xử lý như protocol khóa, không chuyển sang lux. Có báo cáo phụ loại bão hòa trong lịch sử đầu vào, không dùng để thay kết quả chính.

## Cửa sổ hợp lệ

| Horizon | Nhật ký DB nguyên bản | Bản đối soát dẫn xuất | Phụ: không bão hòa ánh sáng |
|---|---:|---:|---:|
| 30 phút | 0 (chưa đối soát) | 1.115 | 433 |
| 60 phút | 0 (chưa đối soát) | 1.025 | 387 |

Chi tiết loại từng mốc ở window-ledger-30/60.csv. Các mô hình dùng chung cửa sổ. Phần trước tưới có lịch sử tưới được biết nên được giữ; đây là khác biệt với W11-R1, không so sánh hai điểm tổng như cùng một tập dữ liệu.

## Đánh giá prospective, không fit lại

Đã xác minh SHA256 hai model Ridge-light và mã tiền xử lý/đặc trưng/hàm tiêu chí so với protocol lưu ngày 02/12 trước khi xem dữ liệu R2. Chỉ predict, không fit, không dùng W12. MAE/RMSE/Bias tính bằng điểm phần trăm độ ẩm tương đối, không phải VWC.

| Horizon | MAE Persistence | MAE Ridge | RMSE Persistence | RMSE Ridge | Bias Ridge | Cải thiện MAE |
|---|---:|---:|---:|---:|---:|---:|
| 30 | 0,3741 | 0,3655 | 0,6101 | 0,5659 | +0,1507 | +2,30% |
| 60 | 0,5850 | 0,5746 | 0,9630 | 0,8391 | +0,3406 | +1,78% |

| Giai đoạn từ kết thúc tưới | N 30/60 | Cải thiện MAE 30 | Cải thiện MAE 60 |
|---|---:|---:|---:|
| Trước tưới | 274/244 | −0,71% | −19,51% |
| 0–2 giờ | 105/105 | −30,96% | −41,06% |
| 2–6 giờ | 240/240 | −18,17% | −40,87% |
| Sau 6 giờ | 496/436 | +16,93% | +23,89% |

## Quyết định

**FAIL tiêu chí khóa ứng viên:** cả hai horizon không đạt cải thiện MAE tổng >=10%; hai giai đoạn đầu sau tưới đều kém quá 5%. Mẫu ở các giai đoạn đủ ngưỡng đã đặt, nên không giải thích FAIL chỉ bằng thời lượng thu ngắn hoặc mất mạng. Mất mạng diễn ra ở giai đoạn muộn và đã được loại khỏi cửa sổ.

W11-R2 lặp lại hạn chế sớm của W11-R1. Giữ Persistence triển khai; can_trigger_pump=false, SG_AI_COMMANDS_ENABLED=false theo cấu hình snapshot. Chưa duyệt W12. Không thêm quy tắc chuyển mô hình theo 6 giờ rồi dùng lại R2 để báo test độc lập.

Không cần bật lại thiết bị để nối thêm vào phiên đã đóng. Bước nghiên cứu hợp lý tiếp theo là cải tiến mô hình trên dữ liệu phát triển hiện có với phân nhóm theo chu kỳ, chú ý sai lệch sau tưới, rồi dùng một chu kỳ validation mới nếu đã sử dụng R1/R2 để sửa hoặc chọn. Đó là tác vụ tiếp theo, chưa thực hiện huấn luyện trong lần kiểm tra này. Kết quả thất bại phải được giữ trong báo cáo; không tiếp tục thu chỉ với kỳ vọng mô hình cố định tự tốt lên.

## Tái lập và giới hạn

`tools/audit_w11_r2.py` chạy offline từ snapshot, thư mục đầu ra phải chưa tồn tại. `tools/tests/test_w11_r2_audit.py` kiểm tra raw/checksum, không đi xuyên tưới hoặc khoảng mạng, tính lại sai số, và không triển khai khi FAIL. Các file quality/metrics/predictions/ledger/provenance/decision lưu đầy đủ. Không thay firmware/backend, không đóng phiên hộ (DB đã đóng), không sửa datasets trước đây.

Cửa sổ chồng lấp không phải các thí nghiệm độc lập. Một chu kỳ không thể chứng minh khả năng tổng quát cho cây/đất/vị trí khác. Dữ liệu ánh sáng bão hòa và thiếu khoảng sáng 03/12 giới hạn đánh giá. Nhãn history_complete trong DB vẫn false, cần phân biệt với bản đối soát dẫn xuất có bằng chứng.
