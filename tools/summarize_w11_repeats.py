"""Comparable W10-candidate diagnostics across reviewed R1–R4; never fit/deploy."""
import json,hashlib,sys
from pathlib import Path
import numpy as np,pandas as pd,joblib
sys.path[:0]=['tools','ai']
from audit_w11 import verify_candidates
from smart_green_ai.light_features import light_supervised
from smart_green_ai.delta_experiment import predict_delta
O=Path('docs/w11-r1-r4-summary-20261206')
SOURCES={'R1':'datasets/w11-r1/minutes-reviewed.csv','R2':'datasets/w11-r2/minutes-reviewed.csv','R3':'datasets/w11-r3/reviewed/minutes-reviewed.csv','R4':'datasets/w11-r4/reviewed/minutes-reviewed.csv'}
def run():
 verify_candidates();allpred=[];metrics=[]
 for session,path in SOURCES.items():
  m=pd.read_csv(path)
  for h in [30,60]:
   r,_=light_supervised(m,h)
   if session=='R2':r=r.loc[r.index>pd.Timestamp('2026-12-02T14:30:06Z')]
   p=pd.DataFrame(dict(timestamp=r.index,label_time=r.label_time.to_numpy(),actual=r.target.to_numpy(),persistence=r.soil_pct.to_numpy(),water_age=r.minutes_since_water.to_numpy()))
   p['session']=session;p['horizon']=h;p['cycle']= 'R2+R3' if session in ['R2','R3'] else session
   p['phase']=pd.cut(p.water_age,[-1,120,360,float('inf')],labels=['0-2h','2-6h','over6h'],right=False)
   for kind in ['ridge','random_forest','hist_gradient_boosting']:
    for variant in ['control','light']:
     b=joblib.load(f'artifacts/w10-ai-20261129/horizon-{h}/{kind}_{variant}.joblib')
     p[kind+'_'+variant]=predict_delta(b['model'],r,b['metadata']['features'])
   allpred.append(p)
 full=pd.concat(allpred,ignore_index=True);full.to_csv(O/'predictions.csv',index=False)
 names=['persistence']+[k+'_'+v for k in ['ridge','random_forest','hist_gradient_boosting'] for v in ['control','light']]
 for (session,h),p in full.groupby(['session','horizon']):
  for phase,g in [('overall',p)]+list(p.groupby('phase',observed=True)):
   base=(g.persistence-g.actual).abs().mean()
   for name in names:
    err=g[name]-g.actual;metrics.append(dict(session=session,horizon=int(h),phase=str(phase),model=name,n=len(g),mae=err.abs().mean(),rmse=np.sqrt((err**2).mean()),bias=err.mean(),skill_pct=100*(1-err.abs().mean()/base)))
 mf=pd.DataFrame(metrics);mf.to_csv(O/'metrics.csv',index=False)
 cyc=[]
 for (cycle,h),g in full.groupby(['cycle','horizon']):
  baseline=(g.persistence-g.actual).abs().mean()
  for name in names:
   e=g[name]-g.actual;cyc.append(dict(cycle=cycle,horizon=int(h),model=name,n=len(g),mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),bias=e.mean(),skill_pct=100*(1-e.abs().mean()/baseline)))
 cf=pd.DataFrame(cyc);cf.to_csv(O/'cycle-metrics.csv',index=False)
 # Reproduction checks against previously published predictions, never redefine labels.
 for session in SOURCES:
  for h in [30,60]:
   path=(f'datasets/w11-{session.lower()}/predictions-{h}-common.csv' if session in ['R1','R2'] else f'artifacts/w11-{session.lower()}-evaluation-'+('20261204' if session=='R3' else '20261206')+f'/predictions-{h}.csv')
   old=pd.read_csv(path);new=full[(full.session==session)&(full.horizon==h)]
   old.index=pd.to_datetime(old.timestamp,utc=True);aligned=old.loc[pd.to_datetime(new.timestamp,utc=True)]
   for col in ['actual','persistence','ridge_light']:
    np.testing.assert_allclose(new[col],aligned[col],rtol=1e-10,atol=1e-10)
 verify_candidates()
 protocol=dict(role='retrospective synthesis of already-inspected validation data',fit_performed=False,comparison='Same W10 artifacts and 1-minute pipeline, post-water only; R2 prewater excluded because belongs to R1 cycle; R3 same watering cycle as R2',W12_used=False,production_changed=False,can_trigger_pump=False,phases='Anchor water age: 0-2h / 2-6h / over6h. Labels may fall in following phase.',raw_modified=False)
 (O/'protocol.json').write_text(json.dumps(protocol,indent=2))
 lines=['# Tổng hợp thực nghiệm W11-R1–R4 — 06/12/2026','','## 1. Kết luận chính','Chưa có bằng chứng mô hình học máy thắng Persistence ổn định qua các chu kỳ. R1 có tín hiệu tốt cho Ridge; R2 bộc lộ sai số giai đoạn sớm; R3 thuận lợi cho HGB trong đoạn khô muộn; R4 không lặp lại lợi thế HGB. Không thay mô hình triển khai.','','## 2. Dữ liệu và tính độc lập','Các nhật ký dẫn xuất đã có xác nhận của người dùng; không đồng nghĩa cờ đối soát PostgreSQL đã được sửa. Dữ liệu gốc không thay đổi. Đơn vị đất là phần trăm tương đối theo soil-2511-979, không phải VWC.','','| Phiên | Mẫu gốc | Cửa sổ hậu tưới 30/60 | Vấn đề chính |','|---|---:|---:|---|','| R1 | 2856 | 1095 / 1065 | Không biết lần tưới trước phiên; chỉ dùng hậu tưới; mốc giây phản ứng không chứng minh giờ tưới chính xác |','| R2 | 2507 | 841 / 781 | Thiếu 230 sequence do mất mạng; loại cửa sổ qua khoảng trống |','| R3 | 1204 | 482 / 422 | 36 mẫu lỗi đất do chạm dây; cách ly và đệm phục hồi; không tưới mới |','| R4 | 2974 | 1436 / 1406 | Không ADC=0/gap lớn; ánh sáng bão hòa 55,08%; thiếu lịch sử trước phiên |',f"\nTổng {2856+2507+1204+2974:,} mẫu gốc; {len(full[full.horizon==30]):,}/{len(full[full.horizon==60]):,} cửa sổ hậu tưới được đánh giá. Đây là cửa sổ chồng lấn, không phải từng thí nghiệm độc lập.",'R2 trước tưới có thêm 274/244 cửa sổ hợp lệ, nhưng thuộc chu kỳ R1 nên không đưa vào bảng so sánh hậu tưới. R3 tiếp tục chu kỳ R2: bốn phiên chỉ đại diện ba chu kỳ có tưới ghi nhận, không coi R3 là chu kỳ thứ tư. Không nội suy qua sự cố.','','## 3. Phương pháp tổng hợp','Chấm cùng 12 artifact W10 đã kiểm tra checksum, không fit lại. Cùng lưới phút, 15 phút lịch sử, toàn đường đến nhãn hợp lệ; tất cả mô hình trên cùng tập cửa sổ từng phiên/horizon. Đã tái lập actual, Persistence và Ridge-light khớp các tệp dự báo đã công bố. Bổ sung điểm RF/HGB cho R2 chỉ là chẩn đoán hồi cứu, không sửa kết luận prospective ban đầu.','','## 4. Kết quả tổng thể theo phiên','MAE/RMSE/Bias: điểm phần trăm; Bias = dự báo − thực tế; cải thiện MAE dương là tốt hơn. Bảng đầy đủ 7 phương án trong metrics.csv.','','| Phiên | Phút | Mô hình | N | MAE | RMSE | Bias | Cải thiện MAE % |','|---|---:|---|---:|---:|---:|---:|---:|']
 for x in mf[(mf.phase=='overall')&mf.model.isin(['persistence','ridge_light','hist_gradient_boosting_light'])].itertuples():lines.append(f'| {x.session} | {x.horizon} | {x.model} | {x.n} | {x.mae:.4f} | {x.rmse:.4f} | {x.bias:.4f} | {x.skill_pct:.2f} |')
 lines+=['','## 5. Tính ổn định từng giai đoạn','Phân pha theo thời điểm đầu dự báo và số phút từ cuối tưới; mục tiêu có thể nằm ở pha kế tiếp. R3 chỉ có pha sau 6 giờ, không chứng minh năng lực ngay sau tưới.','','| Phiên | Phút | Pha | N | Ridge-light cải thiện % | HGB-light cải thiện % |','|---|---:|---|---:|---:|---:|']
 for (s,h,phase),g in mf[mf.phase!='overall'].groupby(['session','horizon','phase']):
  a=g[g.model=='ridge_light'].iloc[0];b=g[g.model=='hist_gradient_boosting_light'].iloc[0];lines.append(f'| {s} | {h} | {phase} | {a.n} | {a.skill_pct:.2f} | {b.skill_pct:.2f} |')
 lines+=['','## 6. Những gì đã thử và giới hạn','- ΔSoil v2 thêm đặc trưng thời gian sau tưới/tương tác; v3 thử cân bằng chu kỳ–pha và target tương đối. Có cải thiện điểm tổng ở R1/R2 nhưng chưa đạt tính ổn định theo pha. Đây là các mô hình khác, có lượt fit bổ sung R1 khi đánh giá R2; không gộp điểm với bảng W10 như cùng một mô hình.','- Pilot dữ liệu công khai dùng lưới 3 phút và lịch sử 60 phút, khác bộ cửa sổ ở đây. Các nhánh public/mixed đều kém Persistence trên lượt pilot đã báo cáo; chưa có lý do ưu tiên trộn thêm dữ liệu ngoài để triển khai.','- Ánh sáng bão hòa, thay đổi điều kiện giữa ngày/đêm, nhiễu tín hiệu và ít chu kỳ là các giới hạn. Chưa chứng minh yếu tố nào là nguyên nhân duy nhất. Không có cờ lỗi không đồng nghĩa cảm biến đúng vật lý.','- Kết quả cùng horizon chồng lấn mạnh; không tính khoảng tin cậy giả định mỗi cửa sổ độc lập. cycle-metrics.csv gộp R2/R3 theo chu kỳ để tránh đếm đôi số chu kỳ.','- R1–R4 đã được xem và dùng để phát triển ý tưởng; không còn là tập kiểm thử độc lập cuối. R2 có đánh giá Ridge theo protocol trước phiên; các so sánh hồi cứu mới không được gắn nhãn prospective. Chưa tìm thấy khóa lựa chọn riêng trước R4.','','## 7. Kế hoạch cải thiện đề xuất, chưa huấn luyện trong bản tổng hợp','1. Ưu tiên dữ liệu nội bộ và đặc trưng ổn định: ΔSoil với xu hướng dài hơn, thời gian sau tưới, nhiệt/RH; ánh sáng là ablation có/không, không diễn giải ADC thành lux.','2. Ghi trước một thí nghiệm giới hạn: Ridge dự báo delta với regularization; so với Persistence và bộ đặc trưng hiện tại. Kiểm tra thêm giới hạn trọng số chu kỳ, không thêm quy tắc chọn mô hình theo pha chỉ vì thấy đoạn đó thắng.','3. Chia forward theo chu kỳ: không chia R2/R3 thành train và validation. Nếu dùng R1–R4 để fit/chọn, công khai vai trò development và purge các cửa sổ có lịch sử/nhãn xuyên ranh giới. Không dùng W12 để chọn tham số.','4. Đánh giá MAE, RMSE, Bias toàn chu kỳ và từng pha. Mục tiêu đề xuất giữ như trước: MAE cải thiện ít nhất 10%, RMSE không kém, từng pha đủ mẫu không kém quá 5%; đây là tiêu chí cần khóa trước kiểm thử, không phải lời hứa sẽ đạt.','5. Chỉ sau khi có ứng viên ổn định mới khóa artifact, checksum, đặc trưng và tiền xử lý; sau đó thu W12 độc lập. Nếu chưa đạt thì giữ Persistence và báo cáo kết quả âm, không thu liên tục chỉ để tìm phiên thắng.','','## 8. Việc người dùng cần làm','Chưa cần thu phiên mới hoặc thay firmware. Giữ cấu hình cảm biến ổn định. Nhật ký R4 đã được xác nhận đầy đủ; bản tổng hợp không yêu cầu xác nhận lại. Phần tiếp theo có thể làm bằng dữ liệu hiện có là thí nghiệm cải thiện giới hạn đã mô tả; chưa được thực hiện trong lượt tổng hợp này.','','## 9. An toàn và tái lập','Không sửa firmware/backend, mô hình production, cấu hình bơm hay dữ liệu gốc. Persistence tiếp tục là mô hình triển khai theo trạng thái đã ghi; lượt tổng hợp offline không kiểm tra tiến trình live. can_trigger_pump=false; không thay SG_AI_COMMANDS_ENABLED. W12 chưa dùng.','Chạy tools/summarize_w11_repeats.py để tái lập. Đầu vào và mã được lưu checksum trong manifest.json; predictions.csv, metrics.csv, cycle-metrics.csv và protocol.json là kết quả dẫn xuất.','']
 (O/'README.md').write_text('\n'.join(lines))
 files=[Path(p) for p in SOURCES.values()]+list(O.glob('*.csv'))+[O/'README.md',O/'protocol.json',Path('tools/summarize_w11_repeats.py')]
 (O/'manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
 print(mf[(mf.phase=='overall')&(mf.model=='ridge_light')].to_string(index=False));print('PASS: old prediction reproduction; W10 checksums before/after; no fit')
if __name__=='__main__':run()
