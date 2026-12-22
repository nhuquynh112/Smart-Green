import json,hashlib
from pathlib import Path
import pandas as pd
from audit_w11 import verify_candidates
from train_w10 import DATA
p=Path('artifacts/delta-v3-20261203');m=pd.read_csv(p/'metrics.csv');d=pd.read_csv(p/'decision.csv');verify_candidates()
lines=['# ΔSoil v3 — thử nghiệm cân bằng giai đoạn, 03/12/2026','',
'## Kết luận',
'Đã hoàn thành 5 cấu hình cố định × 2 horizon × 2 lượt forward-cycle. Không cấu hình nào đạt đồng thời mức cải thiện tổng >=10%, RMSE không kém và không pha nào kém MAE quá 5% ở cả R1 và R2. Không thay production hoặc tự duyệt W12. Giữ Ridge v2 làm tham chiếu phát triển, Persistence làm dự báo đang phục vụ.',
'', '## Những gì thay đổi trong thực nghiệm',
'1. Ridge-v2-reference tái lập chính xác kết quả trước trên cùng dòng.',
'2. Ridge-balanced: cùng đặc trưng v2 nhưng cân bằng tổng trọng số mỗi chu kỳ và mỗi giai đoạn hiện diện trong chu kỳ.',
'3. Ridge-interactions: không ánh sáng, thêm slope×decay6h, soil×decay6h, soil/(1+age/60), có cân bằng.',
'4. Ridge-relative: như trên, target delta/max(current_soil,5), dựng lại bằng current_soil; chỉ giả thuyết về tỷ lệ tương đối, không chuyển thành VWC.',
'5. HGB-balanced: cùng đặc trưng không ánh sáng mới và trọng số, giữ tham số cố định như v2.',
'Các trọng số và scaler chỉ fit trên train; không dùng target của tập đánh giá. Không dùng quy tắc chuyển model ở 6 giờ. Không chọn riêng phiên tốt để báo đạt. Toàn bộ thông số ở protocol.json, model artifact được lưu để tái lập.',
'', '## Chia tập và phạm vi',
'R1: fit C1/C3/C4 trước R1; R2: fit các chu kỳ đó cộng R1. R2 chỉ phần sau tưới; phần trước tưới thuộc chu kỳ R1 và không được coi là một chu kỳ mới. Không tạo cửa sổ qua khoảng mất mạng. Nhãn train cuối luôn trước lịch sử đầu vào test đầu. W12 không sử dụng. Do đã xem R1/R2 để chọn giả thuyết, đây là phát triển hồi cứu, không phải kiểm thử độc lập.',
'', '## Tổng hợp theo hai lượt',
'Điểm trung bình là trung bình skill MAE hai lượt, không gộp tất cả cửa sổ. Worst-phase là giai đoạn kém nhất trong cả hai lượt.',
'', '| Horizon | Cấu hình | Skill trung bình | Skill pha kém nhất | Đạt điều kiện phát triển |','|---|---|---:|---:|---|']
for _,r in d.iterrows():lines.append(f'| {r.horizon} | {r.model} | {r.mean_overall_skill:.2f}% | {r.worst_phase_skill:.2f}% | {r.development_gate_passed} |')
lines+=['','## Kết quả chi tiết', '| Horizon | Fold | Model | N | MAE | RMSE | Bias | Skill |','|---|---|---|---:|---:|---:|---:|---:|']
for _,r in m[m.phase=='overall'].iterrows():lines.append(f'| {r.horizon} | {r.fold} | {r.model} | {r.n} | {r.mae:.4f} | {r.rmse:.4f} | {r.bias:.4f} | {r.skill_pct:.2f}% |')
lines+=['','## Điều rút ra',
'- HGB-balanced ở R2/60 phút/2–6 giờ cải thiện 10,09%, nhưng cùng pha ở R1 lại kém 28,67%. Không đủ chứng cứ chọn để triển khai.',
'- Biến thể target tương đối kém tổng thể; không giữ làm ứng viên ưu tiên.',
'- W10/C4 chỉ có 11 cửa sổ 2–6 giờ ở horizon60. Cân bằng không giới hạn đã nâng tổng trọng số của 11 cửa sổ lên bằng 105 cửa sổ đầu chu kỳ. Đây là đặc tính đã đo của thiết kế trọng số, không phải bằng chứng duy nhất giải thích sai số. Không áp dụng trọng số này vào production.',
'- Có dữ liệu 2–6 giờ ở nhiều chu kỳ; không thể nói chỉ thiếu số mẫu. Độ khác biệt giữa các chu kỳ, lỗi cảm biến lịch sử, thang tương đối và lựa chọn đặc trưng vẫn là giới hạn. Chưa chứng minh quan hệ nhân quả.',
'', '## Quyết định và bước có thể làm tiếp',
'Không thu thêm chỉ để thử lại các mô hình này. Chưa cần người dùng bật thiết bị. Không khẳng định AI đã hoàn thiện. Nếu mở lượt thử tiếp, cần ghi giả thuyết và ngân sách trước (ví dụ trọng số có giới hạn hoặc đặc trưng vật lý tương thích) và giữ các thử thất bại; không thử vô hạn trên R1/R2 rồi gọi điểm tốt nhất là kiểm thử.',
'Nguồn công khai là hướng nghiên cứu riêng còn cần kiểm chứng đơn vị/cadence/license; chưa tải/trộn vào lượt này. Một phiên validation mới chỉ cần khi có ứng viên và quy trình cụ thể đáng kiểm tra. W12 tiếp tục dành cho kiểm thử sau khóa; R1/R2 không còn là test độc lập.',
'', '## Tệp và kiểm tra',
'Đã thêm tools/improve_delta_v3.py, tools/report_delta_v3.py, tools/tests/test_delta_v3.py; output nằm trong artifacts/delta-v3-20261203. Có protocol, metrics đầy đủ từng pha, training-coverage, splits, predictions, 20 artifact, decision, tests và manifest SHA256.',
'Kiểm tra tính độc lập trọng số với nhãn, forward-time, tái lập v2, tái lập dự báo từ artifact và tính lại MAE. Đã kiểm tra model/input W10 vẫn nguyên checksum. Không sửa firmware/backend/dataset gốc/cấu hình phục vụ. can_trigger_pump=false; không thay SG_AI_COMMANDS_ENABLED.']
(p/'README.md').write_text('\n'.join(lines)+'\n')
inputs=[DATA/f'{s}-minutes.csv' for s in ['W01','W02','W03','W08-R1']]+[Path(f'datasets/{s}/{n}') for s,n in [('w09','minutes-conservative.csv'),('w10','minutes-conservative.csv'),('w11-r1','minutes-reviewed.csv'),('w11-r2','minutes-reviewed.csv')]]
paths=inputs+[Path('tools')/n for n in ['improve_delta_v3.py','improve_delta_v2.py','report_delta_v3.py','tests/test_delta_v3.py']]+[f for f in p.iterdir() if f.is_file() and f.name!='manifest.json']
(p/'manifest.json').write_text(json.dumps({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in paths},indent=2)+'\n')
