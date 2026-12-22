"""Retrospective causal gating of frozen forecasts. No live state or model fitting."""
import json
import math
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean
import study_shrinkage_20261222 as base

OUT = Path('artifacts/causal-gate-20261222')
DOC = Path('docs/causal-gate-20261222')
SOURCES = {
    'R1': ['datasets/w11-r1/minutes-reviewed.csv'],
    'R2_R3': ['datasets/w11-r2/minutes-reviewed.csv', 'datasets/w11-r3/reviewed/minutes-reviewed.csv'],
    'R4': ['datasets/w11-r4/reviewed/minutes-reviewed.csv'],
    'R6': ['artifacts/w11-r6-interim-20261221/minutes-conditional.csv'],
}
RULES = [dict(name='never', mode='never'), dict(name='always', mode='always')]
for history in [15, 60]:
    for drop in [.1, .3]:
        for efficiency in [.25, .5]:
            RULES.append(dict(name=f'h{history}_drop{drop}_eff{efficiency}', mode='trend',
                              history=history, drop=drop, efficiency=efficiency))


def timestamp(value):
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('Timezone required')
    return result


def load_minutes(paths):
    result = {}
    for path in paths:
        for row in base.read_csv(path):
            t = timestamp(row['timestamp'])
            assert t not in result, 'Overlapping session timestamps'
            result[t] = dict(row, source=path)
    return result


def past_signal(minutes, time, history):
    """At the existing closed-minute forecast origin, read only [t-history,t]."""
    values=[]; identities=set(); events=set()
    for offset in range(history, -1, -1):
        row = minutes.get(time-timedelta(minutes=offset))
        if row is None or row.get('excluded_reason'):
            return None
        try:
            soil=float(row['soil_pct']); event=float(row['water_event_count'])
        except (ValueError, TypeError, KeyError):
            return None
        if not math.isfinite(soil) or not 0 <= soil <= 100 or not math.isfinite(event):
            return None
        identities.add(tuple(row.get(k) for k in ['source','device_id','calibration_id','data_origin']))
        events.add(event); values.append(soil)
    if len(identities)!=1 or len(events)!=1:
        return None
    drop=values[0]-values[-1]
    variation=sum(abs(b-a) for a,b in zip(values,values[1:]))
    return dict(drop=drop, variation=variation, efficiency=drop/variation if variation else 0.)


def enabled(rule, signals, correction):
    if rule['mode']=='never':
        return False
    if rule['mode']=='always':
        return True
    signal=signals.get(rule['history'])
    return bool(signal is not None and correction<0 and signal['drop']>=rule['drop']
                and signal['efficiency']>=rule['efficiency'])


def attach(rows, minutes):
    enriched=[]
    for row in rows:
        t=timestamp(row['timestamp'])
        assert abs(float(minutes[t]['soil_pct'])-row['persistence'])<1e-8
        enriched.append(dict(row, signals={h:past_signal(minutes,t,h) for h in [15,60]}))
    return enriched


def evaluate(rows, alpha, rule):
    predictions=[]; active=[]
    for r in rows:
        on=alpha>0 and enabled(rule,r['signals'],r['prediction']-r['persistence'])
        active.append(on)
        predictions.append(base.blend(r['persistence'],r['prediction'],alpha if on else 0.))
    errors=[p-r['actual'] for r,p in zip(rows,predictions)]
    baseline=mean(abs(r['persistence']-r['actual']) for r in rows)
    mae=mean(abs(e) for e in errors)
    return dict(n=len(rows),mae=mae,rmse=math.sqrt(mean(e*e for e in errors)),bias=mean(errors),
                baseline_mae=baseline,skill_pct=100*(1-mae/baseline) if baseline else None,
                active_n=sum(active),active_fraction=mean(active)), predictions, active


def select_rule(data, prior, alpha):
    if not prior:
        raise ValueError('Earlier calibration folds required')
    ranked=[]
    for rule in RULES:
        scores=[evaluate(data[fold],alpha,rule)[0] for fold in prior]
        if any(s['baseline_mae']==0 for s in scores):
            raise ValueError('Zero baseline cannot normalize calibration loss')
        ranked.append(dict(rule=rule,macro_relative_mae=mean(s['mae']/s['baseline_mae'] for s in scores),
                           macro_active_fraction=mean(s['active_fraction'] for s in scores)))
    ranked.sort(key=lambda r:(r['macro_relative_mae'],r['macro_active_fraction'],r['rule']['name']))
    return ranked[0],ranked


def run():
    assert not OUT.exists(), 'Do not overwrite an existing experiment'
    for manifest in [base.OUT/'completion-manifest.json',base.R6/'manifest-20261222.json']:
        for path,digest in json.loads(manifest.read_text()).items():
            assert base.digest(path)==digest,path
    paths={Path(p) for group in SOURCES.values() for p in group}
    paths.update(base.OLD.glob('predictions-*.csv'));paths.update(base.R6.glob('predictions-*.csv'))
    paths.update([Path(__file__),Path(base.__file__),base.OUT/'completion-manifest.json'])
    hashes={str(p):base.digest(p) for p in sorted(paths)}
    OUT.mkdir();DOC.mkdir(exist_ok=True)
    protocol=dict(status='retrospective development; historical and R6 outcomes previously inspected',
        feature_time='Same closed-minute origin as saved forecasts; t-15..t or t-60..t only.',
        rules=RULES,drop_unit='soil sensor percentage points',efficiency='net decline / sum absolute consecutive changes',
        behavior='Trend gate requires downward model correction, sufficient decline and efficiency. Invalid history falls back to Persistence.',
        base_selection='Reuse previous fixed alpha/config grid; select on earlier folds only. Then select among ten gates on the same earlier folds.',
        objective='Equal cycle mean relative MAE; ties prefer lower activation, then rule name.',
        splits={'R2_R3':['R1'],'R4':['R1','R2_R3'],'R6':['R1','R2_R3','R4']},
        cohort='Same common timestamp cohort as shrinkage study; gate-off rows remain in overall metrics.',
        limitations=['Sequential selection is not nested blind validation; historical hyperparameters were developed previously.',
                     'Few cycle groups and overlapping windows; no statistical significance claim.',
                     'R6 uses R4-fold frozen models, without refitting on R4.',
                     'No adaptive grid changes after seeing these results.'],
        base_model_fits=0,database_access=False,W12_access=False,session_closed=False,
        production_changed=False,can_trigger_pump=False,source_hashes=hashes)
    base.write_json(OUT/'protocol.json',protocol);lock=base.digest(OUT/'protocol.json')
    minutes={fold:load_minutes(paths) for fold,paths in SOURCES.items()}
    metrics=[];choices=[];ranks=[];records=[];signals=[]
    for horizon in [30,60]:
        data={fold:base.load_fold(fold,horizon) for fold in base.FOLDS}
        for target in base.FOLDS[1:]:
            prior=base.FOLDS[:base.FOLDS.index(target)]
            choice,_=base.select(data,prior)
            config=(choice['history'],choice['variant'],choice['kind']);alpha=choice['alpha']
            enriched={f:attach(data[f][config],minutes[f]) for f in prior+[target]}
            assert max(timestamp(r['label_time']) for f in prior for r in enriched[f]) < min(timestamp(r['timestamp']) for r in enriched[target])-timedelta(minutes=60)
            selected,ranked=select_rule(enriched,prior,alpha)
            rule=selected['rule']
            choices.append(dict(horizon=horizon,target=target,prior=prior,base=choice,gate=selected))
            ranks.extend(dict(horizon=horizon,target=target,rule=r['rule']['name'],macro_relative_mae=r['macro_relative_mae'],macro_active_fraction=r['macro_active_fraction']) for r in ranked)
            for scenario in (['db093044','early0900','late1000'] if target=='R6' else ['historical']):
                rows=attach(base.load_fold(target,horizon,scenario)[config],minutes[target]) if target=='R6' else enriched[target]
                for model,model_rule in [('persistence',RULES[0]),('fixed_blend',RULES[1]),('selected_gate',rule)]:
                    result,predicted,active=evaluate(rows,alpha,model_rule)
                    metrics.append(dict(horizon=horizon,target=target,scenario=scenario,group='overall',model=model,**result))
                    for phase in sorted({r['phase'] for r in rows}):
                        subset=[r for r in rows if r['phase']==phase]
                        metrics.append(dict(horizon=horizon,target=target,scenario=scenario,group='phase:'+phase,model=model,**evaluate(subset,alpha,model_rule)[0]))
                    if model=='selected_gate':
                        for flag in [False,True]:
                            subset=[r for r,on in zip(rows,active) if on==flag]
                            if subset:
                                metrics.append(dict(horizon=horizon,target=target,scenario=scenario,group='gate_on' if flag else 'gate_off',model=model,**evaluate(subset,alpha,rule)[0]))
                        records.extend(dict(horizon=horizon,target=target,scenario=scenario,timestamp=r['timestamp'],label_time=r['label_time'],actual=r['actual'],persistence=r['persistence'],base_prediction=r['prediction'],alpha=alpha,gate=rule['name'],active=on,prediction=p) for r,p,on in zip(rows,predicted,active))
                if scenario in ['db093044','historical']:
                    for r in rows:
                        for h,s in r['signals'].items():
                            signals.append(dict(horizon=horizon,target=target,timestamp=r['timestamp'],history=h,valid=s is not None,drop=s['drop'] if s else None,variation=s['variation'] if s else None,efficiency=s['efficiency'] if s else None))
    for name,values in [('metrics',metrics),('calibration-rankings',ranks),('predictions',records),('causal-signals',signals)]:
        base.write_csv(OUT/f'{name}.csv',values)
    base.write_json(OUT/'selected.json',choices)
    assert base.digest(OUT/'protocol.json')==lock
    assert all(base.digest(p)==h for p,h in hashes.items())
    base.write_json(OUT/'completion.json',dict(source_integrity_verified=True,base_model_fits=0,
        rules_per_target_horizon=len(RULES),production_changed=False,session_closed=False,independent_validation=False))
    report(choices,metrics)
    base.write_json(OUT/'manifest.json',{str(p):base.digest(p) for p in list(OUT.iterdir())+[DOC/'README.md'] if p.is_file()})
    for r in metrics:
        if r['group']=='overall' and r['scenario'] in ['historical','db093044']:
            print(json.dumps(r))


def report(choices,metrics):
    lines=['# Bộ chọn AI theo lịch sử quá khứ — 22/12/2026','',
        'Nghiên cứu ngoại tuyến trên các phiên đã xem. R6 chỉ đến 22:34:58 ngày 21/12 (UTC+7); không lấy dữ liệu live, không đóng phiên, không dùng W12.','',
        '## Bộ chọn','',
        'Dùng cửa sổ 15 hoặc 60 phút đã đóng. Mức giảm = giá trị đầu − giá trị cuối; tổng dao động = tổng trị tuyệt đối thay đổi giữa các phút; độ nhất quán = mức giảm / tổng dao động. Khi mức giảm đạt 0,1 hoặc 0,3 điểm % và độ nhất quán đạt 0,25 hoặc 0,5, cho phép điều chỉnh AI hướng giảm. Nếu không, giữ nguyên giá trị hiện tại. Lịch sử thiếu, vượt biên phiên/hiệu chuẩn hoặc qua tưới quay về Persistence.','',
        'Có tám bộ ngưỡng, cộng hai đối chứng luôn bật/luôn tắt. Không dùng nhãn tương lai để bật AI. Bản tính dùng thời điểm phút đã đóng tương ứng các dự báo trước; không giả định giá trị của phút đang thu đã biết.','',
        '## Chọn bằng phiên trước','',
        'Đầu tiên chọn cấu hình và α theo lưới cũ, sau đó chọn gate bằng MAE tương đối trung bình đều theo nhóm chu kỳ. Chỉ dùng R1 để chọn cho R2/R3; R1 + R2/R3 để chọn cho R4; thêm R4 để chọn cho R6. Tất cả hàng gate tắt vẫn được tính trong kết quả toàn phiên.','',
        '| Phút | Phiên chấm | Cấu hình / lịch sử | α | Gate |','|---:|---|---|---:|---|']
    for c in choices:
        b=c['base'];lines.append(f"| {c['horizon']} | {c['target']} | {b['kind']}/{b['variant']}/{b['history']} | {b['alpha']} | {c['gate']['rule']['name']} |")
    lines+=['','## Kết quả toàn phiên','','Đơn vị sai số là điểm % trên thang cảm biến; skill dương tốt hơn Persistence. Fixed blend là cùng cấu hình/α nhưng không có bộ chọn.','',
        '| Phút | Phiên | Phương án | MAE | RMSE | Bias | Skill % | Tỷ lệ bật AI |','|---:|---|---|---:|---:|---:|---:|---:|']
    for r in metrics:
        if r['group']=='overall' and r['scenario'] in ['historical','db093044']:
            lines.append(f"| {r['horizon']} | {r['target']} | {r['model']} | {r['mae']:.4f} | {r['rmse']:.4f} | {r['bias']:+.4f} | {r['skill_pct']:+.2f} | {100*r['active_fraction']:.2f}% |")
    lines+=['','## Giới hạn','','Đây là chọn tham số hồi cứu trên số ít chu kỳ, không phải kiểm thử mù hoặc xác nhận gate triển khai. Các mô hình gốc và hướng thử đã chịu ảnh hưởng từ kết quả nghiên cứu trước. Không báo ý nghĩa thống kê từ các cửa sổ phút chồng lấn. Nếu gate luôn tắt hoặc α=0, không được coi kết quả bằng baseline là đóng góp AI.','',
        'Ba mốc giờ tưới R6 được chấm với cùng lựa chọn từ các phiên trước. Bảng theo pha và theo bật/tắt gate nằm trong metrics.csv; không lựa riêng nhóm thắng để kết luận toàn bộ. Giữ nguyên tiêu chí phát triển trước đây và Persistence trên hệ thống đang chạy.','',
        '## Tái lập','','Chạy `.venv-ai/bin/python tools/study_causal_gate_20261222.py` khi thư mục đầu ra chưa tồn tại. Có thể import rồi đổi OUT/DOC sang thư mục tạm để tái lập. Protocol lưu trước tính điểm; source hashes kiểm tra nguyên vẹn; không fit thêm mô hình gốc.','',
        'Artifacts: `artifacts/causal-gate-20261222/`; kiểm thử: `tools/tests/test_causal_gate.py`.']
    (DOC/'README.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    run()
