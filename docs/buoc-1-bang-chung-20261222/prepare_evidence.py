from pathlib import Path
import csv
import hashlib
import json
import math
import shutil
import zipfile
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / 'artifacts/delta-v4-20261206'
RAW = OUT / 'csv-goc'
RAW.mkdir(exist_ok=True)
MODEL = 'long_control_a1000_uniform'
TZ = ZoneInfo('Asia/Ho_Chi_Minh')
metrics = list(csv.DictReader((SOURCE / 'metrics.csv').open()))
checks = []
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})

for fold in ['R1', 'R4']:
    fig, axes = plt.subplots(2, 1, figsize=(12, 8))
    for ax, horizon in zip(axes, [30, 60]):
        name = f'predictions-{horizon}-{fold}.csv'
        shutil.copy2(SOURCE / name, RAW / name)
        rows = list(csv.DictReader((RAW / name).open()))
        times = [datetime.fromisoformat(r['label_time']) for r in rows]
        origins = [datetime.fromisoformat(r['timestamp']) for r in rows]
        assert all(t-o == timedelta(minutes=horizon) for t, o in zip(times, origins))
        assert len(set(times)) == len(times)
        assert times == sorted(times)
        assert {r['session'] for r in rows} == {fold}
        actual = [float(r['actual']) for r in rows]
        persistence = [float(r['persistence']) for r in rows]
        ridge = [float(r[MODEL]) for r in rows]
        assert all(math.isfinite(v) for series in [actual, persistence, ridge] for v in series)
        mae_p = sum(abs(a-p) for a,p in zip(actual,persistence))/len(rows)
        mae_r = sum(abs(a-p) for a,p in zip(actual,ridge))/len(rows)
        skill = 100*(1-mae_r/mae_p)
        for model, value in [('persistence', mae_p), (MODEL, mae_r)]:
            expected = next(r for r in metrics if r['fold']==fold and r['horizon']==str(horizon) and r['phase']=='overall' and r['model']==model)
            assert int(expected['n']) == len(rows)
            assert abs(float(expected['mae'])-value)<1e-10
        # Break lines across missing evaluation windows; never interpolate.
        for values, label, color, style in [(actual,'Thực đo','#171717','-'),(persistence,'Persistence','#2274A5','--'),(ridge,'Ridge v4','#C05621','-')]:
            x,y=[],[]
            for i,(t,v) in enumerate(zip(times,values)):
                if i and (t-times[i-1]).total_seconds()>90:
                    x.append(t); y.append(float('nan'))
                x.append(t); y.append(v)
            ax.plot(x,y,label=label,color=color,linestyle=style,linewidth=1.15)
        ax.set_title(f'{horizon} phút · N={len(rows):,} · MAE: Persistence {mae_p:.4f}; Ridge {mae_r:.4f} · Skill {skill:+.2f}%',loc='left',fontsize=11)
        ax.set_ylabel('Độ ẩm tương đối (%)')
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m\n%H:%M',tz=TZ))
        ax.grid(alpha=.2)
        ax.legend(loc='best',ncol=3,fontsize=10)
        ax.set_xlabel('Thời điểm nhãn t+h, giờ Việt Nam (UTC+7)')
        checks.append({'file':name,'session':f'W11-{fold}','horizon_minutes':horizon,'n':len(rows),'mae_persistence':mae_p,'mae_ridge':mae_r,'skill_pct':skill,'matches_source_metrics':True})
    fig.suptitle(f'W11-{fold}: thực đo và dự báo trên cùng cửa sổ v4',fontsize=15,y=.98)
    fig.text(.5,.012,'Đánh giá phát triển hồi cứu; chưa kiểm thử độc lập. Thang tương đối, không phải VWC.',ha='center',fontsize=10)
    fig.tight_layout(rect=[0,.035,1,.95])
    fig.savefig(OUT/f'du-bao-W11-{fold}.png',dpi=180)
    plt.close(fig)

for name in ['metrics.csv','protocol.json','decision.json','splits.json']:
    shutil.copy2(SOURCE/name, RAW/name)

(OUT/'kiem-tra-so-lieu.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
files = sorted(p for p in OUT.rglob('*') if p.is_file() and p.name not in ['manifest.json'] and p.suffix not in ['.zip','.py'])
manifest = {'source':'artifacts/delta-v4-20261206','model':MODEL,'independent_test':False,'files':{str(p.relative_to(OUT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
with zipfile.ZipFile(OUT/'Bo_bang_chung_Buoc_1.zip','w',zipfile.ZIP_DEFLATED) as bundle:
    for p in files+[OUT/'manifest.json']:
        bundle.write(p,p.relative_to(OUT))
print(json.dumps(checks,ensure_ascii=False,indent=2))
