"""Apply explicit user watering-history confirmation to a derived R3 journal only."""
import sys,json,hashlib,zipfile
from pathlib import Path
import pandas as pd
sys.path[:0]=['tools','ai']
from build_ai_dataset import build
from smart_green_ai.features import supervised
from smart_green_ai.light_features import augment_minutes,light_supervised
P=Path('datasets/w11-r3');O=P/'reviewed';O.mkdir(exist_ok=True)
assert not (O/'quality.json').exists()
j=json.loads((P/'journal-original.json').read_text());j['last_watered_at_before_start']='2026-12-02T21:30:06+07:00';j['history_complete']=True
j['notes']+='\nDerived review 04/12/2026: user explicitly confirms no additional watering after Dec2 21:30:06 and no watering in R3; wire touch only during fault. Original DB journal unchanged.'
(O/'journal-reviewed.json').write_text(json.dumps(j,ensure_ascii=False,indent=2))
rows=[json.loads(x) for x in (P/'telemetry.jsonl').read_text().splitlines()]
m,q=build(rows,j,as_of=j['coverage_end']);m=augment_minutes(m,rows)
t=pd.to_datetime(m.timestamp,utc=True);a=pd.Timestamp('2026-12-04T09:13Z');b=pd.Timestamp('2026-12-04T09:42Z');mask=(t>=a)&(t<b)
m.loc[mask,'soil_pct']=float('nan');m.loc[mask,'excluded_reason']=m.loc[mask,'excluded_reason'].fillna('')+';wire_fault_and_recovery_guard'
m.to_csv(O/'minutes-reviewed.csv',index=False)
counts=[]
for h in [30,60]:
 r,_=supervised(m,h);l,_=light_supervised(m,h)
 assert not (((r.index-pd.Timedelta(minutes=15))<b)&(r.label_time>=a)).any()
 counts.append(dict(horizon=h,valid_control=len(r),valid_with_light=len(l)))
 pd.DataFrame(dict(timestamp=r.index,label_time=r.label_time.to_numpy())).to_csv(O/f'eligible-windows-{h}.csv',index=False)
q.update(window_counts=counts,derived_history_complete=True,database_journal_changed=False,prior_water_confirmed_by_user=True,can_trigger_pump=False,validation_status='Not independent: no verified candidate freeze before R3; same watering cycle as R2, do not split across train/test',guard_start=str(a),guard_end=str(b))
(O/'quality.json').write_text(json.dumps(q,ensure_ascii=False,indent=2))
(O/'README.md').write_text('# W11-R3 — bổ sung đối soát ngày 04/12/2026\n\nNgười dùng xác nhận không tưới thêm sau lần tưới R2 kết thúc 21:30:06 ngày 02/12, không tưới trong R3, chỉ chạm dây khi xảy ra lỗi. Bản nhật ký dẫn xuất đã xác nhận lịch sử; bản nhật ký PostgreSQL và dữ liệu gốc không bị sửa trong lượt này.\n\n'+ '\n'.join(f"- Horizon {r['horizon']}: {r['valid_control']} cửa sổ cơ bản; {r['valid_with_light']} cửa sổ có ánh sáng." for r in counts)+'\n\nGiữ cách ly 16:13 đến trước 16:42 ngày 04/12 và loại mọi cửa sổ đi qua khoảng này. Các số 0 trong báo cáo ban đầu là trạng thái trước khi bổ sung bằng chứng, không phải kết quả sau đối soát.\n\nR3 tiếp tục cùng chu kỳ tưới R2: không được dùng R2 để fit rồi gọi R3 là kiểm thử độc lập theo chu kỳ. Chưa fit, chọn hoặc triển khai mô hình trên R3; giữ Persistence, không cho AI điều khiển bơm.\n')
files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in O.iterdir() if p.is_file() and p.name!='manifest.json'}
files['tools/review_w11_r3.py']=hashlib.sha256(Path('tools/review_w11_r3.py').read_bytes()).hexdigest()
(O/'manifest.json').write_text(json.dumps(files,indent=2))
zp=Path('artifacts/w11-r3-inspection/w11-r3-reviewed-backup.zip')
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
 for p in P.rglob('*'):
  if p.is_file():z.write(p,str(p))
with zipfile.ZipFile(zp) as z:assert z.testzip() is None
print(counts)
