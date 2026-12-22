"""Offline W09 audit and development diagnostics; no training or production writes."""
import argparse,copy,csv,hashlib,json,sys,collections
from pathlib import Path
import pandas as pd
import numpy as np
import joblib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ai'))
from audit_w08 import normalized,quality,write
from build_ai_dataset import build
from smart_green_ai.features import FEATURES,supervised
from smart_green_ai.light_features import augment_minutes,light_supervised,FEATURES_WITH_LIGHT
from smart_green_ai.delta_experiment import predict_delta
from smart_green_ai.final_experiment import score

def run(snapshot,out):
 out.mkdir(parents=True,exist_ok=False)
 snap=json.loads(snapshot.read_text());session=snap['session'];doc=json.loads(session['document']);rows=snap['telemetry']
 assert not session['active'] and doc['end']
 # Lock role BEFORE evaluating outcomes. W09 is continuation of the R1 last watering.
 protocol={'role':'development_training_candidate_not_independent_holdout','cycle_id':'garden-01-water-ended-20261124T085809Z','same_cycle_as':'W08-R1 after last watering','model_fit_performed':False,'model_selection_performed':False,'production_changed':False,'future_split':{'W10':'new-cycle training','W11':'new-cycle validation','W12':'prospective test after freeze'},'can_trigger_pump':False,'snapshot_sha256':hashlib.sha256(snapshot.read_bytes()).hexdigest()}
 write(out/'protocol.json',protocol)
 write(out/'session.json',session)
 (out/'telemetry-raw.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
 norm=[normalized(r) for r in rows]
 (out/'telemetry.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in norm))
 journal=dict(schema_version=1,device_id=session['device_id'],calibration_id=doc['calibration_id'],data_origin='real',coverage_start=doc['start'],coverage_end=doc['end'],history_complete=doc['history_complete'],last_watered_at_before_start=doc['last_watered_at_before_start'],events=doc['events'],unknown_intervals=doc['unknown_intervals'],observations=doc.get('observations',[]),notes=doc['notes'])
 write(out/'journal.json',journal);write(out/'revisions.json',snap['revisions'])
 start,end=pd.Timestamp(doc['start']),pd.Timestamp(doc['end'])
 pump=[r for r in snap['watering_events'] if pd.Timestamp(r['started_at'],unit='s',tz='UTC')<end and pd.Timestamp(r.get('ended_at') or r['started_at'],unit='s',tz='UTC')>=start]
 commands=[r for r in snap['commands'] if start.timestamp()<=r['issued_at']<end.timestamp()]
 write(out/'device-events.json',{'watering_events':pump,'commands':commands})
 q=quality(norm);q['duration_seconds']=(end-start).total_seconds();q['active_sessions']=snap['active_sessions'];q['first_sample']=norm[0];q['last_sample']=norm[-1];q['soil_change_pp']=norm[-1]['soil_pct']-norm[0]['soil_pct']
 q['mode_counts']=dict(collections.Counter(r['mode'] for r in rows));q['fault_counts']={k:sum(bool(r[k]) for r in rows) for k in ['clock_fault','storage_fault']};q['clock_not_ready']=sum(not r['clock_ready'] for r in rows)
 q['sequence_discontinuities']=[{'at':b['received_at'],'previous':a['sample_seq'],'current':b['sample_seq']} for a,b in zip(rows,rows[1:]) if a['boot_id']==b['boot_id'] and b['sample_seq']!=a['sample_seq']+1]
 q['uptime_decreases']=sum(b['uptime_ms']<a['uptime_ms'] for a,b in zip(rows,rows[1:]) if a['boot_id']==b['boot_id'])
 q['receive_delay_seconds']={'min':min((pd.Timestamp(r['received_at'])-pd.Timestamp(r['measured_at'])).total_seconds() for r in rows),'max':max((pd.Timestamp(r['received_at'])-pd.Timestamp(r['measured_at'])).total_seconds() for r in rows)}
 q['previous_sample_received_at']=snap['previous_sample'].get('received_at');q['network_failure_counter']={'first':rows[0]['payload'].get('telemetry_failures'),'last':rows[-1]['payload'].get('telemetry_failures'),'note':'Cumulative attempts; not a count of lost telemetry. Compare sequence and gaps.'}
 q['telemetry_overwrite_max']=max(r['telemetry_overwrites'] for r in rows)
 derived=copy.deepcopy(norm);excluded=[]
 for i,(r,raw) in enumerate(zip(derived,rows)):
  reasons=[]
  if not r['soil_valid'] or r['soil_pct'] is None:reasons.append('invalid_soil')
  if r['soil_raw'] is None or not 979<=r['soil_raw']<4045:reasons.append('soil_adc_outside_analysis_domain')
  if not raw['clock_ready'] or raw['clock_fault']:reasons.append('clock_invalid')
  if not raw['air_valid'] or not -40<=raw['temperature_c']<=85 or not 0<=raw['humidity_pct']<=100:reasons.append('invalid_air')
  if raw['pump_running']:reasons.append('pump_running')
  if reasons:r['soil_valid']=False;r['soil_pct']=None;excluded.append({'boot_id':r['boot_id'],'sample_seq':r['sample_seq'],'reasons':reasons})
 write(out/'excluded-records.json',excluded);q['valid_records_by_declared_rules']=len(rows)-len(excluded);q['valid_percent']=100*(len(rows)-len(excluded))/len(rows)
 minutes,bq=build(derived,journal,as_of=doc['end']);minutes=augment_minutes(minutes,derived);minutes.to_csv(out/'minutes.csv',index=False);q['minute_quality']=bq;q['windows']={}
 frozen=Path('artifacts/w08-final-20261124/frozen');lock=json.loads((frozen/'frozen.json').read_text())
 assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in {**lock['input_sha256'],**lock['models']}.items())
 metrics=[];bins=[];diag=[]
 for h in (30,60):
  control,_=supervised(minutes,h);common,_=light_supervised(minutes,h)
  q['windows'][str(h)]={'control':len(control),'light':len(common),'light_no_saturation':len(light_supervised(minutes,h,True)[0])}
  assert all((common.index-pd.Timedelta(minutes=15)>=start)&(common.label_time<end))
  pred=pd.DataFrame({'timestamp':common.index,'actual':common.target.to_numpy(),'current':common.soil_pct.to_numpy()})
  pred['persistence']=common.soil_pct.to_numpy();pred['linear_extrapolation_15min']=np.clip(common.soil_pct.to_numpy()+h*common.slope_15.to_numpy(),0,100)
  for variant,features in [('control',FEATURES),('light',FEATURES_WITH_LIGHT)]:
   for kind in ['ridge','random_forest','hist_gradient_boosting','linear_regression']:
    b=joblib.load(frozen/f'horizon-{h}/{kind}_{variant}.joblib');pred[kind+'_'+variant]=predict_delta(b['model'],common,features)
  baseline=score(pred.actual.to_numpy(),pred.persistence.to_numpy())
  for model in pred.columns[3:]:
   v=score(pred.actual.to_numpy(),pred[model].to_numpy());metrics.append({'horizon':h,'model':model,**v,'mae_improvement_pct':100*(baseline['mae']-v['mae'])/baseline['mae'],'rmse_improvement_pct':100*(baseline['rmse']-v['rmse'])/baseline['rmse']})
   for lo,hi in [(0,20),(20,30),(30,40),(40,60),(60,101)]:
    sub=pred[(pred.current>=lo)&(pred.current<hi)]
    if len(sub):bins.append({'horizon':h,'model':model,'soil_bin':f'{lo}..{hi}',**score(sub.actual.to_numpy(),sub[model].to_numpy())})
  fit=json.loads((frozen/f'horizon-{h}/fit.json').read_text())
  diag.append({'horizon':h,'outside_training_ranges':{k:int(((common[k]<v[0])|(common[k]>v[1])).sum()) for k,v in fit['ranges'].items()},'delta_target':{'min':float((common.target-common.soil_pct).min()),'max':float((common.target-common.soil_pct).max()),'mean':float((common.target-common.soil_pct).mean())}})
  pred.to_csv(out/f'development-predictions-{h}.csv',index=False)
 pd.DataFrame(metrics).to_csv(out/'development-metrics.csv',index=False);pd.DataFrame(bins).to_csv(out/'development-moisture-bins.csv',index=False);write(out/'development-diagnostics.json',diag)
 write(out/'quality.json',q)
 write(out/'provenance.json',{'snapshot_sha256':protocol['snapshot_sha256'],'captured_at':snap['captured_at'],'selection':'W09 received_at inclusive start/end; separate measured_at minute coverage validation','raw_database_modified':False,'history_source':'saved DB history_complete=true; user incident confirmation separately requested','SG_AI_COMMANDS_ENABLED':snap['ai_commands_enabled'],'frozen_models_sha256':lock['models']})
 print(json.dumps({'rows':q['rows'],'valid_percent':q['valid_percent'],'first_soil':norm[0]['soil_pct'],'last_soil':norm[-1]['soil_pct'],'ranges':q['ranges'],'windows':q['windows'],'faults':q['fault_counts'],'sequence_gaps':q['sequence_discontinuities'],'large_jumps':q['soil_jumps_over20pp'],'gaps':q['received_at']['gaps_over90'],'network_counter':q['network_failure_counter']},ensure_ascii=False,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.snapshot,a.output)
