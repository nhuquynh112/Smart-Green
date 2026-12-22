"""Diagnostic R3 evaluation of W10-frozen candidates; no fit and no deployment."""
import sys,json,hashlib
from pathlib import Path
import pandas as pd,numpy as np,joblib
sys.path[:0]=['tools','ai']
from audit_w11 import verify_candidates
from smart_green_ai.light_features import light_supervised
from smart_green_ai.delta_experiment import predict_delta
P=Path('datasets/w11-r3/reviewed');O=Path('artifacts/w11-r3-evaluation-20261204')
def run():
 verify_candidates();O.mkdir(exist_ok=False);m=pd.read_csv(P/'minutes-reviewed.csv');metrics=[]
 for h in [30,60]:
  r,_=light_supervised(m,h)
  pred=pd.DataFrame(dict(timestamp=r.index,label_time=r.label_time.to_numpy(),actual=r.target.to_numpy(),persistence=r.soil_pct.to_numpy()))
  pred['segment']=np.where(r.index<pd.Timestamp('2026-12-04T09:13Z'),'before_wire_fault','after_guard')
  for variant in ['control','light']:
   for kind in ['ridge','random_forest','hist_gradient_boosting']:
    b=joblib.load(f'artifacts/w10-ai-20261129/horizon-{h}/{kind}_{variant}.joblib')
    pred[kind+'_'+variant]=predict_delta(b['model'],r,b['metadata']['features'])
  pred.to_csv(O/f'predictions-{h}.csv',index=False)
  for segment,g in [('overall',pred)]+list(pred.groupby('segment')):
   base=(g.persistence-g.actual).abs().mean()
   for name in pred.columns.difference(['timestamp','label_time','actual','segment']):
    err=g[name]-g.actual;metrics.append(dict(horizon=h,segment=segment,model=name,n=len(g),mae=err.abs().mean(),rmse=np.sqrt((err**2).mean()),bias=err.mean(),skill_pct=100*(1-err.abs().mean()/base) if base else None))
 f=pd.DataFrame(metrics);f.to_csv(O/'metrics.csv',index=False)
 protocol=dict(status='diagnostic_only',fit_performed=False,candidates='12 W10-frozen models verified using source manifest; trained before R2 watering cycle',not_evaluated='R1/R2-refit pilot/v2/v3 models: avoid same-cycle contamination or post-hoc model selection',R3_role='Continuation of R2 watering cycle, no new watering in R3; cannot test early post-water dynamics',production='Persistence',can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=False,W12_used=False)
 (O/'protocol.json').write_text(json.dumps(protocol,indent=2))
 lines=['# Đánh giá chẩn đoán W11-R3 — 04/12/2026','','## Phạm vi','Dùng 12 artifact đã khóa từ W10, kiểm tra checksum trước và sau. Không fit lại; không sử dụng mô hình đã fit R2 để chấm R3. Đây là đánh giá chẩn đoán được chọn sau khi biết chất lượng R3, không phải xác nhận đạt kiểm thử độc lập hoặc lựa chọn mô hình cuối.','','R3 không tưới, tiếp tục chu kỳ R2. Kết quả không chứng minh khả năng dự báo giai đoạn 0–6 giờ sau tưới. Giữ khoảng cách ly lỗi và đệm phục hồi; không sửa telemetry.','','## Kết quả tổng thể','Đơn vị MAE/RMSE/Bias: điểm phần trăm Smart Garden; skill dương tốt hơn Persistence.','','| Horizon | Model | N | MAE | RMSE | Bias | Skill % |','|---|---|---:|---:|---:|---:|---:|']
 for row in f[f.segment.eq('overall')].itertuples():lines.append(f'| {row.horizon} | {row.model} | {row.n} | {row.mae:.4f} | {row.rmse:.4f} | {row.bias:.4f} | {row.skill_pct:.2f} |')
 lines+=['','## Quyết định','Không thay model. Các kết quả theo đoạn trước lỗi và sau khoảng đệm nằm trong metrics.csv. Không chọn riêng đoạn tốt hoặc mô hình tốt nhất trong bảng để gọi là đạt. Cần khóa một ứng viên cùng tiêu chí trước một chu kỳ validation mới; W12 tiếp tục chưa dùng.','']
 (O/'README.md').write_text('\n'.join(lines));verify_candidates()
 files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in O.iterdir() if p.is_file()};files[str(P/'minutes-reviewed.csv')]=hashlib.sha256((P/'minutes-reviewed.csv').read_bytes()).hexdigest();files['tools/evaluate_w11_r3.py']=hashlib.sha256(Path('tools/evaluate_w11_r3.py').read_bytes()).hexdigest();(O/'manifest.json').write_text(json.dumps(files,indent=2))
 print(f[f.segment.eq('overall')].to_string(index=False))
if __name__=='__main__':run()
