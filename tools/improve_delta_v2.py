"""Retrospective forward-cycle development; never a new independent test."""
import json,sys,hashlib
from pathlib import Path
import numpy as np,pandas as pd,joblib
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor,HistGradientBoostingRegressor
sys.path[:0]=['tools','ai']
from train_w10 import source_frames
from smart_green_ai.light_features import light_supervised,FEATURES_WITH_LIGHT
from smart_green_ai.features import FEATURES
OUT=Path('artifacts/delta-v2-20261203')
EXTRA=['log_water_age','decay_water_2h','decay_water_6h','slope_x_recent','soil_x_recent']
def enhance(f):
 f=f.copy();age=f.minutes_since_water.clip(lower=0)
 f['log_water_age']=np.log1p(age);f['decay_water_2h']=np.exp(-age/120);f['decay_water_6h']=np.exp(-age/360)
 f['slope_x_recent']=f.slope_15*f.decay_water_2h;f['soil_x_recent']=f.soil_pct*f.decay_water_2h
 return f
CONFIGS={'ridge_refit':('ridge',FEATURES_WITH_LIGHT), 'ridge_age':('ridge',FEATURES+EXTRA),'ridge_age_light':('ridge',FEATURES_WITH_LIGHT+EXTRA),'rf_age':('rf',FEATURES+EXTRA),'hgb_age':('hgb',FEATURES+EXTRA)}
def model(kind):
 if kind=='ridge':return make_pipeline(StandardScaler(),Ridge(alpha=100.))
 if kind=='rf':return RandomForestRegressor(n_estimators=150,max_depth=6,min_samples_leaf=20,random_state=42,n_jobs=1)
 return HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=7,l2_regularization=10,min_samples_leaf=20,learning_rate=.05,early_stopping=False,random_state=42)
def phase(f):return np.where((f.minutes_since_water-1)<120,'0-2h',np.where((f.minutes_since_water-1)<360,'2-6h','6h-plus'))
def run():
 assert not (OUT/'metrics.csv').exists()
 sources=source_frames();sources['R1']=pd.read_csv('datasets/w11-r1/minutes-reviewed.csv');sources['R2']=pd.read_csv('datasets/w11-r2/minutes-reviewed.csv')
 protocol=dict(status='RETROSPECTIVE_DEVELOPMENT_ONLY',rationale='R1/R2 outcomes already inspected; no independent-test claim',features='Causal log age, exponential age 2h/6h and interactions with current slope/soil; constants chosen after prior development diagnostics; no future readings',folds={'R1':'fit prior C1/C3/C4','R2':'fit prior C1/C3/C4 plus R1'},evaluation='Post-watering windows only in R1/R2; R2 prewater belongs to R1 cycle and excluded',candidate_names=list(CONFIGS),weighting='Uniform per-window; no metric-targeted weighting',selection='Lowest mean MAE/Persistence MAE across two forward development cycles for each horizon. Phase degradation separately blocks readiness; not independent acceptance.',production_changed=False,can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=False)
 (OUT/'protocol.json').write_text(json.dumps(protocol,indent=2)+'\n')
 results=[];counts=[];splits=[];allpred=[]
 for h in [30,60]:
  r={k:enhance(light_supervised(v,h)[0]) for k,v in sources.items()}
  r['R2']=r['R2'].loc[r['R2'].index-pd.Timedelta(minutes=15)>=pd.Timestamp('2026-12-02T14:31Z')]
  prior=pd.concat([r[k] for k in ['W01','W02','W03','W08-R1','W09','W10']])
  for fold,train in [('R1',prior),('R2',pd.concat([prior,r['R1']]))]:
   test=r[fold];assert train.label_time.max()<test.index.min()-pd.Timedelta(minutes=15)
   splits.append(dict(horizon=h,fold=fold,train_n=len(train),test_n=len(test),last_train_label=str(train.label_time.max()),first_test_history=str(test.index.min()-pd.Timedelta(minutes=15))))
   p=pd.DataFrame(dict(timestamp=test.index,label_time=test.label_time.to_numpy(),actual=test.target.to_numpy(),current=test.soil_pct.to_numpy(),phase=phase(test),persistence=test.soil_pct.to_numpy()))
   old=joblib.load(f'artifacts/w10-ai-20261129/horizon-{h}/ridge_light.joblib');p['old_ridge']=np.clip(test.soil_pct+old['model'].predict(test[old['metadata']['features']]),0,100).to_numpy()
   for name,(kind,features) in CONFIGS.items():
    est=model(kind);est.fit(train[features],train.target-train.soil_pct);joblib.dump(dict(model=est,metadata=dict(features=features,horizon=h,target='delta',can_trigger_pump=False,status='development_only_not_deployed',training_fold=fold,last_train_label=str(train.label_time.max()))),OUT/f'{name}-{h}-{fold}.joblib');p[name]=np.clip(test.soil_pct+est.predict(test[features]),0,100).to_numpy()
   p.to_csv(OUT/f'predictions-{h}-{fold}.csv',index=False)
   for ph,g in [('overall',p)]+list(p.groupby('phase')):
    base=(g.persistence-g.actual).abs().mean()
    for name in ['persistence','old_ridge']+list(CONFIGS):
     e=g[name]-g.actual;results.append(dict(horizon=h,fold=fold,phase=ph,model=name,n=len(g),mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),bias=e.mean(),skill_pct=100*(1-e.abs().mean()/base),relative_mae=e.abs().mean()/base))
  for k,v in r.items():counts.append(dict(horizon=h,session=k,n=len(v)))
 m=pd.DataFrame(results);m.to_csv(OUT/'metrics.csv',index=False);pd.DataFrame(splits).to_csv(OUT/'splits.csv',index=False);pd.DataFrame(counts).to_csv(OUT/'counts.csv',index=False)
 selections=[]
 for h in [30,60]:
  rank=m[(m.horizon==h)&(m.phase=='overall')].groupby('model').relative_mae.mean().sort_values();winner=rank.index[0];selections.append(dict(horizon=h,development_winner=winner,mean_relative_mae=float(rank.iloc[0]),independent_validation_passed=False,deployed=False))
 (OUT/'selection.json').write_text(json.dumps(selections,indent=2)+'\n')
 print(m[m.phase=='overall'].to_string(index=False));print(selections)
if __name__=='__main__':run()
