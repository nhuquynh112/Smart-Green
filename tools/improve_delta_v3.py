"""Bounded offline ablation: phase balance, relative targets, age interactions."""
import sys,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd,joblib
sys.path[:0]=['tools','ai']
from improve_delta_v2 import enhance,phase,model,EXTRA,FEATURES,FEATURES_WITH_LIGHT,source_frames,light_supervised
from audit_w11 import verify_candidates
OUT=Path('artifacts/delta-v3-20261203')
INTER=['age_slope_6h','age_soil_6h','soil_age_inverse']
CONFIGS={
 'ridge_v2_reference':dict(features=FEATURES_WITH_LIGHT+EXTRA,balanced=False,relative=False),
 'ridge_balanced':dict(features=FEATURES_WITH_LIGHT+EXTRA,balanced=True,relative=False),
 'ridge_interactions':dict(features=FEATURES+EXTRA+INTER,balanced=True,relative=False),
 'ridge_relative':dict(features=FEATURES+EXTRA+INTER,balanced=True,relative=True),
 'hgb_balanced':dict(features=FEATURES+EXTRA+INTER,balanced=True,relative=False,kind='hgb')}
def features(f):
 f=enhance(f);age=f.minutes_since_water.clip(lower=0)
 f['age_slope_6h']=f.slope_15*f.decay_water_6h
 f['age_soil_6h']=f.soil_pct*f.decay_water_6h
 f['soil_age_inverse']=f.soil_pct/(1+age/60)
 return f
def weights(train):
 # Equal total contribution per cycle; equal observed phase contribution within cycle.
 ids=train.cycle.astype(str)+'/'+pd.Series(phase(train),index=train.index)
 count=ids.value_counts();nphase=train.assign(phase=phase(train)).groupby('cycle').phase.nunique()
 w=np.array([1/(count[k]*nphase[c]) for k,c in zip(ids,train.cycle)])
 return w/w.mean()
def predict(bundle,x):
 d=bundle['model'].predict(x[bundle['features']])
 if bundle['relative']:d=d*np.maximum(x.soil_pct.to_numpy(),5.)
 return np.clip(x.soil_pct.to_numpy()+d,0,100)
def run():
 OUT.mkdir(exist_ok=False);verify_candidates()
 protocol=dict(status='retrospective_development_not_independent_test',candidates=CONFIGS,budget='Five configurations, fixed before this run; no adaptive search',weights='Equal cycle total and observed phases within each train cycle, computed only on train',relative_target='delta / max(current_soil,5); inverse transform uses current input only',folds='R1 <- C1,C3,C4; R2 <- C1,C3,C4,R1; R2 prewatering excluded',primary_gate='For EACH fold/horizon: overall MAE >=10% better, RMSE not worse; each phase n>=60 and MAE degradation <=5%. Do not choose aggregate winner as ready if any gate fails.',W12_used=False,production_changed=False,can_trigger_pump=False)
 (OUT/'protocol.json').write_text(json.dumps(protocol,indent=2)+'\n')
 src=source_frames();src['R1']=pd.read_csv('datasets/w11-r1/minutes-reviewed.csv');src['R2']=pd.read_csv('datasets/w11-r2/minutes-reviewed.csv')
 cycles={'W01':'C1','W02':'C1','W03':'C1','W08-R1':'C3','W09':'C3','W10':'C4','R1':'C5','R2':'C6'}
 metrics=[];splits=[];coverage=[]
 for h in [30,60]:
  r={k:features(light_supervised(v,h)[0]).assign(cycle=cycles[k]) for k,v in src.items()}
  r['R2']=r['R2'].loc[r['R2'].index-pd.Timedelta(minutes=15)>=pd.Timestamp('2026-12-02T14:31Z')]
  prior=pd.concat([r[k] for k in ['W01','W02','W03','W08-R1','W09','W10']])
  for fold,tr in [('R1',prior),('R2',pd.concat([prior,r['R1']]))]:
   te=r[fold];assert tr.label_time.max()<te.index.min()-pd.Timedelta(minutes=15)
   splits.append(dict(horizon=h,fold=fold,train_n=len(tr),test_n=len(te),last_train_label=str(tr.label_time.max()),first_test_history=str(te.index.min()-pd.Timedelta(minutes=15))))
   w=weights(tr)
   for (c,ph),g in tr.assign(phase=phase(tr),weight=w).groupby(['cycle','phase']):coverage.append(dict(horizon=h,fold=fold,cycle=c,phase=ph,n=len(g),weight_sum=g.weight.sum()))
   p=pd.DataFrame(dict(timestamp=te.index,label_time=te.label_time.to_numpy(),actual=te.target.to_numpy(),current=te.soil_pct.to_numpy(),phase=phase(te),persistence=te.soil_pct.to_numpy()))
   for name,cfg in CONFIGS.items():
    kind=cfg.get('kind','ridge');est=model(kind);target=(tr.target-tr.soil_pct).to_numpy()
    if cfg['relative']:target=target/np.maximum(tr.soil_pct.to_numpy(),5.)
    kwargs={}
    if cfg['balanced']:
     kwargs={'standardscaler__sample_weight':w,'ridge__sample_weight':w} if kind=='ridge' else {'sample_weight':w}
    est.fit(tr[cfg['features']],target,**kwargs)
    bundle=dict(model=est,**cfg,can_trigger_pump=False,status='development_only',horizon=h,last_train_label=str(tr.label_time.max()))
    joblib.dump(bundle,OUT/f'{name}-{h}-{fold}.joblib');p[name]=predict(bundle,te)
   p.to_csv(OUT/f'predictions-{h}-{fold}.csv',index=False)
   for ph,g in [('overall',p)]+list(p.groupby('phase')):
    base=g.persistence-g.actual
    for name in ['persistence']+list(CONFIGS):
     e=g[name]-g.actual;metrics.append(dict(horizon=h,fold=fold,phase=ph,model=name,n=len(g),mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),bias=e.mean(),baseline_rmse=np.sqrt((base**2).mean()),skill_pct=100*(1-e.abs().mean()/base.abs().mean())))
 m=pd.DataFrame(metrics);m.to_csv(OUT/'metrics.csv',index=False);pd.DataFrame(splits).to_csv(OUT/'splits.csv',index=False);pd.DataFrame(coverage).to_csv(OUT/'training-coverage.csv',index=False)
 decisions=[]
 for (h,name),g in m.groupby(['horizon','model']):
  if name=='persistence':continue
  overall=g[g.phase=='overall'];phases=g[g.phase!='overall']
  ready=bool((overall.skill_pct>=10).all() and (overall.rmse<=overall.baseline_rmse).all() and (phases.n>=60).all() and (phases.skill_pct>=-5).all())
  decisions.append(dict(horizon=h,model=name,development_gate_passed=ready,mean_overall_skill=overall.skill_pct.mean(),worst_phase_skill=phases.skill_pct.min(),independent_validation_passed=False,can_trigger_pump=False))
 pd.DataFrame(decisions).to_csv(OUT/'decision.csv',index=False);verify_candidates();print(pd.DataFrame(decisions).to_string(index=False))
if __name__=='__main__':run()
