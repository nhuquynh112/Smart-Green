"""Reproduce the two numerical questions without training or touching live data."""
import sys,json,hashlib
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'ai')]
from train_w10 import source_frames
from smart_green_ai.light_features import light_supervised
out=Path(__file__).resolve().parent/'review-evidence-20261221';out.mkdir(exist_ok=True)
a=pd.read_csv(ROOT/'artifacts/w08-final-20261124/audit-reviewed-intervention/W08-R1-minutes.csv')
b=source_frames()['W08-R1']; result={}
for h in [30,60]:
 x=light_supervised(a,h)[0]; y=light_supervised(b,h)[0]
 removed=x.loc[x.index.difference(y.index)]
 removed.to_csv(out/f'w08-r1-removed-{h}.csv')
 assert len(x)=={30:338,60:253}[h] and len(y)=={30:282,60:252}[h]
 assert len(y.index.difference(x.index))==0
 assert (pd.to_datetime(removed.index,utc=True)<pd.Timestamp('2026-11-24T08:57:35Z')).all()
 result[str(h)]={'historical_windows':len(x),'fit_windows':len(y),'removed':len(removed),'all_removed_before_last_watering':True}
m=pd.read_csv(ROOT/'datasets/w10/development-metrics.csv')
z=m[(m.experiment=='prior_cycles_eval_W10')&(m.horizon==30)].set_index('model')
p=float(z.loc['persistence','mae']);g=float(z.loc['hist_gradient_boosting_control','mae'])
result['hgb_30']={'persistence_mae':p,'hgb_mae':g,'improvement_pct':100*(1-g/p)}
result['scope']='Read-only historical snapshots; no R6, live DB, retraining or source edits.'
(out/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False,indent=2))
