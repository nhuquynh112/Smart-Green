"""Frozen C1 refit protocol and independent W08-R1 evaluation. No production promotion."""
import argparse,hashlib,json
from pathlib import Path
import joblib,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from .delta_experiment import estimator,delta_target,predict_delta,check_split,digest
from .features import FEATURES
from .light_features import FEATURES_WITH_LIGHT,light_supervised

def dump(path,x):path.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def score(y,p):return {'mae':float(np.mean(np.abs(y-p))),'rmse':float(np.sqrt(np.mean((y-p)**2))),'bias':float(np.mean(p-y)),'n':len(y)}
def fit(data,previous,out):
 out.mkdir(parents=True,exist_ok=False)
 prior=json.loads((previous/'frozen.json').read_text())
 protocol={'train':['W01','W02','W03'],'hyperparameters':'Frozen W02/W03 choices from 2026-11-16, then refit C1; LinearRegression delta no tuning','historical_comparators':['W04','W05'],'new_holdout':['W08-R1'],'excluded':['W06','W07','W08'],'refit_uses_no_holdout':True,'target':'delta; clip current+delta to 0..100','primary_baseline':'Persistence','decision':'Do not auto-promote any learned model based on one new session. Real Dashboard uses labelled Persistence baseline, not a claim it won on this holdout.','can_trigger_pump':False,'previous_freeze_sha256':digest(previous/'frozen.json')}
 dump(out/'protocol.json',protocol);hashes={}
 for h in (30,60):
  parts=[]
  for s in protocol['train']:
   p=data/f'{s}-minutes.csv';hashes[str(p)]=digest(p);r,_=light_supervised(pd.read_csv(p),h)
   if parts:check_split(parts[-1],r)
   parts.append(r)
  train=pd.concat(parts);hp=next(x for x in prior['results'] if x['horizon']==h)
  folder=out/f'horizon-{h}';folder.mkdir()
  for variant,features in [('control',FEATURES),('light',FEATURES_WITH_LIGHT)]:
   for kind in ['ridge','random_forest','hist_gradient_boosting','linear_regression']:
    params={} if kind=='linear_regression' else hp['selected_parameters'][kind+'_'+variant]['params']
    model=make_pipeline(StandardScaler(),LinearRegression()) if kind=='linear_regression' else estimator(kind,params)
    model.fit(train[features],delta_target(train))
    joblib.dump({'model':model,'metadata':{'features':features,'target':'delta','params':params,'horizon':h,'data_origin':'real','can_trigger_pump':False,'train_sessions':protocol['train']}},folder/f'{kind}_{variant}.joblib')
  dump(folder/'fit.json',{'windows':len(train),'last_label':str(train.label_time.max()),'ranges':{k:[float(train[k].min()),float(train[k].max())] for k in FEATURES_WITH_LIGHT}})
 dump(out/'frozen.json',{'protocol':protocol,'input_sha256':hashes,'models':{str(p):digest(p) for p in out.glob('horizon-*/*.joblib')}})

def evaluate(data,frozen,previous,absolute,out):
 out.mkdir(parents=True,exist_ok=False);lock=json.loads((frozen/'frozen.json').read_text())
 for p,h in {**lock['input_sha256'],**lock['models']}.items():
  if digest(p)!=h:raise ValueError('Frozen input/model changed: '+p)
 metrics=[];bins=[];diagnostics=[]
 for h in (30,60):
  fitinfo=json.loads((frozen/f'horizon-{h}/fit.json').read_text())
  for session in ['W04','W05','W08-R1']:
   raw=pd.read_csv(data/f'{session}-minutes.csv');r,q=light_supervised(raw,h)
   if pd.Timestamp(fitinfo['last_label'])>=r.index.min()-pd.Timedelta(minutes=15):raise ValueError('Split leakage')
   pred=pd.DataFrame({'timestamp':r.index,'actual':r.target.to_numpy(),'current':r.soil_pct.to_numpy()});pred['persistence']=r.soil_pct.to_numpy()
   for variant,features in [('control',FEATURES),('light',FEATURES_WITH_LIGHT)]:
    for kind in ['ridge','random_forest','hist_gradient_boosting','linear_regression']:
     b=joblib.load(frozen/f'horizon-{h}/{kind}_{variant}.joblib');pred[kind+'_'+variant]=predict_delta(b['model'],r,features)
    for kind in ['ridge','random_forest','hist_gradient_boosting']:
     b=joblib.load(previous/f'horizon-{h}/{kind}_{variant}.joblib');pred['previous_delta_'+kind+'_'+variant]=predict_delta(b['model'],r,features)
    b=joblib.load(absolute/f'horizon-{h}/random_forest_{variant}.joblib');pred['previous_absolute_rf_'+variant]=np.clip(b['model'].predict(r[features]),0,100)
   y=pred.actual.to_numpy()
   for key in pred.columns[3:]:
    item={'session':session,'horizon':h,'model':key,**score(y,pred[key].to_numpy())};metrics.append(item)
    for lo,hi in [(0,5),(5,10),(10,20),(20,40),(40,60),(60,101)]:
     sub=pred[(pred.current>=lo)&(pred.current<hi)]
     if len(sub):bins.append({'session':session,'horizon':h,'model':key,'soil_bin':f'[{lo},{hi})',**score(sub.actual.to_numpy(),sub[key].to_numpy())})
   diagnostics.append({'session':session,'horizon':h,'windows':len(r),'no_saturation_windows':len(light_supervised(raw,h,True)[0]),'outside_train':{k:int(((r[k]<lo)|(r[k]>hi)).sum()) for k,(lo,hi) in fitinfo['ranges'].items()}})
   pred.to_csv(out/f'{session}-{h}-predictions.csv',index=False)
 pd.DataFrame(metrics).to_csv(out/'metrics.csv',index=False);pd.DataFrame(bins).to_csv(out/'moisture-bins.csv',index=False);dump(out/'diagnostics.json',diagnostics)
 dump(out/'evaluation-manifest.json',{'frozen_sha256':digest(frozen/'frozen.json'),'holdout_inputs':{s:digest(data/f'{s}-minutes.csv') for s in ['W04','W05','W08-R1']},'warning':'W04/W05 were previously inspected; only R1 is new for this frozen experiment. Overlapping windows are not independent replicates. No new selection after holdout.'})
 print(pd.DataFrame(metrics).query("session=='W08-R1' and not model.str.startswith('previous')",engine='python').to_string(index=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['fit','evaluate']);p.add_argument('--data',type=Path,required=True);p.add_argument('--previous',type=Path,required=True);p.add_argument('--frozen',type=Path,required=True);p.add_argument('--absolute',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
 if a.action=='fit':fit(a.data,a.previous,a.frozen)
 else:evaluate(a.data,a.frozen,a.previous,a.absolute,a.output)
