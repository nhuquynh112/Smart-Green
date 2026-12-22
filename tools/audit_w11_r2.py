"""Frozen prospective W11-R2 evaluation, no fit/deployment or database writes."""
import json,sys,hashlib,copy,zipfile
from pathlib import Path
import numpy as np,pandas as pd,joblib
sys.path[:0]=['tools','ai']
from audit_w08 import normalized,quality,write
from build_ai_dataset import build
from smart_green_ai.features import supervised
from smart_green_ai.light_features import augment_minutes,light_supervised
from smart_green_ai.delta_experiment import predict_delta
from review_w11_r1_next_step import gate
P=Path('datasets/w11-r2');S=Path('artifacts/w11-r2-audit-20261203/database-snapshot.json')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run():
 protocol=json.loads(Path('artifacts/w11-r1-next-step-20261202/prospective-protocol.json').read_text())
 for f,h in protocol['hashes'].items():assert sha(f)==h,f
 P.mkdir(exist_ok=False);s=json.loads(S.read_text());session=s['session'];d=json.loads(session['document']);raw=s['telemetry'];rows=[normalized(x) for x in raw];f=pd.DataFrame(raw)
 assert not session['active'] and d['name'].lower()=='w11-r2'
 for name,data in [('telemetry-raw',raw),('telemetry',rows)]:
  (P/f'{name}.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in data))
 write(P/'session.json',session);write(P/'revisions.json',s['revisions']);write(P/'device-events.json',{k:s[k] for k in ['watering_events','commands']});write(P/'frozen-protocol.json',protocol)
 j=dict(schema_version=1,device_id=session['device_id'],calibration_id=d['calibration_id'],data_origin='real',coverage_start=d['start'],coverage_end=d['end'],**{k:d[k] for k in ['history_complete','last_watered_at_before_start','events','unknown_intervals','observations','notes']})
 write(P/'journal-original.json',j);review=copy.deepcopy(j);review['history_complete']=True;review['notes']='Derived review: user confirmed no other interventions during network outage or after recovery through end, 2026-12-03. Network gap 09:01:36–10:57:06 UTC+07. Original journal unchanged.';write(P/'journal-reviewed.json',review)
 write(P/'user-evidence.json',dict(date='2026-12-03',outage='User reports power outage caused Wi-Fi/network loss; no other actions during gap',after_recovery='koong có: no additional watering, probe/pot/wiring changes or incidents through session end',database_modified=False))
 strict,_=build(rows,j,as_of=d['end']);minutes,mq=build(rows,review,as_of=d['end']);minutes=augment_minutes(minutes,rows);minutes.to_csv(P/'minutes-reviewed.csv',index=False)
 q=quality(rows);t=pd.to_datetime(f.measured_at,utc=True);diff=t.diff().dt.total_seconds();gaps=[]
 for i in np.flatnonzero((diff>90).to_numpy()):gaps.append(dict(before=str(t.iloc[i-1]),after=str(t.iloc[i]),seconds=float(diff.iloc[i]),missing_sequence=int(f.sample_seq.iloc[i]-f.sample_seq.iloc[i-1]-1)))
 q.update(duration_seconds=(pd.Timestamp(d['end'])-pd.Timestamp(d['start'])).total_seconds(),first_sample=rows[0],last_sample=rows[-1],gaps=gaps,minute_quality=mq,active_sessions=len(s['active_sessions']),database_history_complete=d['history_complete'],derived_history_complete=True,mode_counts=f['mode'].value_counts().to_dict(),clock_faults=int(f.clock_fault.sum()),storage_faults=int(f.storage_fault.sum()))
 f['delta_pp']=f.soil_pct.diff();f.loc[f.delta_pp.abs()>3,['measured_at','soil_raw','soil_pct','delta_pp']].to_csv(P/'suspect-changes.csv',index=False)
 metrics=[];counts=[];water_end=pd.Timestamp(d['events'][0]['ended_at'])
 for h in [30,60]:
  common,_=light_supervised(minutes,h);counts.append(dict(horizon=h,strict_original=len(supervised(strict,h)[0]),control=len(supervised(minutes,h)[0]),common=len(common),no_saturation=len(light_supervised(minutes,h,True)[0])))
  for scope,test in [('common',common),('no_saturation',light_supervised(minutes,h,True)[0])]:
   b=joblib.load(f'artifacts/w10-ai-20261129/horizon-{h}/ridge_light.joblib');assert b['metadata']['can_trigger_pump'] is False
   pred=pd.DataFrame(dict(timestamp=test.index,label_time=test.label_time.to_numpy(),actual=test.target.to_numpy(),current=test.soil_pct.to_numpy(),persistence=test.soil_pct.to_numpy(),ridge_light=predict_delta(b['model'],test,b['metadata']['features'])))
   for gap in gaps:
    a=pd.Timestamp(gap['before']).ceil('min');z=pd.Timestamp(gap['after']).floor('min')
    assert not (((test.index-pd.Timedelta(minutes=15))<z)&(test.label_time>=a)).any()
   pred.to_csv(P/f'predictions-{h}-{scope}.csv',index=False)
   elapsed=(pd.to_datetime(pred.timestamp,utc=True)-water_end).dt.total_seconds()/3600
   for phase,mask in {'overall':np.ones(len(pred),bool),'pre-water':elapsed<0,'0-2h':(elapsed>=0)&(elapsed<2),'2-6h':(elapsed>=2)&(elapsed<6),'6h-plus':elapsed>=6}.items():
    g=pred.loc[mask];err=g.ridge_light-g.actual;base=g.persistence-g.actual
    metrics.append(dict(horizon=h,scope=scope,phase=phase,n=len(g),mae=err.abs().mean(),rmse=np.sqrt((err**2).mean()),bias=err.mean(),baseline_mae=base.abs().mean(),baseline_rmse=np.sqrt((base**2).mean()),mae_skill_pct=100*(1-err.abs().mean()/base.abs().mean())))
  ledger=[];grid=minutes.copy();grid.index=pd.to_datetime(grid.timestamp,utc=True)
  for at in grid.index:
   a,z=at-pd.Timedelta(minutes=15),at+pd.Timedelta(minutes=h)
   if a<grid.index.min() or z>grid.index.max():reason='boundary'
   else:
    why=grid.loc[a:z].excluded_reason.fillna('').str.cat(sep=';')
    if 'missing_telemetry' in why:reason='network_gap'
    elif 'watering_minute' in why:reason='watering'
    elif at in common.index:reason='eligible'
    else:reason='other_invalid'
   ledger.append(dict(timestamp=at.isoformat(),label_time=z.isoformat(),reason=reason))
  ledger=pd.DataFrame(ledger);assert ledger.reason.eq('eligible').sum()==len(common);ledger.to_csv(P/f'window-ledger-{h}.csv',index=False)
 m=pd.DataFrame(metrics);m.to_csv(P/'metrics.csv',index=False);pd.DataFrame(counts).to_csv(P/'window-counts.csv',index=False);q['window_counts']=counts;write(P/'quality.json',q)
 decision=gate(m[m.scope=='common']);decision.update(production_model='Persistence',deployed=False,fit_performed=False,SG_AI_COMMANDS_ENABLED=s['ai_commands_enabled'],W12_ready=False);write(P/'decision.json',decision)
 write(P/'provenance.json',dict(snapshot=str(S),snapshot_sha256=sha(S),captured_at=s['captured_at'],raw_modified=False,database_modified=False,selection='received_at >= session.start and < end; device timestamps for closed minute bins'))
 for file,digest in protocol['hashes'].items():assert sha(file)==digest
 print(m[m.scope=='common'].to_string(index=False));print(json.dumps(q,indent=2));print(decision)
if __name__=='__main__':run()
