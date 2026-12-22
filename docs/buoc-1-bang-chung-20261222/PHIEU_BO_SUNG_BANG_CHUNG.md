# Phiếu bổ sung bằng chứng Bước 1

Đây là mẫu thu thập, chưa phải biên bản nghiệm thu hoàn tất. Điền thông tin quan sát/đo thật, kèm ngày giờ và tên tệp gốc. Không nhớ thì ghi “chưa xác định”; không thay thiếu số đo bằng 0.

## 1. Mô tả thí nghiệm cho mục 4.1

| Trường | Thông tin người thực nghiệm cần điền | Bằng chứng |
|---|---|---|
| Cây | Tên thường gọi, tên khoa học nếu biết; tình trạng cây | Ảnh toàn cây |
| Đất/giá thể | Loại, thành phần hoặc nhãn sản phẩm; không tự đoán tỷ lệ | Ảnh/ghi nhận |
| Chậu | Đường kính hoặc dài × rộng, chiều cao, lỗ thoát nước | Ảnh có thước, đơn vị cm |
| Cảm biến đất | Model/phiên bản trên module; nguồn cấp thực tế | Ảnh rõ module; phép đo nguồn nếu có |
| Vị trí đầu dò | Độ sâu cắm (cm), khoảng cách tới thân/thành chậu, góc cắm | Ảnh có mốc đo |
| Bố trí | Vị trí chậu, cảm biến không khí, ánh sáng, đầu ống tưới | Ảnh lắp đặt toàn hệ thống |
| Điện áp 3V3 | Điểm đo, dụng cụ, giá trị V, thời điểm | Ảnh đo; không suy ra từ sơ đồ |

## 2. Biên bản thử an toàn

Mỗi ca ghi: ngày giờ bắt đầu/kết thúc (UTC+7), người thực hiện và giám sát, phiên bản firmware thực nạp, chế độ AUTO/MANUAL, cấu hình bảo vệ thực tế, dụng cụ và độ phân giải phép đo. Không đưa mật khẩu/API key vào ảnh hoặc log gửi kèm.

Thử trên bộ điện áp thấp đã lắp đúng, đưa nước ra cốc hứng riêng; không chạy khô. Chuẩn bị cách ngắt nguồn bơm trực tiếp. Khi có trạng thái bất thường, dừng thử và ghi nhận. Không thay đổi dây điện đang cấp nguồn hoặc can thiệp đầu dò/chậu giữa phiên thu để hoàn thành phiếu.

| Ca thử | Các bước cần ghi lại | Kết quả mong đợi/đại lượng đo | Kết quả thực tế | Kết luận | Ảnh/log |
|---|---|---|---|---|---|
| OFF khi khởi động/reset | Ghi trạng thái ban đầu; cấp nguồn/reset có giám sát; quan sát relay và bơm | Không có xung bơm ngoài yêu cầu; ghi trạng thái vật lý | Chưa có biên bản từng ca | Chưa đủ bằng chứng | Chưa bổ sung |
| Phao thiếu nước | Khi bồn còn nước, thay trạng thái phao bằng thao tác an toàn đã biết; thử yêu cầu bơm và chuyển phao khi có xung ngắn | Chặn/ngắt theo cấu hình; đo thời gian phản ứng, đối chiếu yêu cầu trước thử | Chưa có số đo | Chưa đủ bằng chứng | Chưa bổ sung |
| Giới hạn xung | Chạy yêu cầu ngắn hợp lệ; nếu giao diện hỗ trợ, gửi yêu cầu vượt giới hạn, không sửa firmware để bỏ bảo vệ | Ghi thời gian thực và cách xử lý yêu cầu vượt mức; cấu hình nguồn hiện tối đa 3000 ms | Chưa có số đo | Chưa đủ bằng chứng | Chưa bổ sung |
| Cooldown/ngân sách | Ghi đúng chế độ và quota còn lại; quan sát yêu cầu lặp bị chặn tại hạn mức | AUTO cooldown nguồn hiện 300000 ms; MANUAL khác AUTO; đối chiếu cấu hình đang nạp | Chưa có biên bản | Chưa đủ bằng chứng | Chưa bổ sung |
| Mất Wi-Fi | Ghi trạng thái kết nối; ngắt điểm truy cập thử nghiệm có chủ đích trong một xung ngắn; theo dõi tại thiết bị; khôi phục mạng và theo dõi có lệnh lặp không | Bảo vệ cục bộ vẫn có hiệu lực; đo thời gian xung/ngắt thực; không tự giả định mất Wi-Fi phải tắt ngay nếu thiết kế không quy định | Chưa thực hiện theo xác nhận 21/12 | Chưa thử | Chưa bổ sung |

Với mất Wi-Fi, log tại ESP32/video quan sát relay–bơm quan trọng hơn ảnh Dashboard bị Offline. Ghi rõ AUTO hay MANUAL; một ca không chứng minh mọi chế độ. Các giá trị cấu hình nguồn chỉ là mốc đối chiếu, không chứng minh đã nạp đúng thiết bị. Nếu chưa đo đủ thời gian/không có bằng chứng, ghi “Chưa đủ bằng chứng”; nếu quan sát trái yêu cầu, ghi “Không đạt” và giữ log. Không rút hết nước để thử phao hoặc cố vượt quota bằng cách tắt bảo vệ.

## 3. Đo lưu lượng ba lần

Giữ cùng nguồn bơm, ống, độ cao cột nước và cách đo. Mồi ống nếu cần và ghi cách mồi. Hứng nước vào dụng cụ chia vạch; ghi độ chia nhỏ nhất. Dùng xung hợp lệ trong giới hạn đang nạp, đo thời gian thực, không lấy thời gian yêu cầu làm số đo. Chờ theo giới hạn áp dụng trước lần tiếp theo. Nếu lượng nước quá nhỏ so với độ chia, đổi dụng cụ đo phù hợp, không tự kéo dài xung vượt giới hạn.

| Lần | Ngày giờ | Thời gian yêu cầu (ms) | Thời gian chạy đo được (s) | Nước thu được (mL) | Lưu lượng Q (mL/s) | Ảnh/log |
|---|---|---|---|---|---|---|
| 1 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa tính | Chưa bổ sung |
| 2 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa tính | Chưa bổ sung |
| 3 | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Chưa tính | Chưa bổ sung |

Tính Qᵢ = Vᵢ/tᵢ với tᵢ > 0; báo cả ba giá trị, trung bình và min–max. Chỉ tính khi có số đo thật. Kết quả chỉ áp dụng cho bố trí nguồn/ống/độ cao đã đo; không suy ra lượng tưới chính xác từ phần trăm độ ẩm đất. Ba phép đo không tự chứng minh độ chính xác điều khiển mọi mức thể tích.

## 4. Phân công và rubric

| Hạng mục | Phần em tự thực hiện | Phần làm chung, người phối hợp | Bằng chứng sản phẩm/commit/biên bản |
|---|---|---|---|
| Lắp mạch, hiệu chuẩn, thử phần cứng | Chờ xác nhận | Chờ xác nhận | Chờ bổ sung |
| Firmware | Chờ xác nhận | Chờ xác nhận | Chờ bổ sung |
| Backend, cơ sở dữ liệu, Dashboard | Chờ xác nhận | Chờ xác nhận | Chờ bổ sung |
| Thu dữ liệu và nhật ký | Chờ xác nhận | Chờ xác nhận | Chờ bổ sung |
| Kiểm định, mô hình, phân tích kết quả | Chờ xác nhận | Chờ xác nhận | Chờ bổ sung |
| Báo cáo, hình/bảng và trình bày | Chờ xác nhận | Chờ xác nhận | Chờ bổ sung |

Ghi đúng phần có hỗ trợ công cụ/AI theo quy định của khoa, không suy ra phân công chỉ từ tài khoản commit. Rubric chấm: chưa có trong hồ sơ đã kiểm tra; bổ sung bản chính thức nếu có.
