"""Offline W11-R1 review; immutable snapshot, existing frozen candidates, no fit/deploy."""
import copy,json,sys,hashlib,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'ai')]
from audit_w08 import normalized,quality,write
from audit_w11 import verify_candidates,MODELS,sha
from build_ai_dataset import build
from smart_green_ai.features import supervised
from smart_green_ai.light_features import augment_minutes,light_supervised
from smart_green_ai.delta_experiment import predict_delta
from smart_green_ai.final_experiment import score

SNAP=Path('artifacts/w11-r1-audit-20261202/database-snapshot.json')
OUT=Path('datasets/w11-r1')
def run():
 manifest=verify_candidates(); snap=json.loads(SNAP.read_text()); s=snap['session'];d=json.loads(s['document']);raw=snap['telemetry']
 assert d['name'].lower()=='w11-r1' and not s['active'] and d['end']
 assert len(d['events'])==1 and d['events'][0]['volume_ml']==30
 OUT.mkdir(exist_ok=False); f=pd.DataFrame(raw);rows=[normalized(r) for r in raw]
 for name,data in [('telemetry-raw',raw),('telemetry',rows)]:
  (OUT/f'{name}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in data))
 write(OUT/'session.json',s);write(OUT/'revisions.json',snap['revisions']);write(OUT/'device-events.json',{k:snap[k] for k in ['commands','watering_events']})
 journal=dict(schema_version=1,device_id=s['device_id'],calibration_id=d['calibration_id'],data_origin='real',coverage_start=d['start'],coverage_end=d['end'],**{k:d[k] for k in ['history_complete','last_watered_at_before_start','events','unknown_intervals','observations','notes']})
 write(OUT/'journal-original.json',journal)
 reviewed=copy.deepcopy(journal);reviewed['history_complete']=True
 reviewed['events'][0]['started_at']='2026-12-01T12:02:45+00:00'
 reviewed['notes']='Derived review 2026-12-02: user confirmed no other actions; reported seconds mistaken and authorized documenting onset at soil rise. Start 19:02:45 UTC+07 is estimated from first responding sample, not exact physical watering time. Original DB unchanged. Prior watering remains unknown.'
 write(OUT/'journal-reviewed.json',reviewed)
 write(OUT/'user-evidence.json',dict(date='2026-12-02',confirmation='khong co lam gi nua het',timing='chac em ghi nham giay thoi; anh cu ghi nhan dung thoi gian khi tuoi thi do am tang nhe',original_start=d['events'][0]['started_at'],estimated_response_onset=reviewed['events'][0]['started_at'],previous_sample='2026-12-01T12:02:15+00:00',physical_onset_exact=False,volume_ml=30,database_modified=False))
 q=quality(rows);t=pd.to_datetime(f.measured_at,utc=True);dt=t.diff().dt.total_seconds()
 q.update(duration_seconds=(pd.Timestamp(d['end'])-pd.Timestamp(d['start'])).total_seconds(),sample_span_seconds=(t.iloc[-1]-t.iloc[0]).total_seconds(),active_sessions=len(snap['active_sessions']),database_history_complete=d['history_complete'],derived_review_complete=True,
 sequence_gaps=int(((f.sample_seq.diff()!=1)&f.boot_id.eq(f.boot_id.shift())).sum()),uptime_decreases=int((f.uptime_ms.diff()<0).sum()),clock_faults=int(f.clock_fault.sum()),storage_faults=int(f.storage_fault.sum()),clock_not_ready=int((~f.clock_ready.astype(bool)).sum()),interval_min=float(dt.min()),interval_max=float(dt.max()),mode_counts=f['mode'].value_counts().to_dict(),first_sample=rows[0],last_sample=rows[-1])
 f['delta_pp']=f.soil_pct.diff();changes=f.loc[f.delta_pp.abs()>3,['measured_at','soil_raw','soil_pct','delta_pp']];changes.to_csv(OUT/'suspect-changes.csv',index=False)
 strict,sq=build(rows,journal,as_of=d['end']);strict.to_csv(OUT/'minutes-original.csv',index=False)
 minutes,mq=build(rows,reviewed,as_of=d['end']);minutes=augment_minutes(minutes,rows);minutes.to_csv(OUT/'minutes-reviewed.csv',index=False)
 q['minute_quality']=mq;q['strict_minute_quality']=sq;metrics=[];counts=[]
 for h in (30,60):
  control,_=supervised(minutes,h);common,_=light_supervised(minutes,h);nosat,_=light_supervised(minutes,h,True)
  counts.append(dict(horizon=h,original_journal=len(supervised(strict,h)[0]),reviewed_control=len(control),reviewed_common=len(common),no_saturation=len(nosat)))
  # Every candidate uses identical rows. Additional no-saturation subset is sensitivity only.
  for scope,test in [('common',common),('no_saturation',nosat)]:
   assert not test.empty
   pred=pd.DataFrame(dict(timestamp=test.index,label_time=test.label_time.to_numpy(),actual=test.target.to_numpy(),current=test.soil_pct.to_numpy()))
   pred['persistence']=test.soil_pct.to_numpy();pred['linear_extrapolation_15min']=np.clip(test.soil_pct+h*test.slope_15,0,100).to_numpy()
   for variant in ['control','light']:
    for kind in ['ridge','random_forest','hist_gradient_boosting']:
     bundle=joblib.load(MODELS/f'horizon-{h}/{kind}_{variant}.joblib');meta=bundle['metadata'];assert meta['can_trigger_pump'] is False
     pred[f'{kind}_{variant}']=predict_delta(bundle['model'],test,meta['features'])
   base=score(pred.actual.to_numpy(),pred.persistence.to_numpy())
   for model in pred.columns[4:]:
    v=score(pred.actual.to_numpy(),pred[model].to_numpy());metrics.append(dict(horizon=h,scope=scope,model=model,**v,mae_skill_pct=100*(1-v['mae']/base['mae'])))
   pred.to_csv(OUT/f'predictions-{h}-{scope}.csv',index=False)
  ledger=[];grid=minutes.copy();grid.index=pd.to_datetime(grid.timestamp,utc=True)
  for at in grid.index:
   a,b=at-pd.Timedelta(minutes=15),at+pd.Timedelta(minutes=h)
   if a<grid.index.min() or b>grid.index.max(): reason='boundary'
   else:
    why=grid.loc[a:b].excluded_reason.fillna('').str.cat(sep=';')
    if 'unknown_previous_watering' in why:reason='unknown_previous_watering'
    elif 'watering_minute' in why:reason='watering'
    elif at not in common.index:reason='other_invalid'
    else:reason='eligible'
   ledger.append(dict(timestamp=at.isoformat(),label_time=b.isoformat(),reason=reason))
  ledger=pd.DataFrame(ledger);assert int(ledger.reason.eq('eligible').sum())==len(common);ledger.to_csv(OUT/f'window-ledger-{h}.csv',index=False)
 q['window_counts']=counts;write(OUT/'quality.json',q);pd.DataFrame(counts).to_csv(OUT/'window-counts.csv',index=False);pd.DataFrame(metrics).to_csv(OUT/'metrics.csv',index=False)
 write(OUT/'protocol.json',dict(role='additional_validation_not_final_test',fit_performed=False,can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=snap['ai_commands_enabled'],production_model='Persistence',prior_watering_unknown=True,soil_unit='relative calibrated percent; not VWC',history_minutes=15,horizons=[30,60],no_interpolation=True,pre_water_jump='16:36:44 -5.81 pp; user reports no action; unresolved cause; prewatering excluded for unknown prior history',start_uncertainty='13 seconds earlier than original diary; both times fall in same minute; estimated sensor response onset only',selection='No automatic promotion; W12 remains untouched',review_source='user confirmation; derived journal only; DB history_complete remains false'))
 write(OUT/'provenance.json',dict(snapshot=str(SNAP),sha256=sha(SNAP),captured_at=snap['captured_at'],raw_modified=False,database_modified=False,selection='received_at >= start and < end; device timestamps for minute bins'))
 write(OUT/'candidate-manifest.json',manifest);assert verify_candidates()==manifest
 print(json.dumps(dict(quality=q,metrics=metrics),indent=2,default=str))
if __name__=='__main__':run()
