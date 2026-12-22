# Khảo sát dữ liệu công khai và kế hoạch thực nghiệm ΔSoil

Ngày: 03/12/2026. Trạng thái: **hoàn thành khảo sát tài liệu; kế hoạch chờ duyệt**.

## 1. Kết luận và phạm vi bằng chứng

Tiếp tục lấy dữ liệu Smart Garden làm chuẩn đánh giá. Dữ liệu công khai là nhánh thực nghiệm bổ sung, chưa có bằng chứng sẽ cải thiện dự báo trên chậu hiện tại. Không ghép trực tiếp phần trăm cảm biến với VWC; không lấy kết quả ngoài đồng để chứng minh hiệu quả trên chậu.

Đã đọc các trang công bố/tài liệu nguồn dưới đây, chưa tải và kiểm định toàn bộ các bảng đo công khai. Số mẫu ghi trong bảng là số do nguồn công bố, không phải số cửa sổ đã kiểm định. “Chưa xác minh” không có nghĩa là không tồn tại. Không có kết quả huấn luyện công khai trong báo cáo này.

Ưu tiên pilot nhỏ **HydReSGeo**, tiếp theo **Flanders** nếu tần suất và nhật ký đủ chi tiết. Horti-M3 có bối cảnh nhà kính gần hơn nhưng cần giải quyết truy cập, giấy phép dataset và nhận diện dữ liệu đã nội suy. Chưa tìm được bộ chậu cây có đầy đủ bằng chứng về cảm biến, nhịp đo và tưới để thay thế dữ liệu nội bộ.

## 2. Hiện trạng pipeline và kết quả nội bộ

Pipeline hiện tại dùng median một phút, lịch sử liên tục 16 phút, nhãn sau 30/60 phút; loại cửa sổ qua tưới, lỗi, gián đoạn và thay đổi vị trí. Các biến cơ bản gồm độ ẩm hiện tại/lag 5 và 15 phút/slope, nhiệt độ không khí, RH, thời gian từ tưới và giờ tuần hoàn. Biến thể ánh sáng dùng ADC thô. ΔSoil dự báo thay đổi rồi cộng vào độ ẩm hiện tại.

Bằng chứng: `tools/build_ai_dataset.py`, `ai/smart_green_ai/features.py`, `tools/improve_delta_v2.py`, `tools/improve_delta_v3.py`, các báo cáo trong `artifacts/delta-v2-20261203/` và `artifacts/delta-v3-20261203/`.

| Kết quả đã lưu | 30 phút | 60 phút | Diễn giải |
|---|---:|---:|---|
| Ridge v2, skill MAE trung bình hai lượt R1/R2 | 17,43% | 20,11% | Tốt hơn Persistence về trung bình |
| Ridge v2, skill pha kém nhất | −20,21% | −61,41% | Chưa ổn định theo giai đoạn |
| V3: 5 cấu hình × 2 horizon × 2 lượt | Không đạt | Không đạt | Không cấu hình đạt toàn bộ tiêu chí |

R1/R2 đã được xem để phát triển giả thuyết; không còn là kiểm thử độc lập. V3 cho thấy cân bằng giai đoạn có thể nâng trọng số quá mạnh cho pha W10 chỉ có 11 cửa sổ ở horizon 60 phút. Không tiếp tục tăng số thử nghiệm rồi chọn riêng kết quả thuận lợi.

W11 gốc có 79 mẫu ADC=0 và di chuyển đầu dò khoảng 22:13; nhật ký chưa đủ để coi toàn phiên là validation chính thức. Không suy diễn lượng nước lần tưới chưa đo. Kết quả trước/sau di chuyển phải tách riêng. Xem `datasets/w11/README.md`.

W11-R1 có 1.095/1.065 cửa sổ sau tưới; W11-R2 có 1.115/1.025 cửa sổ tổng, nhưng đánh giá chu kỳ mới sau tưới chỉ 841/781. Phần trước tưới R2 thuộc chu kỳ R1. Khoảng mất mạng R2 không được nối hoặc nội suy. Xem các README dataset tương ứng.

Đã kiểm tra mã `backend/real_forecast.py`: sử dụng Persistence và trả `can_trigger_pump=False`. Lượt này không sửa cấu hình chạy, backend, firmware hay artifact triển khai. Môi trường `.venv-ai` có sklearn, chưa có xgboost/lightgbm (kiểm tra import spec); chưa cài thêm thư viện.

## 3. Danh mục nguồn và khả năng tải

Các liên kết là trang tải chính thức hoặc tệp được nguồn công bố. Không khẳng định đã tải thành công toàn bộ dữ liệu.

| ID / nguồn tải | Giấy phép đã xác minh | Quy mô và thời gian | Nhịp đo |
|---|---|---|---|
| P1 [HydReSGeo, GFZ](https://doi.org/10.5880/fidgeo.2020.015), [hyd.zip](https://datapub.gfz-potsdam.de/download/10.5880.FIDGEO.2020.015ihun/hyd.zip) | CC BY 4.0 theo tài liệu | Thí nghiệm thực địa 15–21/08/2017; số hàng chưa xác minh | Chưa xác minh nhịp TDR từ timestamp |
| P2 [Flanders, KU Leuven](https://rdr.kuleuven.be/dataset.xhtml?persistentId=doi:10.48804/FQAAAM) | CC BY 4.0 | 18 chu kỳ rau ngoài đồng, 2021–2023; 7 tệp, khoảng 4,9 MB; số hàng chưa xác minh | Chưa xác minh |
| P3 [Horti-M3-Tomato, bài báo](https://www.nature.com/articles/s41597-026-07074-w), [dataset](https://zenodo.org/records/17217565) | Chưa xác minh giấy phép dataset riêng | Nhà kính 2023–2025; số hàng chưa xác minh | 30 phút theo công bố |
| P4 [GCEF, Zenodo](https://zenodo.org/records/17054266) | CC BY-SA 4.0 | 18 ô đồng cỏ; 05/2021–10/2024; số hàng chưa xác minh | Đất 10 phút |
| P5 [Dâu tây Paraguay, Mendeley v3](https://data.mendeley.com/datasets/cjb4vy4mzj/3) | CC BY 4.0 | 12/07–17/09/2022; đất 4.293 hàng, lưu lượng 17.411, van 17.427 | Đất khoảng 20 phút; lưu lượng/van khoảng 5 phút |
| P6 [Khoai tây Bỉ 2018, Zenodo](https://zenodo.org/records/4767641) | CC BY 4.0 | Mùa vụ 2018; số hàng cảm biến chưa xác minh | Chưa xác minh |
| P7 [Haps, Wageningen](https://research.wur.nl/en/datasets/spatio-temporal-subsurface-soil-moisture-40-cm-depth-within-an-ag/), [4TU DOI](https://doi.org/10.4121/13376960) | Chưa xác minh | 25 trạm; hè/đông 2017, hè 2018; số hàng chưa xác minh | 15 phút |
| P8 [Nhà kính Cameroon, GitHub](https://github.com/Saynbemorinbewang2/Open-Dataset-for-Precision-Agriculture-in-Greenhouse-Environments) | Chưa tìm thấy LICENSE trong danh mục đã đọc | 4 tệp scenario; số hàng/thời gian chưa xác minh | Chưa xác minh |
| P9 [GETS, BYU](https://scholarsarchive.byu.edu/data/101/) | Chưa xác minh | Khoảng 4 tuần nhà kính; số hàng chưa xác minh | 1 phút |

## 4. Đặc trưng, đơn vị, tưới và hạn chế

| ID | Cảm biến / đặc trưng / đơn vị | Nhật ký nước và chất lượng | Quyết định sàng lọc |
|---|---|---|---|
| P1 | TDR: VWC theo vol%, nhiệt độ °C, EC; có vị trí và độ sâu | Có protocol bắt đầu/kết thúc, lượng L. Cần đếm hàng, nhịp thực và kiểm tra khoảng hỏng | Pilot ưu tiên có điều kiện; khác đất/chậu |
| P2 | TEROS 10 sâu 15 cm; mV và VWC m³/m³; mẫu trọng lượng; ETo, mưa | Tưới mm; mưa có phần bù từ radar. Chưa xác minh độ phân giải giờ tưới | Ưu tiên kiểm định sau P1 |
| P3 | Đất, nhiệt độ, RH, ánh sáng, CO2; đơn vị đất/model sensor cần kiểm tra | Có dữ liệu quản lý; chưa xác minh nhật ký tưới đủ chi tiết. Công bố có xử lý thiếu dữ liệu | Chỉ dùng khi phân biệt được mẫu đo và mẫu bù |
| P4 | Độ ẩm/nhiệt độ đất nhiều độ sâu; khí tượng; model sensor/đơn vị tệp cần xác minh | Có bản raw/corrected, mưa; chưa xác minh nhật ký tưới | Nguồn phụ; quy mô lớn, khác miền |
| P5 | Cảm biến điện dung, đất %; lưu lượng tích lũy L và relay 0/1; timestamp UTC | Có thông tin van/lưu lượng; phải xử lý reset bộ đếm, không coi relay là nước đã vào đất | 60 phút khả thi theo nhịp danh nghĩa; 30 phút không khớp 20 phút |
| P6 | 5TE: VWC/nhiệt độ nhiều độ sâu; đơn vị tệp cần xác minh | Có các lần tưới; 1.342 phép ERT không phải số hàng telemetry | Dự phòng sau kiểm tra nhịp và timestamp |
| P7 | 5TM sâu 40 cm; đơn vị tệp chưa xác minh | 12 trạm đổi vị trí sau vụ 2017; nhật ký tưới chưa xác minh | Phải phân đoạn vị trí; không ghép liên tục |
| P8 | Nhiệt độ °C, RH %, đất %, RSSI; model/hiệu chuẩn chưa rõ | Chưa xác minh tưới, khoảng thiếu, giấy phép | Tạm giữ ngoài training |
| P9 | CO2 ppm, RH %, nhiệt độ đất °F | Không có mục tiêu độ ẩm đất trong schema công bố | Loại khỏi thí nghiệm ΔSoil |

Tài liệu bổ sung cho P1: [mô tả dữ liệu và giấy phép](https://datapub.gfz-potsdam.de/download/10.5880.FIDGEO.2020.015ihun/2020-015_Keller-et-al_description-HydReSGeo-dataset.pdf). Mọi kết luận “đủ chất lượng” vẫn cần kiểm định tệp thật. Không lấy số cây, số trạm hoặc số ảnh thay số mẫu thời gian.

## 5. Chuẩn hóa và thích nghi cảm biến

1. Giữ bản tải nguyên trạng, URL/version/license/SHA256; tạo bảng chuẩn riêng có source, site, sensor, depth, location_segment, timestamp UTC, đơn vị gốc, giá trị, quality, watering_event và nguồn bằng chứng.
2. Không chuyển % Smart Garden thành VWC. Thử chuẩn hóa không thứ nguyên theo từng cảm biến bằng median/IQR hoặc phân vị chỉ fit trên phần train. Khóa lựa chọn trước validation; nếu dải quá hẹp thì loại phép chuyển, không chia gần 0.
3. Dự báo Δz trong không gian chuẩn hóa; chuyển ngược về điểm phần trăm Smart Garden bằng tham số train nội bộ. Đây là **public-trained với hiệu chỉnh miền nội bộ**, không gọi zero-shot thuần túy. Báo riêng kết quả theo miền và theo thang gốc.
4. VWC m³/m³ và vol% chỉ đổi đơn vị khi có định nghĩa nguồn. Ánh sáng ADC không đổi thành lux; nhiệt độ đất không thay cho nhiệt độ không khí. Không biết lượng tưới để missing, không điền 0 hay 20 mL.
5. Không nâng dữ liệu 20/30 phút lên một phút để tạo nhãn giả. Mỗi thí nghiệm chọn lưới chung phù hợp nguồn: 10, 15 hoặc 30 phút; internal cũng được tổng hợp nhân quả về cùng lưới. Target lấy từ phép đo đúng mốc, không nội suy qua sự kiện/thiếu dữ liệu. P5 chỉ thí nghiệm 60 phút nếu nhịp thực đáp ứng.
6. Bộ biến chung đầu tiên: đất hiện tại, lag 30/60 phút, slope quá khứ. Chỉ thêm thời gian từ tưới khi có nhật ký đủ độ phân giải; các biến môi trường là ablation riêng trên các nguồn có cùng ý nghĩa và đơn vị. Mô hình hiện tại nhịp một phút được báo riêng, không so MAE trên hai tập dòng khác nhau.

## 6. Thiết kế đối chứng đề xuất

| Nhánh | Dữ liệu fit | Mục đích |
|---|---|---|
| A | Không fit: Persistence | Chuẩn bắt buộc cùng dòng/cùng horizon |
| B | Nội bộ trước cutoff | Hiệu quả nội bộ trên lưới và đặc trưng chung |
| C | Công khai; tham số đổi thang nội bộ chỉ từ train | Đo khả năng chuyển miền, ghi rõ có hiệu chỉnh |
| D | Công khai + nội bộ trước cutoff | Kiểm tra bổ sung có lợi hay gây chuyển miền tiêu cực |

Giữ các tập đánh giá nội bộ giống hệt giữa A–D. Đầu tiên Ridge, RF, HGB theo cấu hình hữu hạn trong pipeline; thêm XGBoost/LightGBM chỉ trong môi trường nghiên cứu riêng sau khi pilot dữ liệu đạt, không cập nhật môi trường phục vụ. Trọng số pha trộn công khai:nội bộ thử cố định 1:1 và 1:3 theo tổng trọng số miền, không theo số hàng. Không để nguồn lớn lấn át nội bộ. Báo tất cả cấu hình, kể cả thất bại.

Chia theo thời gian và chu kỳ vật lý: W08-R1/W09 cùng chu kỳ; W11-R1/phần trước tưới R2 cùng chu kỳ. Các sensor/plot đồng thời trong một đợt tưới công khai không tách ngẫu nhiên sang train/test. Purge mọi cửa sổ có support lịch sử hoặc target giao ranh giới; scaler, imputer và lựa chọn biến chỉ fit train. Không suy diễn lịch sử không tưới từ việc biểu đồ phẳng.

Bài toán có điều kiện “không tưới thêm”: dùng nhật ký xác minh để loại cửa sổ chứa tưới trong horizon. Dữ liệu không có nhật ký đủ chi tiết không được gán nhãn “không tưới”; nghiên cứu unconditional phải báo riêng. Không lọc mẫu theo sai số model hoặc xóa bước nhảy chỉ vì model dự báo kém.

R1/R2 chỉ dùng phát triển hồi cứu. W11 gốc chỉ báo phân tích điều kiện và tách trước/sau di chuyển, không dùng ép chọn model. Sau phát triển cần một chu kỳ validation mới chưa xem để quyết định khóa. W12 giữ nguyên vai trò kiểm thử cuối, chỉ mở sau khi khóa model, preprocessing, features, cutoff và checksum.

## 7. Đánh giá và điều kiện dừng

Báo MAE, RMSE, Bias theo điểm phần trăm Smart Garden; skill = 100×(1−MAE_model/MAE_Persistence), không xác định khi baseline MAE=0. Báo số cửa sổ nhận/loại và lý do, số giờ thực, số chu kỳ; tách 0–2h, 2–6h, >6h sau tưới, mỗi horizon riêng. Trung bình theo chu kỳ, không để một chu kỳ dài quyết định kết quả. Bootstrap chỉ theo block/chu kỳ; ít chu kỳ thì nêu không đủ độ tin cậy, không coi hàng nghìn cửa sổ chồng lấn là hàng nghìn thí nghiệm độc lập.

Giữ mục tiêu dự kiến: MAE tốt hơn Persistence ít nhất 10%, RMSE không kém, không pha đủ dữ liệu nào kém MAE quá 5%. Trước validation phải khóa yêu cầu coverage theo lưới thực: không máy móc giữ ngưỡng 300 cửa sổ một phút cho lưới 30 phút. Đề xuất cần ít nhất hai chu kỳ validation mới, mỗi chu kỳ có đủ ba pha và ít nhất 6 giờ sau tưới; pha thiếu thì đánh dấu chưa kết luận, không tự cho PASS. Số chu kỳ này vẫn nhỏ, không bảo đảm tính tổng quát.

Nếu nguồn không có nhãn đo thực 30/60 phút, license rõ hoặc đủ chu kỳ: loại khỏi pilot và ghi lý do. Nếu nhánh kết hợp không ổn định hơn nội bộ/Persistence: dừng hướng trộn, giữ kết quả âm trong báo cáo. Không chọn mô hình chỉ để đạt mục tiêu “thắng”.

## 8. Công việc đã hoàn thành và bước chờ duyệt

Đã hoàn thành: rà soát kết quả v2/v3 và đường dự báo; khảo sát 9 nguồn; bảng khoảng trống metadata; thiết kế chuyển miền, đối chứng và chống rò rỉ. Chỉ tạo tài liệu khảo sát trong lượt này.

Phạm vi xin duyệt tiếp theo: tải **hyd.zip của HydReSGeo** và bộ **Flanders 4,9 MB** vào thư mục nghiên cứu riêng; xác minh số hàng, tần suất, event/timezone, license và checksum; chỉ nếu đạt mới chạy pilot A–D với Ridge/RF/HGB. Chưa tải Horti/GCEF khối lượng lớn, chưa cài XGBoost/LightGBM. Không thay production, không sửa raw nội bộ, không mở W12, giữ AI không có quyền điều khiển bơm.

Yêu cầu duyệt này xuất phát từ chỉ dẫn của người dùng: “Trước tiên… trình bày kế hoạch thực nghiệm để tôi duyệt”, không phải một bước xác nhận bổ sung cho việc đọc và viết báo cáo.

Việc người dùng cần làm lúc này: duyệt hoặc chỉnh phạm vi pilot trên. Chưa cần thu thêm một phiên chỉ để tăng số lượng. Khi chọn được giả thuyết từ pilot, mới thống nhất chu kỳ validation mới với đầu dò cố định và nhật ký đầy đủ.

## Cập nhật sau duyệt — 04/12/2026
Người dùng đã duyệt pilot. Đã hoàn thành kiểm định và đối chứng; xem [kết quả thực nghiệm](../../artifacts/public-pilot-20261204/README.md). Flanders bị giữ ngoài training do nhịp/nhật ký không phù hợp. HydReSGeo đã thử giới hạn; các nhánh công khai/kết hợp không cải thiện trên R1/R2. Kế hoạch ban đầu ở trên được giữ để truy vết quyết định; trạng thái “chờ duyệt” chỉ mô tả thời điểm lập kế hoạch.
