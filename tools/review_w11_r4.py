"""Record user-confirmed R4 history in a derived journal; no DB/raw/model writes."""
import hashlib,json,sys,zipfile,io
from pathlib import Path
import pandas as pd
sys.path[:0]=['tools','ai']
from build_ai_dataset import build
from smart_green_ai.features import supervised
from smart_green_ai.light_features import augment_minutes,light_supervised
P=Path('datasets/w11-r4');O=P/'reviewed'
def write(name,obj):
 (O/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def run():
 assert not (O/'quality.json').exists()
 O.mkdir(exist_ok=True)
 evidence=dict(date='2026-12-06',source='user conversation',quote='xác nhật các hành động đều đax ghi vào nhật kí hết rồi',context='Response to request to confirm all watering and interventions in W11-R4 are recorded.',scope='Within W11-R4 only; pre-session watering remains unknown.',database_modified=False)
 write('user-confirmation.json',evidence)
 j=json.loads((P/'journal-original.json').read_text());j['history_complete']=True
 j['notes']+='\nDerived review 2026-12-06: user confirms all within-session actions are recorded. Original DB journal unchanged; pre-session watering unknown.'
 write('journal-reviewed.json',j)
 rows=[json.loads(x) for x in (P/'telemetry.jsonl').read_text().splitlines()]
 m,q=build(rows,j,as_of=j['coverage_end']);m=augment_minutes(m,rows)
 prior=pd.read_csv(P/'minutes-conditional.csv')
 pd.testing.assert_frame_equal(pd.read_csv(io.StringIO(m.to_csv(index=False))),prior,check_dtype=False)
 m.to_csv(O/'minutes-reviewed.csv',index=False)
 counts=[]
 for h in [30,60]:
  r,_=supervised(m,h);l,_=light_supervised(m,h);n,_=light_supervised(m,h,exclude_saturated=True)
  assert (r.index-pd.Timedelta(minutes=15)>pd.Timestamp(j['events'][0]['ended_at'])).all()
  assert (r.label_time<pd.Timestamp(j['coverage_end'])).all()
  saved=pd.read_csv(f'artifacts/w11-r4-evaluation-20261206/predictions-{h}.csv')
  assert list(l.index)==list(pd.to_datetime(saved.timestamp,utc=True))
  assert list(l.target)==list(saved.actual)
  counts.append(dict(horizon=h,valid_control=len(r),valid_light=len(l),valid_light_no_saturation=len(n)))
  pd.DataFrame(dict(timestamp=r.index,label_time=r.label_time.to_numpy())).to_csv(O/f'eligible-windows-{h}.csv',index=False)
 q.update(window_counts=counts,derived_history_complete=True,database_journal_changed=False,prior_water_known=False,role='reviewed validation diagnostics; no verified prospective R4 selection freeze',can_trigger_pump=False)
 write('quality.json',q)
 (O/'README.md').write_text('''# W11-R4 — chốt đối soát ngày 06/12/2026

Người thu xác nhận: “xác nhật các hành động đều đax ghi vào nhật kí hết rồi”. Xác nhận áp dụng cho lịch sử trong W11-R4; không suy diễn thời điểm tưới trước phiên.

Bản nhật ký dẫn xuất đặt history_complete=true dựa trên xác nhận này. Nhật ký PostgreSQL và các file gốc không bị sửa; giá trị false trong bản xuất gốc vẫn phản ánh trạng thái đã lưu khi xuất.

## Cửa sổ đã đối soát

| Horizon | Cơ bản | Có ánh sáng | Loại bão hòa ánh sáng |
|---|---:|---:|---:|
'''+''.join(f"| {c['horizon']} phút | {c['valid_control']} | {c['valid_light']} | {c['valid_light_no_saturation']} |\n" for c in counts)+'''
Các cửa sổ này đều nằm sau lần tưới đã ghi; không sử dụng phần trước tưới thiếu lịch sử. Không loại mẫu hay nội suy để cải thiện điểm số.

## Kết quả và quyết định

Đã xây dựng lại phút/cửa sổ bằng nhật ký được xác nhận và kiểm tra trùng khớp dữ liệu đầu vào, timestamp và nhãn của lần đánh giá trước. Vì thế các chỉ số trong artifacts/w11-r4-evaluation-20261206/metrics.csv giữ nguyên, không cần fit hoặc chấm lại.

Không ứng viên W10 nào vượt Persistence về MAE toàn phiên ở cả hai horizon. Xác nhận nhật ký không biến R4 thành kiểm thử độc lập: chưa tìm thấy bản khóa lựa chọn riêng cho R4 trước phiên. Dùng R4 để validation/phân tích sai số và công khai việc đã xem kết quả. Giữ W12 chưa sử dụng, Persistence triển khai và can_trigger_pump=false.

Báo cáo trước đó là kết quả tại thời điểm chưa xác nhận; bản bổ sung này thay thế trạng thái “chờ xác nhận lịch sử”, không sửa lại lịch sử kiểm định.
''')
 manifest={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in O.iterdir() if p.is_file()}
 for p in [P/'journal-original.json',P/'telemetry.jsonl',Path('tools/review_w11_r4.py'),Path('artifacts/w11-r4-evaluation-20261206/metrics.csv')]:manifest[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
 write('manifest.json',manifest)
 zpath=Path('artifacts/w11-r4-evaluation-20261206/w11-r4-reviewed-backup.zip')
 with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
  for p in P.rglob('*'):
   if p.is_file():z.write(p,str(p))
 with zipfile.ZipFile(zpath) as z:assert z.testzip() is None
 for p,digest in manifest.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest
 print(json.dumps(counts));print('PASS: rebuilt minutes, scored timestamps/targets, post-water support, manifest hashes, backup CRC')
if __name__=='__main__':run()
