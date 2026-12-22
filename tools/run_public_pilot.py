"""Approved exploratory transfer pilot. No deployment and no W12 access."""
import sys,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd,joblib
sys.path[:0]=['tools','ai']
from train_w10 import source_frames
from improve_delta_v2 import model
O=Path('artifacts/public-pilot-20261204');FEATURES=['current','lag30','lag60','slope30']

def windows(s,h):
 # Grid values are measurements in the preceding 3 minutes, available at right edge.
 n=h//3;r=pd.DataFrame({'current':s,'lag30':s.shift(10),'lag60':s.shift(20),'target':s.shift(-n)})
 complete=s.notna().rolling(20+n+1).sum().shift(-n).eq(20+n+1)
 r=r.loc[complete].dropna();r['slope30']=(r.current-r.lag30)/30
 r['label_time']=r.index+pd.Timedelta(minutes=h)
 return r

def internal(f,h):
 f=f.copy();f.index=pd.to_datetime(f.timestamp,utc=True);f=f.sort_index()
 assert not f.index.duplicated().any()
 # Existing reviewed masks retained, known watering and full bins required.
 water_reset=f.minutes_since_water.diff().lt(0) | f.water_event_count.diff().gt(0)
 v=f.soil_pct.where(f.minutes_since_water.notna() & ~water_reset)
 v=v.reindex(pd.date_range(v.index.min(),v.index.max(),freq='min'))
 g=v.resample('3min',label='right',closed='left');s=g.median().where(g.count().eq(3))
 r=windows(s,h);age=f.minutes_since_water.resample('3min',label='right',closed='left').last()
 r['age']=age.reindex(r.index);return r

def public(h):
 d=pd.read_csv(O/'hyd-measurements.csv');d.timestamp=pd.to_datetime(d.timestamp,utc=True)
 e=pd.read_csv(O/'hyd-events.csv');e.end=pd.to_datetime(e.end,utc=True);last=e.groupby('field').end.max()
 frames=[];counts=[]
 for sid,g in d.groupby('sensorID'):
  g=g.sort_values('timestamp');g=g.loc[g.timestamp.dt.strftime('%Y-%m-%d').eq('2017-08-15') & g.timestamp.gt(last[g.Field.iloc[0]])].copy()
  g['value']=g['volSM_vol%'].where(g['volSM_vol%'].between(.01,100))
  # Never bridge missing readings, including short holes masked by resampling.
  segments=(g.timestamp.diff().dt.total_seconds().gt(190)|g.value.isna()|g.value.shift().isna()).cumsum()
  sidrows=[]
  for _,seg in g.groupby(segments):
   s=seg.set_index('timestamp').value.resample('3min',closed='left',label='right').last()
   r=windows(s,h)
   if len(r):sidrows.append(r)
  r=pd.concat(sidrows) if sidrows else pd.DataFrame(columns=FEATURES+['target','label_time'])
  counts.append({'sensor':sid,'horizon':h,'n':len(r)})
  if len(r):r['sensor']=sid;frames.append(r)
 pd.DataFrame(counts).to_csv(O/f'public-counts-{h}.csv',index=False)
 return pd.concat(frames) if frames else pd.DataFrame()

def scale_fit(r):
 c=float(r.current.median());a,b=r.current.quantile([.25,.75]);q=float(b-a)
 if q<.1:raise ValueError('Insufficient training scale range')
 return c,q

def transform(r,c,q):
 x=r[FEATURES].copy()
 for f in ['current','lag30','lag60']:x[f]=(x[f]-c)/q
 x['slope30']/=q
 return x,(r.target-r.current)/q

def run():
 assert not (O/'metrics.csv').exists()
 protocol=dict(status='exploratory_development_not_independent',approval='User approved public pilot after research plan',public_scope='HydReSGeo Aug15 post-last-pulse by field; 18 correlated sensors not independent cycles',grid='3min right-labelled past-bin last(public)/median(internal); no interpolation',history_minutes=60,features=FEATURES,scaling='Median/IQR current soil from training windows only, per public sensor and per internal training fold. Internal training calibration used in public-only arm; not zero-shot.',models=['ridge','rf','hgb'],mixed_public_internal_ratios=['1:1','1:3'],excluded='Flanders hourly/daily event resolution; W11 original; W12; R2 prewatering',can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=False)
 (O/'pilot-protocol.json').write_text(json.dumps(protocol,indent=2)+'\n')
 sources=source_frames();sources['R1']=pd.read_csv('datasets/w11-r1/minutes-reviewed.csv');sources['R2']=pd.read_csv('datasets/w11-r2/minutes-reviewed.csv')
 metrics=[];coverage=[];splits=[];scales=[]
 for h in [30,60]:
  pub=public(h)
  if pub.empty:continue
  px=[];py=[]
  for sid,r in pub.groupby('sensor'):
   try:c,q=scale_fit(r)
   except ValueError:continue
   x,y=transform(r,c,q);px.append(x);py.append(y);scales.append(dict(horizon=h,domain=sid,center=c,iqr=q))
  if not px:continue
  Xp=pd.concat(px);yp=pd.concat(py)
  rows={k:internal(v,h) for k,v in sources.items()}
  rows['R2']=rows['R2'].loc[rows['R2'].index-pd.Timedelta(minutes=60)>=pd.Timestamp('2026-12-02T14:33Z')]
  prior=pd.concat([rows[k] for k in ['W01','W02','W03','W08-R1','W09','W10']])
  for k,r in rows.items():coverage.append(dict(session=k,horizon=h,n=len(r)))
  for fold,train in [('R1',prior),('R2',pd.concat([prior,rows['R1']]))]:
   test=rows[fold];assert train.label_time.max()<test.index.min()-pd.Timedelta(minutes=60)
   c,q=scale_fit(train);Xi,yi=transform(train,c,q);Xt,_=transform(test,c,q)
   scales.append(dict(horizon=h,domain='internal_'+fold,center=c,iqr=q))
   splits.append(dict(horizon=h,fold=fold,internal_train=len(train),public_train=len(Xp),test=len(test),last_train_label=str(train.label_time.max()),first_test_history=str(test.index.min()-pd.Timedelta(minutes=60))))
   pred=pd.DataFrame(dict(timestamp=test.index,actual=test.target.to_numpy(),persistence=test.current.to_numpy(),phase=np.where(test.age<120,'0-2h',np.where(test.age<360,'2-6h','6h-plus'))))
   for kind in ['ridge','rf','hgb']:
    for arm in ['internal','public','mixed_1_1','mixed_1_3']:
     if arm=='internal':x,y,w=Xi,yi,np.ones(len(Xi))
     elif arm=='public':x,y,w=Xp,yp,np.ones(len(Xp))
     else:
      ratio=1 if arm=='mixed_1_1' else 1/3
      x=pd.concat([Xi,Xp]);y=pd.concat([yi,yp]);w=np.r_[np.ones(len(Xi)),np.full(len(Xp),len(Xi)*ratio/len(Xp))]
     est=model(kind)
     if kind=='ridge':est.fit(x,y,standardscaler__sample_weight=w,ridge__sample_weight=w)
     else:est.fit(x,y,sample_weight=w)
     name=arm+'_'+kind;pred[name]=np.clip(test.current.to_numpy()+q*est.predict(Xt),0,100)
     joblib.dump(dict(model=est,features=FEATURES,internal_center=c,internal_iqr=q,horizon=h,fold=fold,status='exploratory_only',can_trigger_pump=False),O/f'{name}-{h}-{fold}.joblib')
   pred.to_csv(O/f'predictions-{h}-{fold}.csv',index=False)
   for ph,g in [('overall',pred)]+list(pred.groupby('phase')):
    base=(g.persistence-g.actual).abs().mean()
    for name in ['persistence']+[c for c in pred if c not in ['timestamp','actual','persistence','phase']]:
     err=g[name]-g.actual;metrics.append(dict(horizon=h,fold=fold,phase=ph,model=name,n=len(g),mae=err.abs().mean(),rmse=np.sqrt((err**2).mean()),bias=err.mean(),skill_pct=100*(1-err.abs().mean()/base) if base else None))
 pd.DataFrame(metrics).to_csv(O/'metrics.csv',index=False);pd.DataFrame(coverage).to_csv(O/'internal-counts.csv',index=False);pd.DataFrame(splits).to_csv(O/'splits.csv',index=False);pd.DataFrame(scales).to_csv(O/'scales.csv',index=False)
 print(pd.DataFrame(splits).to_string(index=False))
if __name__=='__main__':run()
