"""Bounded retrospective forward-cycle Ridge experiment; never deploy."""
import hashlib,json,sys
from pathlib import Path
import joblib,numpy as np,pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
sys.path[:0]=['tools','ai']
from train_w10 import source_frames
from audit_w11 import verify_candidates
from smart_green_ai.features import FEATURES,REQUIRED,validate
from smart_green_ai.light_features import FEATURES_WITH_LIGHT,light_supervised
O=Path('artifacts/delta-v4-20261206')
EXTRA=['soil_lag_30','soil_lag_60','slope_30','slope_60','soil_mean_30','soil_std_30','log_water_age','decay_water_2h','decay_water_6h']
CONFIGS={f'current_{v}':dict(features=f,alpha=100.,weight='uniform') for v,f in [('control',FEATURES),('light',FEATURES_WITH_LIGHT)]}
for v,f in [('control',FEATURES),('light',FEATURES_WITH_LIGHT)]:
 for a in [100.,1000.]:
  for w in ['uniform','capped']:
   CONFIGS[f'long_{v}_a{int(a)}_{w}']=dict(features=f+EXTRA,alpha=a,weight=w)
SOURCES={'R1':'datasets/w11-r1/minutes-reviewed.csv','R2':'datasets/w11-r2/minutes-reviewed.csv','R3':'datasets/w11-r3/reviewed/minutes-reviewed.csv','R4':'datasets/w11-r4/reviewed/minutes-reviewed.csv'}
def causal_features(raw):
 g=validate(raw);x=pd.DataFrame(index=g.index)
 for lag in [30,60]:x[f'soil_lag_{lag}']=g.soil_pct.shift(lag);x[f'slope_{lag}']=(g.soil_pct-g.soil_pct.shift(lag))/lag
 x['soil_mean_30']=g.soil_pct.rolling(30,min_periods=30).mean();x['soil_std_30']=g.soil_pct.rolling(30,min_periods=30).std()
 age=g.minutes_since_water.clip(lower=0);x['log_water_age']=np.log1p(age);x['decay_water_2h']=np.exp(-age/120);x['decay_water_6h']=np.exp(-age/360)
 ok=g[REQUIRED[4:]].notna().all(axis=1).rolling(61,min_periods=61).sum().eq(61)&g.water_event_count.eq(g.water_event_count.shift(60))
 return x.where(ok,np.nan)
def windows(raw,h):return light_supervised(raw,h)[0].join(causal_features(raw)).dropna(subset=EXTRA)
def weights(cycles,method):
 if method=='uniform':return np.ones(len(cycles))
 count=cycles.value_counts();w=cycles.map(len(cycles)/len(count)/count).clip(.5,2.).to_numpy();return w/w.mean()
def load_frames():
 f=source_frames();f.update({s:pd.read_csv(p) for s,p in SOURCES.items()});return f
CYCLE={'W01':'C1','W02':'C1','W03':'C1','W08-R1':'C3','W09':'C3','W10':'C4','R1':'R1','R2':'R2_R3','R3':'R2_R3','R4':'R4'}
def frames(h):
 out={}
 for s,raw in load_frames().items():
  r=windows(raw,h)
  if s=='R2':r=r.loc[r.index-pd.Timedelta(minutes=60)>pd.Timestamp('2026-12-02T14:30:06Z')]
  r['cycle']=CYCLE[s];r['session']=s;out[s]=r
 return out
PLANS=[('R1',['W01','W02','W03','W08-R1','W09','W10'],['R1']),('R2_R3',['W01','W02','W03','W08-R1','W09','W10','R1'],['R2','R3']),('R4',['W01','W02','W03','W08-R1','W09','W10','R1','R2','R3'],['R4'])]
def run():
 assert not (O/'metrics.csv').exists();verify_candidates();protocol_hash=hashlib.sha256((O/'protocol.json').read_bytes()).hexdigest()
 metrics=[];splits=[];coverage=[]
 for h in [30,60]:
  f=frames(h)
  for s,r in f.items():coverage.append(dict(session=s,horizon=h,n=len(r)))
  for fold,tr,te in PLANS:
   train=pd.concat([f[s] for s in tr]);test=pd.concat([f[s] for s in te])
   assert set(train.cycle).isdisjoint(test.cycle)
   assert train.label_time.max()<test.index.min()-pd.Timedelta(minutes=60)
   splits.append(dict(horizon=h,fold=fold,train_cycles=sorted(set(train.cycle)),test_cycles=sorted(set(test.cycle)),train_n=len(train),test_n=len(test),last_train_label=str(train.label_time.max()),first_test_history=str(test.index.min()-pd.Timedelta(minutes=60))))
   age=test.minutes_since_water-1
   p=pd.DataFrame(dict(timestamp=test.index,label_time=test.label_time.to_numpy(),session=test.session.to_numpy(),actual=test.target.to_numpy(),persistence=test.soil_pct.to_numpy(),phase=np.where(age<120,'0-2h',np.where(age<360,'2-6h','over6h'))))
   for name,c in CONFIGS.items():
    est=make_pipeline(StandardScaler(),Ridge(alpha=c['alpha']));w=weights(train.cycle,c['weight'])
    est.fit(train[c['features']],train.target-train.soil_pct,standardscaler__sample_weight=w,ridge__sample_weight=w)
    pred=np.clip(test.soil_pct+est.predict(test[c['features']]),0,100);p[name]=pred.to_numpy()
    joblib.dump(dict(model=est,metadata=dict(**c,horizon=h,fold=fold,features_version='delta-v4-long-causal',target='delta',train_cycles=sorted(set(train.cycle)),last_train_label=str(train.label_time.max()),status='development_only',can_trigger_pump=False)),O/f'{name}-{h}-{fold}.joblib')
   p.to_csv(O/f'predictions-{h}-{fold}.csv',index=False)
   for phase,g in [('overall',p)]+list(p.groupby('phase')):
    base=(g.persistence-g.actual).abs().mean();br=np.sqrt(((g.persistence-g.actual)**2).mean())
    for name in ['persistence']+list(CONFIGS):
     e=g[name]-g.actual;metrics.append(dict(horizon=h,fold=fold,phase=phase,model=name,n=len(g),mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),bias=e.mean(),skill_pct=100*(1-e.abs().mean()/base),relative_mae=e.abs().mean()/base,baseline_rmse=br))
 m=pd.DataFrame(metrics);m.to_csv(O/'metrics.csv',index=False);pd.DataFrame(coverage).to_csv(O/'coverage.csv',index=False);(O/'splits.json').write_text(json.dumps(splits,indent=2))
 rank=[]
 for (h,name),g in m[m.model!='persistence'].groupby(['horizon','model']):
  a=g[g.phase=='overall'];b=g[g.phase!='overall'];enough=len(b)==9 and b.n.ge(30).all();overall=bool(a.skill_pct.ge(10).all() and a.rmse.le(a.baseline_rmse+1e-12).all());phaseok=bool(enough and b.skill_pct.ge(-5).all())
  rank.append(dict(horizon=int(h),model=name,mean_relative_mae=a.relative_mae.mean(),worst_cycle_skill=a.skill_pct.min(),worst_phase_skill=b.skill_pct.min(),all_overall_pass=overall,all_phases_pass=phaseok,development_gate_pass=overall and phaseok,independent_validation_passed=False,deployed=False))
 rank=pd.DataFrame(rank).sort_values(['horizon','mean_relative_mae']);rank.to_csv(O/'ranking.csv',index=False)
 verify_candidates();assert protocol_hash==hashlib.sha256((O/'protocol.json').read_bytes()).hexdigest()
 paths=list(O.iterdir())+[Path('tools/improve_delta_v4.py')]+[Path(x) for x in SOURCES.values()]+[Path('datasets/w09/minutes-conservative.csv'),Path('datasets/w10/minutes-conservative.csv')]+[Path(f'artifacts/w08-final-20261124/audit-reviewed-intervention/{s}-minutes.csv') for s in ['W01','W02','W03','W08-R1']]
 (O/'manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file()},indent=2))
 print(rank.to_string(index=False))
if __name__=='__main__':run()
