"""Bounded retrospective study on reviewed historical snapshots, never live DB/R6/W12."""
import json,hashlib,sys,os
from pathlib import Path
os.environ.setdefault('OMP_NUM_THREADS','1')
sys.path[:0]=['tools','ai']
import numpy as np
import pandas as pd
import joblib
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from improve_delta_v4 import load_frames,PLANS,CYCLE,causal_features,EXTRA,SOURCES
from smart_green_ai.features import FEATURES,supervised,validate
from smart_green_ai.light_features import light_supervised

OUT=Path('artifacts/history-vpd-20261221')
VPD_FEATURES=['vpd_kpa','vpd_mean_15','vpd_slope_15']

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,value): (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False))
def vpd(t,rh):
 return 0.6108*np.exp(17.27*t/(t+237.3))*(1-rh/100)
def rows(raw,h,history):
 # Retain original light-valid cohort for comparability even for control models.
 r=light_supervised(raw,h)[0];g=validate(raw)
 v=vpd(g.temperature_c,g.humidity_pct)
 f=pd.DataFrame({'vpd_kpa':v,'vpd_mean_15':v.rolling(16,min_periods=16).mean(),'vpd_slope_15':(v-v.shift(15))/15})
 r=r.join(f).dropna(subset=VPD_FEATURES)
 if history==60:r=r.join(causal_features(raw)).dropna(subset=EXTRA)
 elif history!=15:raise ValueError('history must be 15 or 60')
 return r

def features(history,with_vpd):return FEATURES+(EXTRA if history==60 else [])+(VPD_FEATURES if with_vpd else [])
def model(kind):
 if kind=='ridge':return make_pipeline(StandardScaler(),Ridge(alpha=1000))
 if kind=='hgb':return HistGradientBoostingRegressor(max_iter=100,learning_rate=.05,max_leaf_nodes=3,min_samples_leaf=20,l2_regularization=10,early_stopping=False,random_state=42)
 raise ValueError(kind)
def score(actual,pred):
 e=np.asarray(pred)-np.asarray(actual)
 return dict(n=len(e),mae=float(abs(e).mean()),rmse=float(np.sqrt((e*e).mean())),bias=float(e.mean()))
def phase(age):return np.where(age<60,'0-1h',np.where(age<120,'1-2h',np.where(age<360,'2-6h','over6h')))
def append_metrics(store,p,meta):
 for group,q in [('all',p)]+list(p.groupby('phase')):
  if not len(q):continue
  base=score(q.actual,q.persistence)
  for name in ['persistence','ridge','hgb']:
   m=score(q.actual,q[name]);m.update(meta,phase=group,model=name,skill_pct=100*(1-m['mae']/base['mae']) if base['mae'] else None)
   store.append(m)

def diagnose_r4(raw):
 g=validate(raw);records=[]
 for h in [30,60]:
  q=pd.read_csv(f'artifacts/delta-v4-20261206/predictions-{h}-R4.csv',parse_dates=['timestamp'])
  q=q.set_index('timestamp');q['local_hour']=q.index.tz_convert('Asia/Ho_Chi_Minh').hour
  saturation=g.light_raw.eq(4095).rolling(61,min_periods=61).max()
  q['saturated_history']=saturation.reindex(q.index).eq(1)
  # Diagnostic only: future jump is never an input feature or exclusion rule.
  jumps=g.soil_pct.diff().abs().ge(3)
  q['future_step_ge3']=jumps.rolling(h,min_periods=h).max().shift(-h).reindex(q.index).eq(1)
  q['soil_band']=pd.cut(q.persistence,[0,5,10,20,40,60,101],right=False).astype(str)
  q.to_csv(OUT/f'r4-diagnostic-windows-{h}.csv')
  for field in ['phase','local_hour','saturated_history','future_step_ge3','soil_band']:
   for label,z in q.groupby(field):
    base=score(z.actual,z.persistence)
    for name in ['persistence','long_control_a1000_uniform']:
     m=score(z.actual,z[name]);m.update(horizon=h,group=field,stratum=str(label),model=name,skill_pct=100*(1-m['mae']/base['mae']) if base['mae'] else None,error_sum=float(abs(z[name]-z.actual).sum()))
     records.append(m)
 pd.DataFrame(records).to_csv(OUT/'r4-diagnostics.csv',index=False)

def run():
 OUT.mkdir(exist_ok=False)
 paths=[Path('artifacts/w08-final-20261124/audit-reviewed-intervention')/f'{s}-minutes.csv' for s in ['W01','W02','W03','W08-R1']]+[Path('datasets')/s/'minutes-conservative.csv' for s in ['w09','w10']]+[Path(p) for p in SOURCES.values()]
 paths += [Path(f'artifacts/delta-v4-20261206/predictions-{h}-R4.csv') for h in [30,60]]
 before={str(p):digest(p) for p in paths}
 protocol=dict(status='retrospective_development_only',horizons=[30,60],histories=[15,60],feature_sets=['control','control_plus_vpd'],models={'ridge':{'alpha':1000},'hgb':{'max_iter':100,'max_leaf_nodes':3,'learning_rate':.05,'min_samples_leaf':20,'l2_regularization':10,'early_stopping':False,'seed':42}},fit_budget=48,plans=PLANS,cohort='Reviewed data; same light-valid requirement as prior v4, no new outcome-based exclusions. R2 history must start after last watering.',comparisons=['all eligible per history','matched forecast timestamps across 15/60','extra timestamps available only at 15'],training_caveat='15-minute training includes additional rows; matched test comparison is not a pure feature-only ablation.',vpd_source='FAO56 https://www.fao.org/4/x0490e/x0490e07.htm; simultaneous T/RH, kPa; no leaf-temperature or ET inference',selection='No hyperparameter search, no production selection. All configurations reported; no independent success claim.',unchanged=['firmware','backend','raw data','production model'],excluded=['W11-R6','W12','live DB'],can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=False,input_sha256=before,code_sha256=digest(__file__))
 write('protocol.json',protocol);lock=digest(OUT/'protocol.json')
 raw=load_frames();diagnose_r4(raw['R4']);metrics=[];coverage=[];splits=[];fit_count=0
 for h in [30,60]:
  prepared={}
  for history in [15,60]:
   f={}
   for session,r in raw.items():
    x=rows(r,h,history)
    if session=='R2':x=x.loc[x.index-pd.Timedelta(minutes=history)>pd.Timestamp('2026-12-02T14:30:06Z')]
    x['session']=session;x['cycle']=CYCLE[session];f[session]=x
    coverage.append(dict(session=session,horizon=h,history=history,n=len(x)))
   prepared[history]=f
  for fold,tr,te in PLANS:
   tests={hist:pd.concat([prepared[hist][s] for s in te]) for hist in [15,60]}
   common=tests[15].index.intersection(tests[60].index)
   assert set(tests[60].index).issubset(tests[15].index)
   for history in [15,60]:
    train=pd.concat([prepared[history][s] for s in tr]);test=tests[history]
    assert set(train.cycle).isdisjoint(test.cycle)
    assert train.label_time.max()<test.index.min()-pd.Timedelta(minutes=60)
    splits.append(dict(fold=fold,horizon=h,history=history,train_n=len(train),test_n=len(test),train_cycles=sorted(set(train.cycle)),test_cycles=sorted(set(test.cycle)),last_train_label=str(train.label_time.max()),first_test_history=str(test.index.min()-pd.Timedelta(minutes=history))))
    for use_vpd in [False,True]:
     variant='vpd' if use_vpd else 'control';cols=features(history,use_vpd)
     pred=pd.DataFrame(dict(actual=test.target,persistence=test.soil_pct,session=test.session,label_time=test.label_time,phase=phase(test.minutes_since_water-1)))
     for kind in ['ridge','hgb']:
      m=model(kind);m.fit(train[cols],train.target-train.soil_pct);fit_count+=1
      pred[kind]=np.clip(test.soil_pct+m.predict(test[cols]),0,100)
      joblib.dump(dict(model=m,features=cols,history=history,horizon=h,fold=fold,status='research_only',can_trigger_pump=False),OUT/f'{kind}-{variant}-{history}-{h}-{fold}.joblib')
     pred.to_csv(OUT/f'predictions-{variant}-{history}-{h}-{fold}.csv')
     for cohort,z in [('all',pred),('common',pred.loc[common]),('extra15',pred.loc[pred.index.difference(common)])]:
      append_metrics(metrics,z,dict(horizon=h,history=history,variant=variant,fold=fold,cohort=cohort))
 pd.DataFrame(metrics).to_csv(OUT/'metrics.csv',index=False)
 pd.DataFrame(coverage).to_csv(OUT/'coverage.csv',index=False);write('splits.json',splits)
 assert fit_count==48 and lock==digest(OUT/'protocol.json')
 assert all(digest(p)==v for p,v in before.items())
 write('completion.json',dict(fits=fit_count,input_hashes_unchanged=True,protocol_sha256=lock,production_changed=False,can_trigger_pump=False,independent_test_performed=False))
 print('Completed',fit_count,'fits; no production changes',flush=True)
if __name__=='__main__':
 with threadpool_limits(limits=1):run()
