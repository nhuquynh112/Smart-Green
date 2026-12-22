"""Score preselected policies on an updated R6 snapshot; never recalibrate."""
import json,sys
from pathlib import Path
from datetime import datetime,timedelta
import study_shrinkage_20261222 as base
import study_causal_gate_20261222 as gate
from statistics import mean

OLD=Path('artifacts/w11-r6-interim-20261221')
NEW=Path('artifacts/w11-r6-update-20261221T180926Z')
DOC=Path('docs/w11-r6-update-20261222')

def run():
    assert not (NEW/'frozen-policy-metrics.csv').exists()
    old=json.loads((OLD/'database-snapshot.json').read_text());new=json.loads((NEW/'database-snapshot.json').read_text())
    assert new['telemetry'][:len(old['telemetry'])]==old['telemetry']
    choices=[x for x in json.loads(Path('artifacts/causal-gate-20261222/selected.json').read_text()) if x['target']=='R6']
    assert len(choices)==2
    sources=[Path('artifacts/causal-gate-20261222/selected.json'),OLD/'database-snapshot.json',NEW/'database-snapshot.json',Path(__file__),Path(base.__file__),Path(gate.__file__)]
    hashes={str(p):base.digest(p) for p in sources}
    base.write_json(NEW/'update-protocol.json',dict(fit=False,reselect=False,frozen_choices=choices,source_hashes=hashes,
       subsets={'all':'All eligible common-history timestamps at new cutoff',
                'newly_available':'Forecast timestamps absent from old eligible cohort, including labels maturing after old cutoff',
                'new_origins':'Forecast timestamp at or after old cutoff rounded up to minute; includes only observed labels before new cutoff'},
       user_reconciliation='Additional interval pending; metric interpretation conditional on no unlogged intervention.',
       independent_test=False,W12_access=False,session_closed=False,production_changed=False))
    old_cut=gate.timestamp(old['analysis_end']);threshold=old_cut.replace(second=0,microsecond=0)+timedelta(minutes=1)
    minutes=gate.load_minutes([str(NEW/'minutes-conditional.csv')]);scores=[];predictions=[];checks=[]
    for c in choices:
        h=c['horizon'];b=c['base'];config=(b['history'],b['variant'],b['kind']);rule=c['gate']['rule'];alpha=b['alpha']
        base.R6=OLD;previous=base.load_fold('R6',h)
        previous_times={r['timestamp'] for r in previous[config]}
        for scenario in ['db093044','early0900','late1000']:
            base.R6=NEW;data=base.load_fold('R6',h,scenario)
            rows=gate.attach(data[config],minutes)
            if scenario=='db093044':
                prior={r['timestamp']:r for r in previous[config]}
                for r in rows:
                    if r['timestamp'] in prior:
                        assert all(r[k]==prior[r['timestamp']][k] for k in ['actual','persistence','prediction','label_time'])
                checks.append(dict(horizon=h,old_rows=len(prior),new_rows=len(rows),old_forecasts_unchanged=True))
            groups={'all':rows,'newly_available':[r for r in rows if r['timestamp'] not in previous_times],
                    'new_origins':[r for r in rows if gate.timestamp(r['timestamp'])>=threshold]}
            for group,subset in groups.items():
                if not subset:continue
                for name,rul in [('persistence',gate.RULES[0]),('fixed_blend',gate.RULES[1]),('frozen_gate',rule)]:
                    stats,values,on=gate.evaluate(subset,alpha,rul)
                    scores.append(dict(horizon=h,scenario=scenario,group=group,model=name,**stats))
                # Report all original frozen models on exactly the same subset, without ranking/selecting.
                timestamps={r['timestamp'] for r in subset}
                for cfg,items in data.items():
                    values=[r for r in items if r['timestamp'] in timestamps]
                    stats=base.metrics(values,1)
                    scores.append(dict(horizon=h,scenario=scenario,group=group,
                        model=f'{cfg[2]}_{cfg[1]}_h{cfg[0]}',**stats,active_n=len(values),active_fraction=1))
            stats,values,on=gate.evaluate(rows,alpha,rule)
            predictions.extend(dict(horizon=h,scenario=scenario,timestamp=r['timestamp'],label_time=r['label_time'],
                actual=r['actual'],persistence=r['persistence'],prediction=p,active=a) for r,p,a in zip(rows,values,on))
    base.write_csv(NEW/'frozen-policy-metrics.csv',scores);base.write_csv(NEW/'frozen-policy-predictions.csv',predictions)
    raw=new['telemetry'][len(old['telemetry']):]
    base.write_json(NEW/'update-verification.json',dict(old_raw_prefix_unchanged=True,old_raw_rows=len(old['telemetry']),
        added_raw_rows=len(raw),cohorts=checks,source_hashes_unchanged=all(base.digest(p)==h for p,h in hashes.items()),
        added_ranges={k:dict(min=min(r[k] for r in raw),max=max(r[k] for r in raw)) for k in ['soil_pct','soil_raw','temperature_c','humidity_pct']},
        new_boots=sorted(set(r['boot_id'] for r in raw)),no_parameter_selection=True))
    assert all(base.digest(p)==h for p,h in hashes.items())
    DOC.mkdir(exist_ok=True)
    quality=json.loads((NEW/'quality.json').read_text())
    lines=['# R6 — cập nhật bản chụp 01:09 ngày 22/12/2026','',
      'Cutoff chính xác: 01:09:26 ngày 22/12/2026 UTC+7. Phiên vẫn mở trong DB. Bản trước đến 22:34:58 ngày 21/12; toàn bộ 3.152 mẫu cũ khớp nguyên vẹn, bổ sung 309 mẫu, tổng 3.461 mẫu. Chỉ chụp bằng giao dịch đọc; không đóng phiên hoặc sửa DB.','',
      '## Phương pháp','',
      'Giữ nguyên 16 mô hình gốc và hai cấu hình/α/gate đã chọn trước lần chụp mới. Không huấn luyện, không chọn lại tham số hoặc gate. Đây là đánh giá phát triển lặp lại trong cùng phiên, không phải kiểm thử mù độc lập. W12 không được sử dụng.','',
      'Đánh giá toàn bộ cửa sổ đủ lịch sử chung; newly_available gồm các cửa sổ mới đủ nhãn, có thể bắt đầu trước cutoff cũ. new_origins chỉ gồm dự báo từ 22:35 ngày 21/12 trở đi, có đủ nhãn quan sát trước cutoff mới. Không chấm tương lai chưa thu được.','',
      '## Chất lượng','',
      f"Nhịp mẫu {quality['interval_min']:.0f}–{quality['interval_max']:.0f} giây; thiếu sequence {quality['sequence_missing']}; ADC=0 {quality['adc_zero']}; soil invalid {quality['invalid_soil']}; boot IDs {len(quality['boots'])}; bước đất lớn nhất {quality['soil_step_max']:.4f} điểm %. Không có sự kiện bơm hoặc lệnh trong snapshot. Các chỉ số chi tiết lưu ở quality.json.",'',
      'Nhật ký DB vẫn history_complete=false. Xác nhận trước chỉ đến cutoff cũ; phần bổ sung đang chờ đối soát tưới/tác động/sự cố. Điểm dưới đây có điều kiện rằng không có can thiệp chưa ghi nhận. Không suy ra không tưới tay chỉ từ bảng sự kiện bơm trống.','',
      '## Điểm các phương án đã chốt','',
      'MAE tính bằng điểm % cảm biến. Gate đã chọn là always nên trùng fixed blend. Kịch bản tham chiếu giờ tưới 09:30:44; ba mốc 09–10h nằm trong CSV.','',
      '| Phút | Phạm vi | N | Phương án | MAE | RMSE | Bias | Skill % |','|---:|---|---:|---|---:|---:|---:|---:|']
    for r in scores:
        if r['scenario']=='db093044' and r['model'] in ['persistence','fixed_blend']:
            lines.append(f"| {r['horizon']} | {r['group']} | {r['n']} | {r['model']} | {r['mae']:.4f} | {r['rmse']:.4f} | {r['bias']:+.4f} | {r['skill_pct']:+.2f} |")
            print(json.dumps(r))
    lines+=['','## Kiểm chứng và phạm vi kết luận','',
      'Các dự báo cũ và nhãn cũ của cấu hình được chọn khớp nguyên vẹn trong phần chồng lấn. SHA256 kiểm tra snapshot, lựa chọn cố định và mã; không có bước fit/select. Các cửa sổ phút chồng lấn không phải các chu kỳ độc lập.','',
      'Tệp nguồn và kết quả: `'+str(NEW)+'`. Mã đánh giá mô hình gốc giữ nguyên: `tools/evaluate_r6_interim_20261221.py`; báo cáo cập nhật: `tools/report_r6_update_20261222.py`. Đọc cùng phụ lục đối soát nếu có.']
    (DOC/'README.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':run()
