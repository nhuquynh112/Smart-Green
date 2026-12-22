"""Summarize saved measurements and predictions without retraining."""
import json,hashlib
from pathlib import Path
import pandas as pd,numpy as np
O=Path('artifacts/public-pilot-20261204')
def table(f):
 return '| '+' | '.join(map(str,f.columns))+' |\n|'+ '|'.join(['---']*len(f.columns))+'|\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in f.itertuples(index=False,name=None))+'\n'
def run():
 m=pd.read_csv(O/'metrics.csv');q=json.loads((O/'quality.json').read_text());spl=pd.read_csv(O/'splits.csv')
 # Verify real temporal support includes full oldest 3-minute aggregation bin.
 spl['first_test_history']=pd.to_datetime(spl.first_test_history,utc=True)-pd.Timedelta(minutes=3)
 assert (pd.to_datetime(spl.last_train_label,utc=True)<spl.first_test_history).all()
 spl.to_csv(O/'verified-splits.csv',index=False)
 for h in [30,60]:
  for fold in ['R1','R2']:
   p=pd.read_csv(O/f'predictions-{h}-{fold}.csv');assert np.isfinite(p.select_dtypes('number')).all().all()
   for name in p.columns.difference(['timestamp','actual','phase']):
    r=m[(m.horizon==h)&m.fold.eq(fold)&m.phase.eq('overall')&m.model.eq(name)].iloc[0]
    assert np.isclose((p[name]-p.actual).abs().mean(),r.mae)
    assert r.n==len(p)
 summary=m[m.phase.eq('overall')].copy()
 for c in ['mae','rmse','bias']:summary[c]=summary[c].round(4)
 summary.skill_pct=summary.skill_pct.round(2)
 counts=pd.read_csv(O/'internal-counts.csv')
 phase=m[m.model.eq('internal_ridge')&~m.phase.eq('overall')].copy();phase=phase[['horizon','fold','phase','n','mae','rmse','skill_pct']].round(4)
 text='''# Kết quả pilot dữ liệu công khai — 04/12/2026

## 1. Kết luận
Đã hoàn thành tải và kiểm định hai nguồn theo phạm vi được duyệt. Flanders chưa phù hợp bài toán có điều kiện 30/60 phút. HydReSGeo đủ để chạy **pilot chuyển miền giới hạn**, không đủ để chứng minh khả năng tổng quát giữa nhiều chu kỳ. Đã chạy 48 mô hình (3 thuật toán × 4 nhánh fit × 2 horizon × 2 lượt), cộng Persistence trên đúng cùng tập dòng. Tất cả nhánh công khai và kết hợp kém Persistence về MAE tổng thể ở cả hai lượt/horizon.

**Không chọn mô hình công khai/kết hợp để triển khai.** Kết quả âm được giữ nguyên, không tăng thử nghiệm để tìm một kết quả thắng. Ridge nội bộ với bộ biến chung là tín hiệu đáng nghiên cứu thêm; chưa được gọi là chiến thắng kiểm thử độc lập. Persistence tiếp tục phục vụ, `can_trigger_pump=false`; không sửa firmware/backend/cấu hình production và không dùng W12.

## 2. Dữ liệu đã kiểm định
### Flanders
Nguồn: [KU Leuven, DOI 10.48804/FQAAAM](https://rdr.kuleuven.be/dataset.xhtml?persistentId=doi:10.48804/FQAAAM), CC BY 4.0. Đã tải 7 tệp và kiểm tra checksum của nhà cung cấp: cả 7 khớp. Workbook có 65.768 hàng, 10 mã module, từ 06/04/2021 đến 02/10/2023; một sheet mang tên `sensordata2021_2022` nhưng dữ liệu có năm 2023. Có 2.388 hàng thừa trùng khóa module/timestamp, không có nhóm trùng xung đột giá trị. Median khoảng đo sau loại trùng để thống kê là 3.600,894 giây. Có 70.692/197.304 ô VWC ngoài dải 0,01–1 m³/m³ hoặc thiếu theo kiểm tra; đây là **ô đo**, không phải 70.692 hàng lỗi.

Nhật ký tưới và mưa là tổng **theo ngày**. Không tạo nhãn 30 phút bằng nội suy; không gán thời điểm tưới trong ngày. Đánh dấu chưa đủ điều kiện cho đối chứng có điều kiện “không tưới thêm” ở cả hai horizon. Điều này không phủ nhận khả năng dùng bộ này cho bài toán theo ngày hoặc dự báo 60 phút không điều kiện trong nghiên cứu khác. Raw không bị xóa hoặc chỉnh.

### HydReSGeo
Nguồn: [GFZ, DOI 10.5880/fidgeo.2020.015](https://doi.org/10.5880/fidgeo.2020.015), CC BY 4.0 theo tài liệu công bố. ZIP kiểm tra CRC đạt; lưu SHA256 cục bộ. Có 8.298 hàng TDR từ 18 sensor, 22 xung tưới; đo vào các ngày 14,15,16,21/08/2017. Nhịp thường khoảng 180 giây, có 17 chuyển timestamp ngược thứ tự trong tệp; không có khóa sensor/timestamp trùng. Sắp xếp bản dẫn xuất theo timestamp, không sửa nguồn.

Chỉ dùng ngày 15/08, sau xung tưới cuối của từng field, và tách tại khoảng cách >190 giây hoặc giá trị không hợp lệ. Không dùng các ngày sau khi chưa xác minh lịch sử nước/mưa giữa các đợt. Còn 1.557 cửa sổ 30 phút và 1.377 cửa sổ 60 phút. Nhiều sensor cùng một sự kiện không được coi là nhiều chu kỳ độc lập. Dữ liệu ngoài đồng và diễn biến sau các xung tưới lớn khác chậu Smart Garden.

## 3. Tiền xử lý và đối chứng
- Lưới 3 phút, nhãn đặt ở mép phải: giá trị chỉ từ phép đo trong khoảng 3 phút vừa kết thúc. Public lấy phép đo cuối; internal median đủ ba phút hợp lệ. Không nội suy/forward-fill.
- Đặc trưng chung: đất hiện tại, lag 30/60 phút và slope 30 phút. Hỗ trợ thực tế kéo dài 63 phút vì bin cũ nhất rộng 3 phút. Horizon 30/60 là khoảng cách giữa các mép bin, không phải khẳng định phép đo tức thời đúng từng giây.
- Giữ mặt nạ kiểm định nội bộ. `water_event_count` là số tích lũy, không phải cờ đang tưới; phát hiện sự kiện bằng tăng số lần hoặc reset thời gian từ tưới. Cửa sổ qua sự kiện, thiếu dữ liệu hay khoảng mất mạng bị loại.
- Median/IQR chỉ tính từ cửa sổ train: riêng từng sensor công khai và riêng tập train nội bộ mỗi lượt. Dự báo Δz, chuyển ngược bằng IQR nội bộ. Không coi % Smart Garden là VWC.
- Nhánh public sử dụng hiệu chỉnh thang đo từ **train nội bộ**, không phải zero-shot. Hai nhánh trộn có tổng trọng số public:internal 1:1 và 1:3; không để số lượng hàng tự quyết định tỷ trọng.
- Ridge alpha=100; RF 150 cây, depth=6, leaf=20; HGB 100 vòng, 7 lá, L2=10, leaf=20, learning-rate=0,05, không early stopping. Seed=42, không dò tham số theo kết quả.
- R1 fit các phiên trước R1; R2 fit các phiên trước cộng R1, chỉ chấm R2 sau tưới. Phần đầu R2 thuộc chu kỳ R1 không chấm như chu kỳ mới. Các scaler chỉ fit train. R1/R2 đã xem nhiều lần nên chỉ là phát triển hồi cứu.
- Không dùng nhiệt độ đất thay nhiệt độ không khí; không quy đổi ánh sáng ADC sang lux. Chưa cài XGBoost/LightGBM.

## 4. Số cửa sổ và kiểm tra ranh giới
'''+table(spl)+ '\nSố cửa sổ nội bộ theo phiên, trước khi ghép train:\n\n'+table(counts)+'''
Các tập trên nhỏ hơn pipeline một phút/lịch sử 15 phút trước đây. Không so trực tiếp MAE mới với số cũ rồi kết luận nâng cấp. Public không được chấm trên chính dữ liệu đã fit; mục tiêu pilot là đánh giá chuyển miền trên dữ liệu nội bộ sau cutoff.

## 5. Kết quả đầy đủ trên cùng tập dòng
MAE/RMSE/Bias tính theo **điểm phần trăm Smart Garden**. Skill dương là tốt hơn Persistence, âm là kém hơn. Bias = dự báo − thực tế.

'''+table(summary[['horizon','fold','model','n','mae','rmse','bias','skill_pct']])+'''
## 6. Độ ổn định và giới hạn
Kết quả theo pha của Ridge nội bộ:

'''+table(phase)+'''
Tất cả chỉ số theo pha/thuật toán/nhánh được lưu trong `metrics.csv`. Pha đầu chỉ có phần sau khi đã đủ lịch sử 60 phút, không đại diện đầy đủ ngay sau tưới. Không coi vài chục cửa sổ chồng lấn là các quan sát độc lập.

Kết quả public/mixed cho thấy chuyển miền tiêu cực **trong thiết kế đã thử**. Không đủ bằng chứng kết luận mọi dataset công khai đều vô ích. Chuẩn hóa median/IQR không làm tương đương tốc độ thấm/khô, đất, độ sâu, cảm biến hoặc lượng tưới. Việc chỉ có một ngày tưới công khai là giới hạn lớn; chưa biết mức đóng góp riêng của từng nguyên nhân.

Ridge nội bộ có skill tổng thể 9,40%/15,32% (30 phút R1/R2), 22,53%/21,52% (60 phút). 30 phút R1 chưa đạt mốc 10%; kết quả 60 phút có triển vọng nhưng vẫn cần validation mới. Không dùng các kết quả này để tự duyệt W12 hoặc thay model.

## 7. Kiểm thử và tính tái lập
- 4 kiểm thử bảo vệ cửa sổ không qua thiếu dữ liệu, horizon/lag, scaler không fit evaluation và xử lý bộ đếm tưới tích lũy đã đạt.
- Kiểm tra lại MAE và số dòng cho toàn bộ dự báo đã lưu: khớp bảng metrics.
- Kiểm tra nhãn train cuối trước toàn bộ hỗ trợ lịch sử test đầu (kể cả bin 3 phút): đạt.
- Raw có manifest SHA256; artifact/model, mã thực nghiệm và báo cáo có manifest riêng. Không thực thi notebook tải về.
- Script: `tools/audit_public_pilot.py` (Python bundled, đọc Excel), `tools/run_public_pilot.py` (venv AI), `tools/report_public_pilot.py`, `tools/tests/test_public_pilot.py`.

## 8. Bước tiếp theo
Dừng trộn HydReSGeo theo cách hiện tại. Giữ Ridge nội bộ như ứng viên phát triển; kế hoạch tiếp theo hợp lý là khóa một cấu hình nội bộ và đánh giá trên **validation mới**, thay vì tiếp tục thử nhiều model trên R1/R2. Chưa bắt đầu W12. Trước phiên mới cần thống nhất tên/tiêu chí và giữ đầu dò cố định; ghi giờ và lượng tưới thực, chỉ tưới khi cây cần. Không có bảo đảm thu thêm sẽ làm mô hình thắng.

Nếu tiếp tục nhánh công khai sau pilot này, ưu tiên nguồn nhà kính có chu kỳ tưới và cảm biến gần hơn; cần phạm vi mới cho Horti-M3 hoặc nguồn khác. Flanders không tự động được chuyển sang training vì đã tải được.
'''
 (O/'README.md').write_text(text)
 paths=list(O.glob('*'))+[Path(f) for f in ['tools/audit_public_pilot.py','tools/run_public_pilot.py','tools/report_public_pilot.py','tools/tests/test_public_pilot.py']]
 (O/'manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file() and p.name!='manifest.json'},indent=2)+'\n')
 print('Verified every saved overall metric, row count and temporal split; report and manifest saved.')
if __name__=='__main__':run()
