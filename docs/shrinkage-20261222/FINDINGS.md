# Kết luận thực nghiệm giảm mức điều chỉnh AI

Ngày 22/12/2026. Chỉ dùng snapshot R6 đến 22:34:58 ngày 21/12 (UTC+7). Phiên thu vẫn mở; không truy cập dữ liệu live trong nghiên cứu.

## Kết quả chính

Tham số được chọn trên R1, R2/R3 và R4, không chọn trên điểm R6:

| Dự báo | Cấu hình được chọn | α | MAE cùng mô hình gốc | MAE kết hợp | MAE Persistence | Giảm sai số so với cùng mô hình gốc |
|---|---|---:|---:|---:|---:|---:|
| 30 phút | Ridge control, lịch sử 15 phút | 0,50 | 0,5435 | 0,3120 | **0,1987** | 42,58% |
| 60 phút | Ridge control, lịch sử 60 phút | 0,75 | 0,8772 | 0,6631 | **0,2471** | 24,40% |

Đây là cải thiện so với chính cấu hình Ridge trước giảm điều chỉnh, **chưa thắng Persistence**: MAE vẫn cao hơn baseline 57,01% và 168,35%. Không diễn giải “giảm 43%” là thắng baseline. Mô hình kết hợp 30 phút cũng thấp hơn MAE tốt nhất của 8 cấu hình gốc tại 30 phút (0,3453); tại 60 phút vẫn hơi kém cấu hình HGB gốc tốt nhất (0,6558). So sánh “tốt nhất trên R6” này chỉ để mô tả, không dùng để chọn ứng viên.

Trong đánh giá theo thứ tự phiên, cấu hình chọn từ phiên trước có skill +0,39%/+5,92% tại R2/R3 (30/60 phút); tại R4 là −9,00%/+1,91%. Không có lợi thế ổn định qua các phiên. Không đạt bằng chứng để thay mô hình triển khai; tiêu chí nghiên cứu cũ không được hạ xuống.

## Chẩn đoán đã có bằng chứng

- Với cấu hình Ridge được chọn cho 30 phút, mức thay đổi dự báo trung bình trước giảm điều chỉnh là **−0,5441 điểm %**, trong khi thực đo trung bình **−0,0210 điểm %**. Với cấu hình 60 phút tương ứng là **−0,9059** so với **−0,0409**. Đây là sai lệch dự báo khô quá nhanh trên snapshot này, không phải bằng chứng về nguyên nhân vật lý.
- Khoảng **63,8%** cửa sổ 30 phút và **55,1%** cửa sổ 60 phút có thay đổi thực không quá 0,2 điểm %. Mô hình kết hợp vẫn thua rõ ở nhóm này. Tại nhóm thay đổi lớn hơn 0,2 điểm %, mô hình 30 phút chỉ nhỉnh hơn baseline 1,44%; mô hình 60 phút vẫn thua 49,56%.
- Nhóm trên được chia bằng nhãn tương lai để giải thích lỗi. Không thể dùng “biết trước tương lai thay đổi mạnh” làm bộ chọn khi dự báo thật.
- Độ ẩm đất trung vị nguồn huấn luyện khoảng **15,06%**, R6 khoảng **39,30%**. R6 vẫn nằm trong khoảng 5–95% của nguồn đất, nên không được nói toàn bộ R6 nằm ngoài miền huấn luyện.
- Khoảng **41,7%** phút RH ở R6 nằm ngoài khoảng 5–95% nguồn huấn luyện. Đây là dấu hiệu phân bố khác, chưa chứng minh RH là nguyên nhân làm mô hình sai. Tuổi tưới và nhiệt độ R6 vẫn nằm trong khoảng 5–95% tương ứng.
- Các thống kê phân bố dùng số phút khả dụng từng biến trong nguồn huấn luyện, không chỉ hàng đủ cửa sổ; không dùng các thống kê này làm bộ lọc hoặc chỉnh tham số trong lần thử.

## Quyết định và bước tiếp theo

Giữ Persistence trên hệ thống đang chạy. Mã kết hợp đã có để nghiên cứu, chưa tích hợp vào backend. R6 được coi là dữ liệu phát triển đã xem; W12 chưa sử dụng. Không đóng R6, không thay quyền điều khiển bơm.

Hướng α cố định đã được kiểm tra theo phạm vi đã định và chưa đủ. Trước khi thử bộ chọn thích nghi, cần định nghĩa tín hiệu chỉ từ quá khứ và đánh giá riêng khả năng nhận diện xu hướng bằng các chu kỳ phát triển. Không lấy kết quả phân nhóm theo tương lai ở trên làm lý do tuyên bố bộ chọn sẽ hoạt động. Với ít chu kỳ hiện có, thêm nhiều ngưỡng dễ chọn trúng nhiễu.

Ưu tiên hoàn tất dữ liệu R6 với nhật ký thực, bổ sung chu kỳ chăm cây thực tế khi có và duy trì đầu dò/hiệu chuẩn ổn định. Chỉ khóa ứng viên cho kiểm thử độc lập khi có lợi thế phát triển đủ nhất quán; không cần mở W12 ngay để thử cứu mô hình.

## Kiểm chứng

6 kiểm thử đạt: biên và đầu mút α; trường hợp nghiệm biết trước; nhãn tương lai không thay đổi lựa chọn; trọng số theo chu kỳ không phụ thuộc lặp số hàng; hòa điểm ưu tiên α=0; tập timestamp R6 khớp và α=0 tái tạo baseline.

Chạy lại vào thư mục tạm tái lập từng byte các tệp protocol, lựa chọn, bảng xếp hạng, dự báo, metrics, chẩn đoán và completion, cùng báo cáo tự sinh. Xem `artifacts/shrinkage-20261222/verification.json`.

Chi tiết phương pháp và toàn bộ kết quả: [README.md](README.md). Mã: `tools/study_shrinkage_20261222.py`; kiểm thử: `tools/tests/test_shrinkage.py`.
