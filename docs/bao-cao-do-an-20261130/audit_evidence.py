"""Read-only numerical cross-checks for the report, no training or raw edits."""
import csv,json,math,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
checks=[];sources=set()
def rows(rel):
 sources.add(rel);return list(csv.DictReader(open(ROOT/rel)))
def js(rel):
 sources.add(rel);return json.loads((ROOT/rel).read_text())
def check(name,ok,detail):checks.append({'check':name,'passed':bool(ok),'detail':detail})
train=rows('datasets/w10/training-window-counts.csv')
for hz,n in [('30',2237),('60',2027)]:
 v=sum(int(x['n']) for x in train if x['horizon']==hz);check('W10 training windows '+hz,v==n,v)
q=js('datasets/w10/quality.json')
for key,n in [('rows',2883),('adc_zero',5),('soil_below_wet979',6),('light_saturated',784),('sequence_gaps',0),('duplicate_identity',0)]:check('W10 '+key,q[key]==n,q[key])
m=rows('datasets/w10/development-metrics.csv')
for hz in ['30','60']:
 x={r['model']:r for r in m if r['experiment']=='prior_cycles_eval_W10' and r['horizon']==hz}
 skill=100*(1-float(x['hist_gradient_boosting_control']['mae'])/float(x['persistence']['mae']))
 check('W10 HGB skill '+hz,abs(skill-({'30':5.64,'60':24.10}[hz]))<.01,skill)
for directory in ['artifacts/delta-v4-20261206','artifacts/public-pilot-20261204']:
 metrics=rows(directory+'/metrics.csv')
 for r in metrics:
  if r['phase']!='overall':continue
  pred=rows(directory+f"/predictions-{r['horizon']}-{r['fold']}.csv")
  e=[float(x[r['model']])-float(x['actual']) for x in pred]
  vals={'mae':sum(abs(v) for v in e)/len(e),'rmse':math.sqrt(sum(v*v for v in e)/len(e)),'bias':sum(e)/len(e)}
  ok=len(e)==int(r['n']) and all(abs(vals[k]-float(r[k]))<1e-9 for k in vals)
  check(directory.split('/')[1]+' '+r['horizon']+'/'+r['fold']+'/'+r['model'],ok,{'n':len(e),**vals})
 check(directory+' public/mixed below baseline',all(float(r['skill_pct'])<0 for r in metrics if r['phase']=='overall' and r['model'].startswith(('public_','mixed_'))),'Only applicable to public/mixed rows; empty for v4.')
d=js('artifacts/delta-v4-20261206/decision.json');check('v4 decision',d['fits_completed']==60 and not d['production_model_changed'] and not d['can_trigger_pump'],d)
q=js('datasets/w11-r5/quality.json');check('R5',q['rows']==245 and q['adc_zero']==0 and q['reviewed_windows']=={'30':0,'60':0},{k:q[k] for k in ['rows','adc_zero','reviewed_windows']})
# Source inventory fingerprints the actual files read, without modifying them.
manifest={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in sorted(sources)}
result={'date':'2026-12-20','scope':'Existing evidence and recalculated saved predictions; no retraining, live DB or hardware acceptance test.','checks':checks,'passed':sum(x['passed'] for x in checks),'failed':sum(not x['passed'] for x in checks),'sources_sha256':manifest}
(OUT/'evidence-audit-20261220.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print({k:result[k] for k in ['passed','failed']})
assert not result['failed']
