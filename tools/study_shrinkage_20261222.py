"""Bounded retrospective shrinkage study using saved out-of-fold predictions only.
No database access, fitting of base models, W12 access, or production mutation.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

OLD = Path('artifacts/history-vpd-20261221')
R6 = Path('artifacts/w11-r6-interim-20261221')
OUT = Path('artifacts/shrinkage-20261222')
DOC = Path('docs/shrinkage-20261222')
FOLDS = ['R1', 'R2_R3', 'R4', 'R6']
ALPHAS = [0., .1, .25, .5, .75, 1.]
CONFIGS = [(history, variant, kind) for history in [15, 60]
           for variant in ['control', 'vpd'] for kind in ['ridge', 'hgb']]


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read_csv(p):
    with Path(p).open() as handle:
        return list(csv.DictReader(handle))


def write_json(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def write_csv(p, rows):
    with p.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def blend(current, prediction, alpha):
    if not 0 <= alpha <= 1:
        raise ValueError('alpha outside [0, 1]')
    return current + alpha * (prediction - current)


def metrics(rows, alpha):
    if not rows:
        raise ValueError('empty evaluation')
    errors = [blend(r['persistence'], r['prediction'], alpha) - r['actual'] for r in rows]
    baseline = mean(abs(r['persistence'] - r['actual']) for r in rows)
    mae = mean(abs(e) for e in errors)
    return dict(n=len(rows), mae=mae, rmse=math.sqrt(mean(e*e for e in errors)),
                bias=mean(errors), baseline_mae=baseline,
                skill_pct=100*(1-mae/baseline) if baseline else None)


def load_fold(fold, horizon, scenario='db093044'):
    data = {}
    for history, variant, kind in CONFIGS:
        if fold == 'R6':
            path = R6 / f'predictions-{scenario}-{history}-{horizon}.csv'
            column = f'{kind}_{variant}'
        else:
            path = OLD / f'predictions-{variant}-{history}-{horizon}-{fold}.csv'
            column = kind
        raw = read_csv(path)
        assert len({r['timestamp'] for r in raw}) == len(raw)
        data[(history, variant, kind)] = {
            r['timestamp']: dict(timestamp=r['timestamp'], label_time=r['label_time'],
                                actual=float(r['actual']), persistence=float(r['persistence']),
                                prediction=float(r[column]),
                                phase=r.get('phase', 'over6h')) for r in raw}
    common = sorted(set.intersection(*(set(v) for v in data.values())))
    assert common
    result = {config: [values[t] for t in common] for config, values in data.items()}
    reference = result[CONFIGS[0]]
    for values in result.values():
        assert [(r['actual'], r['persistence'], r['label_time']) for r in values] == [
            (r['actual'], r['persistence'], r['label_time']) for r in reference]
    return result


def select(data, prior_folds):
    """Equal weight per prior cycle group; deterministic ties prefer smaller alpha."""
    if not prior_folds:
        raise ValueError('Need at least one earlier calibration fold')
    ranked = []
    for config in CONFIGS:
        for alpha in ALPHAS:
            scores = [metrics(data[fold][config], alpha) for fold in prior_folds]
            # Zero baseline cannot support normalized calibration and must be explicit.
            if any(s['baseline_mae'] == 0 for s in scores):
                raise ValueError('zero baseline MAE in calibration fold')
            loss = mean(s['mae']/s['baseline_mae'] for s in scores)
            ranked.append(dict(history=config[0], variant=config[1], kind=config[2],
                               alpha=alpha, macro_relative_mae=loss))
    ranked.sort(key=lambda r: (r['macro_relative_mae'], r['alpha'], r['history'], r['variant'], r['kind']))
    return ranked[0], ranked


def quantile(values, fraction):
    values = sorted(values)
    index = (len(values)-1)*fraction
    lower = int(index)
    upper = min(lower+1, len(values)-1)
    return values[lower] + (values[upper]-values[lower])*(index-lower)


def run():
    assert not OUT.exists(), 'Use a new study directory; preserve prior results'
    paths = set(OLD.glob('predictions-*.csv')) | set(R6.glob('predictions-*.csv'))
    old_protocol = json.loads((OLD/'protocol.json').read_text())
    training_paths = [Path(p) for p in old_protocol['input_sha256'] if p.endswith('.csv') and 'predictions-' not in p]
    paths.update(training_paths)
    paths.update([R6/'minutes-conditional.csv', R6/'user-confirmation-20261222.json',
                  OLD/'protocol.json', OLD/'splits.json', Path(__file__)])
    # Verify prior frozen inputs before deriving a new result.
    for p, h in json.loads((R6/'protocol.json').read_text())['source_hashes'].items():
        assert digest(p) == h, p
    for p, h in old_protocol['input_sha256'].items():
        assert digest(p) == h, p
    hashes = {str(p): digest(p) for p in sorted(paths)}
    OUT.mkdir(); DOC.mkdir(exist_ok=True)
    protocol = dict(status='retrospective development; R6 already inspected',
        prediction='persistence + alpha * (saved clipped model prediction - persistence)',
        clipping='Reuse previously clipped [0,100] predictions; convex blending stays in bounds.',
        alphas=ALPHAS, configs=CONFIGS, horizons=[30,60],
        selection='Minimize equal-cycle mean relative MAE on earlier folds only; ties prefer smaller alpha.',
        folds={'R2_R3':['R1'], 'R4':['R1','R2_R3'], 'R6':['R1','R2_R3','R4']},
        cohort='Common timestamp intersection across all eight configurations within each fold/horizon.',
        caveats=['Base hyperparameters and this study motivated by prior development results; not blind validation.',
                 'R2 and R3 share a cycle and are evaluated together.',
                 'Historical folds use expanding-training base models; R6 reuses R4-fold models, without refitting on R4.',
                 'Overlapping minute windows are not independent cycles; no significance claim.',
                 'Future-change strata are diagnostic only and never selection or inference features.'],
        diagnostic_small_change_pp=.2,
        gate='Original development gate unchanged; this study does not certify it. No promotion without independent evaluation.',
        base_model_fits=0, production_changed=False, database_access=False, W12_access=False,
        session_closed=False, can_trigger_pump=False, source_hashes=hashes)
    write_json(OUT/'protocol.json', protocol)
    protocol_hash = digest(OUT/'protocol.json')
    all_metrics=[]; selected=[]; rankings=[]; predictions=[]; diagnostics=[]
    for horizon in [30,60]:
        data={fold:load_fold(fold,horizon) for fold in FOLDS}
        for target in FOLDS[1:]:
            prior=FOLDS[:FOLDS.index(target)]
            choice, rank=select(data,prior)
            config=(choice['history'],choice['variant'],choice['kind'])
            test=data[target][config]
            # Label/history separation uses explicit UTC timestamps in these artifacts.
            from datetime import datetime, timedelta
            parse=lambda value: datetime.fromisoformat(value.replace('Z','+00:00'))
            assert max(parse(r['label_time']) for fold in prior for r in data[fold][config]) < min(parse(r['timestamp']) for r in test)-timedelta(minutes=60)
            selected.append(dict(horizon=horizon,target=target,prior_folds=prior,**choice))
            rankings.extend(dict(horizon=horizon,target=target,**r) for r in rank)
            for scenario in (['db093044','early0900','late1000'] if target=='R6' else ['historical']):
                rows=load_fold(target,horizon,scenario)[config] if target=='R6' else test
                groups=[('overall',rows)]
                groups += [('phase:'+phase,[r for r in rows if r['phase']==phase]) for phase in sorted({r['phase'] for r in rows})]
                groups += [('future_change_le0.2',[r for r in rows if abs(r['actual']-r['persistence'])<=.2]),
                           ('future_change_gt0.2',[r for r in rows if abs(r['actual']-r['persistence'])>.2])]
                for group, subset in groups:
                    if not subset: continue
                    for name, alpha in [('persistence',0.),('unshrunk',1.),('selected_blend',choice['alpha'])]:
                        all_metrics.append(dict(horizon=horizon,target=target,scenario=scenario,group=group,
                                                model=name,alpha=alpha,**metrics(subset,alpha)))
                predictions.extend(dict(horizon=horizon,target=target,scenario=scenario,**r,
                                        alpha=choice['alpha'],blended=blend(r['persistence'],r['prediction'],choice['alpha'])) for r in rows)
        for fold in FOLDS:
            for config, rows in data[fold].items():
                change=[r['actual']-r['persistence'] for r in rows]
                correction=[r['prediction']-r['persistence'] for r in rows]
                diagnostics.append(dict(horizon=horizon,fold=fold,history=config[0],variant=config[1],kind=config[2],n=len(rows),
                    actual_delta_mean=mean(change),actual_abs_delta_mean=mean(abs(x) for x in change),
                    predicted_delta_mean=mean(correction),predicted_abs_delta_mean=mean(abs(x) for x in correction),
                    observed_small_change_fraction=mean(abs(x)<=.2 for x in change)))
    write_json(OUT/'selected.json',selected)
    for name,values in [('metrics',all_metrics),('calibration-rankings',rankings),('predictions',predictions),('delta-diagnostics',diagnostics)]:
        write_csv(OUT/f'{name}.csv',values)
    # Distribution comparison uses only sources used to train the R4-fold models, excluding R4.
    training=[r for p in training_paths if 'w11-r4' not in str(p) for r in read_csv(p)]
    r6=read_csv(R6/'minutes-conditional.csv'); distribution=[]
    for field in ['soil_pct','temperature_c','humidity_pct','minutes_since_water']:
        a=[float(r[field]) for r in training if r.get(field) and math.isfinite(float(r[field]))]
        b=[float(r[field]) for r in r6 if r.get(field) and math.isfinite(float(r[field]))]
        low,high=quantile(a,.05),quantile(a,.95)
        distribution.append(dict(feature=field,train_n=len(a),r6_n=len(b),train_min=min(a),train_p05=low,
            train_median=quantile(a,.5),train_p95=high,train_max=max(a),r6_min=min(b),r6_median=quantile(b,.5),r6_max=max(b),
            r6_fraction_outside_train_p05_p95=mean(x<low or x>high for x in b)))
    write_csv(OUT/'distribution-diagnostics.csv',distribution)
    assert all(digest(p)==h for p,h in hashes.items())
    assert digest(OUT/'protocol.json')==protocol_hash
    write_json(OUT/'completion.json',dict(base_model_fits=0,calibration_candidates_per_horizon_target=48,
        source_integrity_verified=True,production_changed=False,session_closed=False,independent_validation=False))
    report(selected,all_metrics,diagnostics,distribution)
    files=list(OUT.iterdir())+[DOC/'README.md',Path(__file__)]
    write_json(OUT/'manifest.json',{str(p):digest(p) for p in files if p.is_file()})
    for row in all_metrics:
        if row['group']=='overall' and row['scenario'] in ['historical','db093044']:
            print(json.dumps(row,ensure_ascii=False))


def report(selected, rows, diagnostics, distribution):
    lines=['# Thử nghiệm giảm mức điều chỉnh AI — 22/12/2026','',
        'Nghiên cứu ngoại tuyến trên dự báo đã lưu. R6 dùng bản chụp đến 22:34:58 ngày 21/12 (UTC+7), vẫn đang thu theo xác nhận người dùng. Không đọc DB, không đóng phiên, không thay mô hình triển khai và không dùng W12.','',
        '## Thiết kế','',
        'Dự báo kết hợp = Persistence + α × (dự báo mô hình đã chặn trong [0,100] − Persistence). Thử α = 0; 0,1; 0,25; 0,5; 0,75; 1 cho tám cấu hình Ridge/HGB × control/VPD × lịch sử 15/60 phút. α=0 chính là Persistence, không được coi là đóng góp AI.','',
        'Chọn cấu hình và α bằng trung bình MAE tương đối so với Persistence, mỗi nhóm chu kỳ có trọng số bằng nhau. R1 dùng chọn cho R2/R3; R1 và R2/R3 chọn cho R4; cả ba nhóm trước chọn cho R6. Không dùng nhãn của phiên đang được chấm để chọn. Mọi cấu hình được so trên cùng timestamp đủ lịch sử 60 phút.','',
        'Đây là phân tích phát triển hồi cứu: đã xem kết quả R6 và các nghiên cứu trước. Các mô hình gốc dùng huấn luyện mở rộng qua các fold; riêng R6 tái sử dụng mô hình fold R4, chưa huấn luyện thêm bằng R4. Không gọi kết quả này là kiểm thử mù hoặc chứng nhận gate triển khai.','',
        '## Cấu hình được chọn từ các phiên trước','',
        '| Chân trời | Phiên chấm | Phiên chọn | Mô hình | Lịch sử | α |','|---:|---|---|---|---:|---:|']
    for r in selected:
        lines.append(f"| {r['horizon']} | {r['target']} | {', '.join(r['prior_folds'])} | {r['kind']}/{r['variant']} | {r['history']} | {r['alpha']} |")
    lines+=['','## Sai số trên phiên kế tiếp','','MAE/RMSE/Bias tính bằng điểm % trên thang cảm biến. Skill dương là tốt hơn Persistence. Unshrunk là cùng cấu hình được chọn nhưng α=1.','',
            '| Phút | Phiên | Mô hình | MAE | RMSE | Bias | Skill % |','|---:|---|---|---:|---:|---:|---:|']
    for r in rows:
        if r['group']=='overall' and r['scenario'] in ['historical','db093044']:
            lines.append(f"| {r['horizon']} | {r['target']} | {r['model']} | {r['mae']:.4f} | {r['rmse']:.4f} | {r['bias']:+.4f} | {r['skill_pct']:+.2f} |")
    lines+=['','## Chẩn đoán R6','','So sánh phân bố phút hợp lệ từng biến với các nguồn huấn luyện của mô hình fold R4, không bao gồm R4. Đây là phân bố nguồn, không phải chỉ những hàng đủ cửa sổ huấn luyện; trọng số theo số phút. Ngoài khoảng 5–95% không đồng nghĩa ngoài toàn bộ miền huấn luyện và không chứng minh nguyên nhân.','',
        '| Biến | Trung vị nguồn train | Khoảng 5–95% train | Trung vị R6 | R6 ngoài khoảng 5–95% |','|---|---:|---|---:|---:|']
    for r in distribution:
        lines.append(f"| {r['feature']} | {r['train_median']:.3f} | {r['train_p05']:.3f}–{r['train_p95']:.3f} | {r['r6_median']:.3f} | {100*r['r6_fraction_outside_train_p05_p95']:.1f}% |")
    lines+=['','`delta-diagnostics.csv` lưu mức thay đổi thực đo và mức điều chỉnh của từng mô hình. `metrics.csv` tách đoạn thay đổi thực ≤0,2 hoặc >0,2 điểm %; phân nhóm dùng nhãn tương lai chỉ để chẩn đoán, tuyệt đối không làm tín hiệu chọn mô hình khi dự báo. Phân nhóm theo pha sau tưới cũng được báo cáo.','',
        '## Giới hạn và quyết định','',
        'Không chọn tiếp α bằng điểm R6 sau khi xem bảng. Đánh giá ba mốc giờ tưới 09:00, 09:30:44 và 10:00 nằm trong metrics.csv, dùng cùng cấu hình/α đã chọn từ lịch sử. Không xem các cửa sổ chồng lấn là quan sát độc lập, không công bố ý nghĩa thống kê.','',
        'Giữ mô hình triển khai Persistence. Kết quả của phép giảm điều chỉnh là bằng chứng phát triển, chưa chứng minh tiết kiệm nước hoặc lợi ích cho cây. Gate phát triển cũ không bị hạ thấp. Muốn đánh giá độc lập phải khóa ứng viên, pipeline và tiêu chí trước dữ liệu mới; W12 vẫn dành riêng.','',
        '## Tái lập','',
        'Chạy `.venv-ai/bin/python tools/study_shrinkage_20261222.py` khi thư mục đầu ra chưa tồn tại. Script từ chối ghi đè. Protocol được lưu trước tính điểm; manifest kiểm tra nguồn và kết quả. Có thể tái lập ở thư mục tạm bằng cách đổi OUT và DOC khi import module.','',
        'Artifacts: `artifacts/shrinkage-20261222/`; mã: `tools/study_shrinkage_20261222.py`.']
    (DOC/'README.md').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    run()
