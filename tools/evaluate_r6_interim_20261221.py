"""Read-only snapshot audit and frozen-model evaluation; never fit or change live state."""
import os,sys,json,hashlib,copy
from pathlib import Path
os.environ.setdefault('OMP_NUM_THREADS','1')
sys.path[:0]=['tools','ai']
import numpy as np,pandas as pd,joblib
from threadpoolctl import threadpool_limits
from audit_w08 import normalized,quality,write
from build_ai_dataset import build
from smart_green_ai.light_features import augment_minutes
from smart_green_ai.features import supervised
from study_history_vpd_20261221 import rows as make_rows,score

P=Path('artifacts/w11-r6-interim-20261221')
S=P/'database-snapshot.json'
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run():
 assert not (P/'protocol.json').exists(), 'Use a new output directory for a new snapshot/evaluation'
 models=sorted(Path('artifacts/history-vpd-20261221').glob('*-R4.joblib'));assert len(models)==16
 inputs={str(p):digest(p) for p in [S,*models,Path('tools/evaluate_r6_interim_20261221.py')]}
 protocol=dict(status='interim conditional evaluation; not W12',snapshot_sha256=digest(S),fit=False,models=[str(p) for p in models],model_selection=False,primary_cohort='common timestamps with complete 60-minute history; also report each history all and extra15',quality='Existing pipeline closed UTC-minute medians; no interpolation; exclude invalid sensors/outside calibration ADC<979, clock/storage faults and boot boundaries. No exclusions chosen from model errors.',watering='No watering in R6 per user. DB history_complete=false. Conditional analysis assumes no unlogged intervention; reconciliation pending. Pre-session time uncertain 09–10h20Dec; evaluate 09:00, DB09:30:44 and10:00, not fit/select on these.',horizons=[30,60],outcome='Measured future labels wholly before snapshot cutoff, no inference of unobserved future',success='Report MAE/RMSE/Bias/skill for every fixed model; no promotion based on this one interim dry-down. Original development gate remains unchanged.',source_hashes=inputs,can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=False)
 write(P/'protocol.json',protocol);ph=digest(P/'protocol.json')
 s=json.loads(S.read_text());d=json.loads(s['session']['document']);raw=s['telemetry'];f=pd.DataFrame(raw);rr=[normalized(x) for x in raw]
 assert d['name'].lower()=='w11-r6' and s['ai_commands_enabled']=='false'
 assert all(x['calibration_id']=='soil-2511-979' and x['data_origin']=='real' for x in rr)
 assert not d['events'] and not d['unknown_intervals']
 q=quality(rr);t=pd.to_datetime(f.measured_at,utc=True);received=pd.to_datetime(f.received_at,utc=True);dt=t.diff().dt.total_seconds();same=f.boot_id.eq(f.boot_id.shift());seq=f.sample_seq.diff();jump=f.soil_pct.diff().abs()
 assert q['duplicate_identity']==0 and not q['timestamp']['backwards']
 q.update(active=bool(s['session']['active']),start=d['start'],cutoff=s['analysis_end'],duration_seconds=(pd.Timestamp(s['analysis_end'])-pd.Timestamp(d['start'])).total_seconds(),database_history_complete=d['history_complete'],previous_watering_db=d['last_watered_at_before_start'],sequence_missing=int(seq.sub(1).clip(lower=0).where(same,0).sum()),sequence_backwards=int((same&seq.le(0)).sum()),uptime_decreases=int((same&f.uptime_ms.diff().lt(0)).sum()),interval_min=float(dt.min()),interval_max=float(dt.max()),delay_seconds=(received-t).agg(['min','median','max']).to_dict(),soil_step_max=float(jump.max()),soil_steps_gt3=int(jump.gt(3).sum()),first_soil=float(f.soil_pct.iloc[0]),last_soil=float(f.soil_pct.iloc[-1]),mode_counts=f['mode'].value_counts().to_dict(),fault_counts={k:int(f[k].sum()) for k in ['clock_fault','storage_fault']},clock_not_ready=int((~f.clock_ready.astype(bool)).sum()),pump_events=len(s['watering_events']),commands=len(s['commands']))
 (P/'telemetry-normalized.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rr))
 j=dict(schema_version=1,device_id='garden-01',calibration_id=d['calibration_id'],data_origin='real',coverage_start=d['start'],coverage_end=s['analysis_end'],**{k:d[k] for k in ['history_complete','last_watered_at_before_start','events','unknown_intervals','observations','notes']})
 write(P/'journal-original-bounded.json',j)
 strict,sq=build(rr,j,as_of=s['analysis_end']);q['strict_db_windows']={str(h):len(supervised(strict,h)[0]) for h in [30,60]}
 j['history_complete']=True;j['notes']='CONDITIONAL interim review only: no watering confirmed; no other interventions assumed pending user reconciliation. DB untouched; prior watering09–10h is uncertain.'
 write(P/'journal-conditional.json',j)
 derived=copy.deepcopy(rr)
 for a,b in zip(derived,raw):
  if a['soil_raw']<979 or b['clock_fault'] or b['storage_fault'] or not b['clock_ready']:
   a['soil_valid']=False;a['soil_pct']=None
 base,bq=build(derived,j,as_of=s['analysis_end']);base=augment_minutes(base,derived);base.to_csv(P/'minutes-conditional.csv',index=False)
 q['minute_quality']=bq
 metrics=[];counts=[];scenario_times={'db093044':d['last_watered_at_before_start'],'early0900':'2026-12-20T02:00:00Z','late1000':'2026-12-20T03:00:00Z'}
 for scenario,last in scenario_times.items():
  minutes=base.copy();shift=(pd.Timestamp(d['last_watered_at_before_start'])-pd.Timestamp(last)).total_seconds()/60;minutes['minutes_since_water']+=shift
  for h in [30,60]:
   prepared={hist:make_rows(minutes,h,hist) for hist in [15,60]};common=prepared[60].index
   assert set(common).issubset(prepared[15].index)
   for hist,test in prepared.items():
    assert (test.label_time<pd.Timestamp(s['analysis_end']).floor('min')).all()
    assert (test.index-pd.Timedelta(minutes=hist)>=pd.Timestamp(d['start']).ceil('min')).all()
    pred=pd.DataFrame(dict(actual=test.target,persistence=test.soil_pct,label_time=test.label_time,minutes_since_water=test.minutes_since_water),index=test.index)
    for variant in ['control','vpd']:
     for kind in ['ridge','hgb']:
      b=joblib.load(P.parent/'history-vpd-20261221'/f'{kind}-{variant}-{hist}-{h}-R4.joblib')
      assert b['horizon']==h and b['history']==hist and b['can_trigger_pump'] is False
      pred[f'{kind}_{variant}']=np.clip(test.soil_pct+b['model'].predict(test[b['features']]),0,100)
    pred.to_csv(P/f'predictions-{scenario}-{hist}-{h}.csv')
    for cohort,z in [('all',pred),('common',pred.loc[common]),('extra15',pred.loc[pred.index.difference(common)])]:
     if not len(z):continue
     counts.append(dict(scenario=scenario,horizon=h,history=hist,cohort=cohort,n=len(z),first=str(z.index.min()),last=str(z.index.max())))
     # Time blocks are descriptive, never treated as independent cycles.
     for group,g in [('overall',z)]+list(z.groupby(((z.index-pd.Timestamp(d['start'])).total_seconds()//(6*3600)).astype(int))):
      pb=score(g.actual,g.persistence)
      for model in ['persistence','ridge_control','ridge_vpd','hgb_control','hgb_vpd']:
       m=score(g.actual,g[model]);m.update(scenario=scenario,horizon=h,history=hist,cohort=cohort,block=str(group),model=model,skill_pct=100*(1-m['mae']/pb['mae']) if pb['mae'] else None);metrics.append(m)
 pd.DataFrame(metrics).to_csv(P/'metrics.csv',index=False);pd.DataFrame(counts).to_csv(P/'window-counts.csv',index=False);write(P/'quality.json',q)
 assert all(digest(p)==v for p,v in inputs.items()) and digest(P/'protocol.json')==ph
 write(P/'completion.json',dict(fits=0,raw_unchanged=True,frozen_models_unchanged=True,production_changed=False,can_trigger_pump=False,conditional_history=True,independent_W12=False))
 print(json.dumps({k:q[k] for k in ['rows','duration_seconds','adc_zero','invalid_soil','sequence_missing','soil_step_max','first_soil','last_soil','strict_db_windows','minute_quality']},indent=2))
 print(pd.DataFrame(metrics).query("scenario=='db093044' and cohort=='common' and block=='overall'")[['horizon','history','model','n','mae','rmse','bias','skill_pct']].to_string(index=False))
if __name__=='__main__':
 with threadpool_limits(limits=1):run()
