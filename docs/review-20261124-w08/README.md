# Rà soát trong lúc thu W08 — 24/11/2026

## Trạng thái bàn giao

Đã sửa và kiểm thử trên bản sao cô lập tại `artifacts/review-w08-20261124/source/`.
Chưa áp dụng vào mã nguồn đang phục vụ Dashboard. Không restart backend, nạp firmware,
đọc/ghi database vận hành, điều khiển bơm hoặc thay đổi phiên W08 trong lần rà soát này.
Không xác nhận chất lượng hay trạng thái W08 qua lần kiểm thử này.

`changes.patch` chứa bản sửa; `manifest.json` ghi commit và SHA-256 trước/sau.
Không tự áp dụng patch khi W08 còn đang thu: index.html được phục vụ trực tiếp từ đĩa.

## Phát hiện và bản sửa

| Vấn đề | Hậu quả | Bản sửa đã kiểm thử |
| --- | --- | --- |
| Thông báo phiên nằm cuối biểu mẫu | Dễ tưởng đã bắt đầu dù request bị chặn | Đưa thông báo lên trên nút bắt đầu, có aria-live; chỉ rõ lưu biểu mẫu khi đã nhập tên/giờ |
| Tải lại/chọn phiên/đổi thiết bị khi còn bản nháp | Mất ghi chú chưa lưu | Giữ bản nháp; tải lại chỉ bỏ bản nháp sau xác nhận rõ ràng; chặn đổi phiên/thiết bị khi chưa lưu |
| Gõ thêm khi request lưu đang chờ | Phản hồi cũ ghi đè nội dung mới | Giữ nội dung mới, cập nhật revision, nhắc lưu tiếp |
| Sửa biểu mẫu trong lúc tải danh sách | Phản hồi danh sách ghi đè chỉnh sửa mới | Kiểm tra bản nháp trước/sau request, giữ nội dung nếu đã thay đổi |
| Xuất phiên khi còn sửa chưa lưu | File thiếu ghi chú vừa nhập | Chặn xuất và hướng dẫn lưu trước |
| Tên backup chỉ chính xác đến giây | Hai lần backup cùng giây ghi đè | Thêm microsecond và UUID vào tên; kiểm tra cả hai snapshot còn nguyên |
| Backup thiếu bảng float_status | Backup không bao gồm trạng thái phao mới | Sao lưu bảng khi tồn tại, vẫn hỗ trợ database cũ chưa có bảng |
| Thư mục backup mặc định chưa bị Git bỏ qua | Có thể đưa bản dump chứa khóa thiết bị vào Git | Thêm /backups/ vào .gitignore trong patch |

Không thay ngưỡng cảm biến, lịch gửi telemetry, điều khiển AUTO/relay hoặc pipeline AI.

## Kiểm thử

- Python: **204 PASS, 8 SKIP, 8 subtests PASS**; gồm AI, backend, tools và integration.
- Dashboard JavaScript: **36 PASS** (thêm 5 ca hồi quy nhật ký).
- AUTO mô phỏng: **36 PASS, 0 FAIL**, đầu ra phần cứng giả.
- Firmware native: PASS controller, safety boundaries, runtime, profiles, telemetry time và float debounce.
- 8 SKIP: các biến thể PostgreSQL chưa có cấu hình database kiểm thử riêng.
- Chưa kiểm tra trực quan bằng trình duyệt hoặc độ trễ phao/relay trên phần cứng.
- Không thể khẳng định toàn hệ thống không còn lỗi chỉ từ các kiểm thử này.

Lần chạy đầu trong bản sao thiếu candidate.joblib nên 4 test demo lỗi. Đã sao chép đúng
mô hình và hai file demo synthetic hiện có vào bản sao; lần chạy cuối đạt kết quả trên.
Không tạo dữ liệu thực giả, không huấn luyện lại hay thay mô hình vận hành.
Test HTTP cần chạy ngoài sandbox hạn chế để tránh treo localhost; dùng database tạm.

## Dọn repository

Đã rà danh sách file Git và các quy tắc ignore. Chưa có bằng chứng file nguồn nào không
còn dùng nên không xóa tùy tiện. Giữ W01–W07, mô hình, ZIP W04 đã theo dõi và log/patch
bằng chứng kiểm thử. Các thư mục build, cache, virtualenv, cấu hình riêng và artifacts
đã được bỏ qua. Bổ sung ignore cho backup thay vì xóa các bản sao lưu.

## Áp dụng sau khi W08 kết thúc

Từ thư mục repository:

```bash
git apply --check docs/review-20261124-w08/changes.patch
git apply docs/review-20261124-w08/changes.patch
node backend/tests/dashboard_controls.test.cjs
.venv-ai/bin/python -m pytest -q backend/tests/test_backup_integrity.py backend/tests/test_collection_sessions.py
```

Nếu `--check` thất bại vì có thay đổi mới, cần đối chiếu và ghép lại; không ép ghi đè.
Kiểm tra giao diện trên trình duyệt: thông báo ở trên nút bắt đầu, tải lại không làm mất
bản nháp khi bấm Hủy, ghi chú nhập trong lúc lưu được giữ, xuất phiên yêu cầu lưu đủ.
Sau đó mới commit/push bản sửa. Không cần nạp firmware cho gói này.

## Cập nhật 25/11/2026

Patch đã được áp dụng sau khi xác nhận không còn phiên thu đang mở. Kết quả tích hợp và kiểm thử mới nằm trong docs/final-ai-20261124/README.md; các thông tin “chưa áp dụng” ở trên mô tả lần rà soát cô lập ban đầu.
