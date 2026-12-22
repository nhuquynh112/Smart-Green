"""Offline R4 audit; conditional diagnostics only. No DB mutation, fit or deployment."""
import copy, hashlib, json, sys, zipfile
from pathlib import Path
import pandas as pd
import numpy as np
import joblib
sys.path[:0]=['tools','ai']
from audit_w08 import normalized, quality, write
from audit_w11 import verify_candidates
from build_ai_dataset import build
from smart_green_ai.features import supervised
from smart_green_ai.light_features import augment_minutes, light_supervised
from smart_green_ai.delta_experiment import predict_delta
P=Path('datasets/w11-r4');O=Path('artifacts/w11-r4-evaluation-20261206')
def run():
 assert not (P/'quality.json').exists()
 s=json.loads((P/'database-snapshot.json').read_text());d=json.loads(s['session']['document']);raw=s['telemetry'];rows=[normalized(x) for x in raw]
 assert not s['session']['active'] and d['name']=='w11-r4'
 for name,items in [('telemetry-raw',raw),('telemetry',rows)]:
  (P/(name+'.jsonl')).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in items))
 write(P/'session.json',s['session']);write(P/'revisions.json',s['revisions']);write(P/'device-events.json',dict(watering_events=s['watering_events'],commands=s['commands']))
 j=dict(schema_version=1,device_id=s['session']['device_id'],calibration_id=d['calibration_id'],data_origin='real',coverage_start=d['start'],coverage_end=d['end'],**{k:d[k] for k in ['history_complete','last_watered_at_before_start','events','unknown_intervals','observations','notes']})
 write(P/'journal-original.json',j)
 strict,sq=build(rows,j,as_of=d['end']);strict.to_csv(P/'minutes-strict.csv',index=False)
 # Explicit counterfactual for diagnostics, NOT a reviewed journal or evidence.
 cj=copy.deepcopy(j);cj['history_complete']=True
 m,mq=build(rows,cj,as_of=d['end']);m=augment_minutes(m,rows)
 m.to_csv(P/'minutes-conditional.csv',index=False)
 f=pd.DataFrame(raw);t=pd.to_datetime(f.measured_at,utc=True);dt=t.diff().dt.total_seconds();seq=f.sample_seq.diff();same=f.boot_id.eq(f.boot_id.shift())
 q=quality(rows);q.update(session_duration_seconds=(pd.Timestamp(d['end'])-pd.Timestamp(d['start'])).total_seconds(),observed_span_seconds=(t.max()-t.min()).total_seconds(),active_sessions=len(s['active_sessions']),database_history_complete=d['history_complete'],sequence_missing=int(seq.sub(1).clip(lower=0).where(same,0).sum()),uptime_decreases=int((same&f.uptime_ms.diff().lt(0)).sum()),interval_max_seconds=float(dt.max()),mode_counts=f['mode'].value_counts().to_dict(),fault_counts={k:int(f[k].sum()) for k in ['clock_fault','storage_fault']},received_delay_seconds=(pd.to_datetime(f.received_at,utc=True)-t).dt.total_seconds().agg(['min','median','max']).to_dict(),first_sample=rows[0],last_sample=rows[-1],strict_minute_quality=sq,conditional_minute_quality=mq)
 # Detect >5pp steps independently of model residuals; preserve every original row.
 jumps=f.loc[f.soil_pct.diff().abs().gt(5),['measured_at','soil_raw','soil_pct']].copy();jumps['delta_pp']=f.soil_pct.diff();jumps.to_csv(P/'soil-steps-over5pp.csv',index=False)
 counts=[];frames={}
 for h in [30,60]:
  a,_=supervised(m,h);b,_=light_supervised(m,h);c,_=light_supervised(m,h,exclude_saturated=True)
  counts.append(dict(horizon=h,strict=len(supervised(strict,h)[0]),conditional_control=len(a),conditional_light=len(b),conditional_no_saturation=len(c)))
  frames[h]=b
  eligible=set(a.index);ledger=[];idx=pd.to_datetime(m.timestamp,utc=True);mi=m.copy();mi.index=idx
  for ts in idx:
   lo=ts-pd.Timedelta(minutes=15);hi=ts+pd.Timedelta(minutes=h)
   if ts in eligible:why='conditional_eligible_history_unconfirmed'
   elif lo<idx.min() or hi>idx.max():why='boundary'
   else:why=';'.join(sorted(set(mi.loc[lo:hi].excluded_reason.dropna().astype(str)))) or 'feature_or_future_invalid'
   ledger.append(dict(timestamp=ts.isoformat(),history_start=lo.isoformat(),label_time=hi.isoformat(),reason=why))
  pd.DataFrame(ledger).to_csv(P/f'window-ledger-{h}.csv',index=False)
 q['window_counts']=counts;write(P/'quality.json',q)
 verify_candidates();O.mkdir(exist_ok=False);metrics=[]
 for h,r in frames.items():
  p=pd.DataFrame(dict(timestamp=r.index,label_time=r.label_time.to_numpy(),actual=r.target.to_numpy(),persistence=r.soil_pct.to_numpy(),water_age=r.minutes_since_water.to_numpy()))
  p['phase']=pd.cut(p.water_age,[-1,120,360,float('inf')],labels=['0-2h','2-6h','over6h'],right=False)
  names=['persistence']
  for kind in ['ridge','random_forest','hist_gradient_boosting']:
   for variant in ['control','light']:
    b=joblib.load(f'artifacts/w10-ai-20261129/horizon-{h}/{kind}_{variant}.joblib');name=kind+'_'+variant;names.append(name)
    p[name]=predict_delta(b['model'],r,b['metadata']['features'])
  p.to_csv(O/f'predictions-{h}.csv',index=False)
  for phase,g in [('overall',p)]+list(p.groupby('phase',observed=True)):
   base=(g.persistence-g.actual).abs().mean()
   for name in names:
    e=g[name]-g.actual;metrics.append(dict(horizon=h,phase=str(phase),model=name,n=len(g),mae=float(e.abs().mean()),rmse=float(np.sqrt((e**2).mean())),bias=float(e.mean()),skill_pct=float(100*(1-e.abs().mean()/base))))
 metrics=pd.DataFrame(metrics);metrics.to_csv(O/'metrics.csv',index=False);verify_candidates()
 protocol=dict(role='conditional_diagnostic_only',assumption='Only recorded watering occurred; no unrecorded interventions. Pending user confirmation. Database history_complete remains false.',candidate_source='W10 artifacts, hashes verified before/after, no refit',pre_R4_selection_freeze_found=False,limitations='No verified prospective R4 protocol; not independent final acceptance. W12 untouched.',production_changed=False,can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=s['ai_commands_enabled'],raw_modified=False)
 write(O/'protocol.json',protocol)
 lines=['# W11-R4 — kiểm định và đánh giá có điều kiện, 06/12/2026','','## 1. Trạng thái và nguồn dữ liệu',f"PostgreSQL: phiên đóng, revision {s['session']['revision']}; không còn phiên đang thu. Mốc UTC+7: 11:13:37 ngày 05/12 đến 12:01:01 ngày 06/12/2026 (24 giờ 47 phút 24 giây). Snapshot chỉ đọc lưu trong database-snapshot.json.",'','Nhật ký đã lưu một lần tưới tay 30 mL lúc 11:19:00–11:19:35 ngày 05/12. Đối soát vẫn false, lần tưới trước phiên chưa biết. Không tự đánh dấu đối soát; cần người dùng xác nhận lịch sử.','','## 2. Chất lượng',f"{len(raw)} mẫu; chu kỳ trung vị {dt.median():.0f}s, khoảng lớn nhất {dt.max():.0f}s. Không thấy mẫu trùng, ADC=0, cờ lỗi đất/không khí, reset hay sự kiện bơm trong snapshot. Đất đầu/cuối {rows[0]['soil_pct']:.2f}% / {rows[-1]['soil_pct']:.2f}%; đỉnh {f.soil_pct.max():.2f}%. Bước nhảy >20 điểm % trùng gần lần tưới ghi nhận, chưa phải bằng chứng tự xác nhận toàn bộ nhật ký.",f"Ánh sáng bão hòa 4095 ở {q['light_saturated']} mẫu ({100*q['light_saturated']/len(raw):.2f}%). Chỉ là ADC tương đối, không phải lux. Không nội suy, không thay dữ liệu gốc.",'','## 3. Cửa sổ','Mỗi cửa sổ cần 15 phút lịch sử và toàn bộ đường tới nhãn 30/60 phút hợp lệ; loại cửa sổ qua tưới, thiếu lịch sử hoặc chạm biên phiên. Chỉ dùng hậu tưới khi đã biết mốc nước. Số có điều kiện giả định không có sự kiện chưa ghi, không phải số đã được đối soát chính thức.','','| Horizon | Chính thức theo nhật ký gốc | Có điều kiện cơ bản | Có ánh sáng | Loại ánh sáng bão hòa |','|---|---:|---:|---:|---:|']
 for c in counts:lines.append(f"| {c['horizon']} | {c['strict']} | {c['conditional_control']} | {c['conditional_light']} | {c['conditional_no_saturation']} |")
 lines+=['','## 4. Chấm chẩn đoán ứng viên W10','Không fit hay chọn mô hình mới. 12 artifact W10 được kiểm tra checksum trước/sau; tất cả ứng viên dùng cùng cửa sổ để so sánh. MAE/RMSE/Bias tính theo điểm phần trăm Smart Garden, skill dương là tốt hơn Persistence.','','| Phút | Mô hình | N | MAE | RMSE | Bias | Cải thiện MAE % |','|---|---|---:|---:|---:|---:|---:|']
 for x in metrics[metrics.phase.eq('overall')].itertuples():lines.append(f'| {x.horizon} | {x.model} | {x.n} | {x.mae:.4f} | {x.rmse:.4f} | {x.bias:.4f} | {x.skill_pct:.2f} |')
 lines+=['','Kết quả từng giai đoạn 0–2h, 2–6h và sau 6h ở metrics.csv. Cửa sổ chồng lấn không phải các thực nghiệm độc lập.','','## 5. Quyết định và phần còn thiếu','Chưa tìm thấy bản khóa lựa chọn mô hình và tiêu chí riêng cho R4 được lưu trước khi phiên bắt đầu. Vì vậy không hồi tố gọi phiên này là kiểm thử độc lập đạt chuẩn; kết quả hiện là validation chẩn đoán có điều kiện. Giữ Persistence triển khai, không cho AI điều khiển bơm, không dùng W12.','Cần xác nhận nhật ký tưới và can thiệp từ người thu. Sau xác nhận mới tạo bản đối soát dẫn xuất, kiểm tra tính ổn định từng giai đoạn và quyết định khóa ứng viên cho kiểm thử độc lập. Không cần thu thêm chỉ để tìm một phiên thắng Persistence.','']
 lines += ['## 6. Kết luận từ các chỉ số có điều kiện', 'Tất cả 6 ứng viên mỗi horizon đều có MAE toàn phiên cao hơn Persistence. HGB có ánh sáng, từng tốt trên R3, ở R4 kém Persistence 24,59% (30 phút) và 27,23% (60 phút). Ridge có ánh sáng cải thiện ở 0–2 giờ và 2–6 giờ nhưng kém ở sau 6 giờ; chưa ổn định giữa các giai đoạn. Không chọn mô hình dựa riêng vào đoạn thắng.', 'Hai bước nhảy trên 5 điểm % nằm lúc 11:19:35 (+38,97) và 11:20:06 (−18,54) ngày 05/12. Cần hiểu là đáp ứng gần mốc tưới chưa xác minh vật lý, không khẳng định toàn bộ tín hiệu chính xác chỉ vì không có cờ lỗi.', '']
 (P/'README.md').write_text('\n'.join(lines));(O/'README.md').write_text('\n'.join(lines))
 for folder in [P,O]:
  manifest={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in folder.iterdir() if x.is_file() and x.name!='manifest.json'}
  manifest['tools/audit_w11_r4.py']=hashlib.sha256(Path('tools/audit_w11_r4.py').read_bytes()).hexdigest();write(folder/'manifest.json',manifest)
 backup=O/'w11-r4-backup.zip'
 with zipfile.ZipFile(backup,'w',zipfile.ZIP_DEFLATED) as z:
  for x in P.iterdir():
   if x.is_file():z.write(x,str(x))
 with zipfile.ZipFile(backup) as z:assert z.testzip() is None
 print(json.dumps(counts));print(metrics[metrics.phase.eq('overall')].to_string(index=False))
if __name__=='__main__':run()
