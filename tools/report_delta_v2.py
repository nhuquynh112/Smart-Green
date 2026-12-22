import json,hashlib
from pathlib import Path
import pandas as pd
from audit_w11 import verify_candidates
from train_w10 import DATA
p=Path('artifacts/delta-v2-20261203');m=pd.read_csv(p/'metrics.csv');verify_candidates()
lines=['# Cải tiến ΔSoil v2 — 03/12/2026','',
'## Phạm vi và tính độc lập',
'Đã thực hiện thực nghiệm offline, không sửa backend/firmware/dữ liệu gốc/mô hình production. R1 và R2 đã được xem và dùng để định hướng cải tiến: mọi kết quả ở đây là phát triển hồi cứu, không phải kiểm thử độc lập. W12 chưa đọc hoặc sử dụng. Không cho AI điều khiển bơm.',
'', '## Thay đổi',
'Bổ sung 5 đặc trưng nhân quả từ dữ liệu đầu vào: log(1+phút từ tưới), exp(-phút/120), exp(-phút/360), tương tác độ dốc 15 phút với hệ số 2 giờ, tương tác độ ẩm hiện tại với hệ số 2 giờ. Các hệ số 2/6 giờ được chọn sau quan sát dữ liệu phát triển, không tuyên bố là hằng số sinh lý cây. Không dùng độ ẩm tương lai để tạo đặc trưng.',
'Giữ nguyên ΔSoil, dựng lại soil và clip [0,100]. So sánh Persistence, Ridge cũ, Ridge fit lại cùng đặc trưng, Ridge có đặc trưng mới có/không ánh sáng, Random Forest và HistGradientBoosting có đặc trưng mới. Tham số cố định, không tìm kiếm thêm theo kết quả R2. StandardScaler chỉ fit train trong mỗi lượt. RF 150 cây depth6/minleaf20; HGB100 vòng/7 lá/minleaf20/L2=10/learning_rate=.05/early_stopping=false; Ridge alpha100.',
'', '## Chia dữ liệu',
'- Lượt R1: train C1/C3/C4 từ W01–03, W08-R1 sau lần tưới cuối, W09 và W10 đã cách ly lỗi; đánh giá W11-R1.',
'- Lượt R2: train các tập trên cộng W11-R1; đánh giá **chỉ phần sau tưới W11-R2**. Không fit bằng R2. Không nối cửa sổ giữa phiên hoặc qua mất mạng.',
'- Phần trước tưới R2 thuộc chu kỳ sau lần tưới R1 nên không dùng làm một chu kỳ đánh giá mới. R2 dùng 841/781 cửa sổ; R1 dùng 1095/1065. Khác tập của báo cáo R2 đầy đủ 1115/1025; chỉ so sánh các mô hình trên cùng dòng trong báo cáo này.',
'- Mọi nhãn train kết thúc trước lịch sử đầu vào đầu tiên của fold đánh giá; kiểm tra bằng assertion và splits.csv. Không dùng W11 lỗi/di chuyển đầu dò để fit.',
'', '## Kết quả tổng thể',
'Đơn vị MAE/RMSE là điểm phần trăm độ ẩm tương đối, không phải VWC. Skill dương nghĩa giảm MAE so với Persistence trên cùng mẫu.',
'', '| Horizon | Fold | Model | N | MAE | RMSE | Bias | Skill MAE |','|---|---|---|---:|---:|---:|---:|---:|']
for _,r in m[m.phase=='overall'].iterrows():lines.append(f'| {r.horizon} | {r.fold} | {r.model} | {r.n} | {r.mae:.4f} | {r.rmse:.4f} | {r.bias:.4f} | {r.skill_pct:.2f}% |')
lines+=['','## Lựa chọn phát triển và hạn chế',
'Theo tiêu chí đã ghi trong protocol cho lần chạy này (trung bình MAE/Persistence MAE đều trọng số hai fold), Ridge-age-light đứng đầu cho cả hai horizon. Đây là lựa chọn phát triển. Random Forest tốt hơn ở R2/60 phút nhưng kém ở R1; không chọn chỉ dựa trên lượt thuận lợi.',
'Artifact ridge_age_light-{30,60}-R2.joblib được lưu để tái lập: train trước R2, đã đánh giá trên R2; không được gọi là model chưa từng nhìn validation theo nghĩa lựa chọn. Các artifact khác lưu đủ để đối chứng. Chưa refit bằng R2.',
'', '| Horizon | Fold | Pha | N | Skill Ridge mới |','|---|---|---|---:|---:|']
for _,r in m[(m.model=='ridge_age_light')&(m.phase!='overall')].iterrows():lines.append(f'| {r.horizon} | {r.fold} | {r.phase} | {r.n} | {r.skill_pct:.2f}% |')
lines+=['','Cải thiện không đồng đều: hạn chế 2–6 giờ chưa giải quyết, đặc biệt R1/60 phút. Không đạt tiêu chí không giai đoạn nào kém quá 5% giữa các fold. Không triển khai hoặc tuyên bố đã thắng Persistence độc lập. Hai fold, cửa sổ chồng lấp và chỉ một chậu giới hạn kết luận.',
'Pha dùng thời gian tại mốc dự báo, đã trừ 1 phút từ minutes_since_water vì pipeline tính đặc trưng ở cuối bin. Quy tắc gộp và thang đo cũ không đổi. Việc thêm đặc trưng chỉ dùng giá trị sẵn có.',
'', '## Tiếp theo',
'Người dùng chưa cần bật thiết bị hoặc thu W12 trong tác vụ này. Giữ kết quả thất bại và ứng viên mới, tiếp tục nghiên cứu có giới hạn (thêm chu kỳ huấn luyện/đặc trưng chung và nguồn công khai sau nghiên cứu tương thích đã yêu cầu) thay vì hứa thắng bằng cách thu lại nguyên model. Khi khóa chính sách mới cần chu kỳ validation mới, vì R1/R2 đã phục vụ phát triển. W12 chỉ dành kiểm thử sau khóa. Không tự triển khai quy tắc chuyển mô hình ở 6 giờ để tận dụng kết quả đã biết.',
'', '## Tệp và kiểm tra',
'- tools/improve_delta_v2.py: đặc trưng, forward folds, fit và dự báo offline.',
'- tools/report_delta_v2.py: báo cáo và checksum.',
'- tools/tests/test_delta_v2.py: kiểm tra thứ tự thời gian, tái lập artifact/MAE, đặc trưng không dùng nhãn, ranh giới pha.',
'- artifacts/delta-v2-20261203/: protocol, metrics, splits, counts, predictions, 20 model artifacts, selection, tests, manifest.',
'Checksum mô hình W10 và đầu vào cũ được kiểm tra vẫn khớp. Production tiếp tục Persistence; can_trigger_pump=false, không thay SG_AI_COMMANDS_ENABLED. Báo cáo này không kiểm thử trực tiếp biến môi trường tiến trình backend.']
(p/'README.md').write_text('\n'.join(lines)+'\n')
inputs=[DATA/f'{x}-minutes.csv' for x in ['W01','W02','W03','W08-R1']]+[Path(f'datasets/{x}/{name}') for x,name in [('w09','minutes-conservative.csv'),('w10','minutes-conservative.csv'),('w11-r1','minutes-reviewed.csv'),('w11-r2','minutes-reviewed.csv')]]
paths=inputs+[Path('tools/improve_delta_v2.py'),Path('tools/report_delta_v2.py'),Path('tools/tests/test_delta_v2.py')]+[f for f in p.iterdir() if f.is_file() and f.name!='manifest.json']
(p/'manifest.json').write_text(json.dumps({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in paths},indent=2)+'\n')
