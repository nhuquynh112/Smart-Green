"""Offline audit from preserved R3 snapshot and verified close readback. No DB writes."""
import sys,json,hashlib,zipfile
from pathlib import Path
import pandas as pd
sys.path[:0]=['tools','ai']
from audit_w08 import normalized
from build_ai_dataset import build
from smart_green_ai.features import supervised
P=Path('datasets/w11-r3');I=Path('artifacts/w11-r3-inspection')
def write(name,obj): (P/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str)+'\n')
def run():
 P.mkdir(exist_ok=True);assert not (P/'quality.json').exists()
 source=I/'snapshot-20261204T133805Z.json';snap=json.loads(source.read_text());session=json.loads((I/'after-close.json').read_text());doc=json.loads(session['document']);assert session['active']==0 and session['revision']==4
 raw=[r for r in snap['telemetry'] if pd.Timestamp(doc['start'])<=pd.Timestamp(r['measured_at'])<pd.Timestamp(doc['end'])]
 rows=[normalized(r) for r in raw];f=pd.DataFrame(raw);f['measured_at']=pd.to_datetime(f.measured_at,utc=True);f=f.sort_values('measured_at').reset_index(drop=True)
 for name,r in [('telemetry-raw.jsonl',raw),('telemetry.jsonl',rows)]: (P/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in r))
 write('session.json',session);write('revisions-before-close.json',snap['revisions'])
 j=dict(schema_version=1,device_id=session['device_id'],calibration_id=doc['calibration_id'],data_origin='real',coverage_start=doc['start'],coverage_end=doc['end'],**{k:doc[k] for k in ['history_complete','last_watered_at_before_start','events','unknown_intervals','observations','notes']})
 write('journal-original.json',j);strict,sq=build(rows,j,as_of=doc['end']);strict.to_csv(P/'minutes-strict.csv',index=False)
 # Sensor-only diagnostics deliberately do not manufacture water-age features.
 f['minute']=f.measured_at.dt.floor('min');grid=pd.DataFrame(index=pd.date_range(pd.Timestamp(doc['start']).tz_convert('UTC').floor('min'),pd.Timestamp(doc['end']).tz_convert('UTC').floor('min')-pd.Timedelta(minutes=1),freq='min'))
 for t,g in f.groupby('minute'):
  valid=bool(g.soil_valid.all() and g.air_valid.all() and not g.pump_running.any())
  grid.loc[t,'soil_pct']=g.soil_pct.median() if valid else float('nan');grid.loc[t,'sample_count']=len(g)
 grid['reason']='valid_sensor_only'
 grid.loc[grid.soil_pct.isna(),'reason']='invalid_or_missing_sensor'
 grid.loc[grid.index<pd.Timestamp(doc['start']),'reason']='partial_first_minute'
 # Explicit conservative guard, not a claim about measured recovery time.
 guard_start=pd.Timestamp('2026-12-04T09:13Z');guard_end=pd.Timestamp('2026-12-04T09:42Z')
 grid.loc[(grid.index>=guard_start)&(grid.index<guard_end),'reason']='wire_fault_and_10min_recovery_guard'
 grid.loc[grid.reason.ne('valid_sensor_only'),'soil_pct']=float('nan');grid.index.name='timestamp';grid.to_csv(P/'minutes-sensor-only.csv')
 counts=[]
 for h in [30,60]:
  ledger=[]
  for t in grid.index:
   a=t-pd.Timedelta(minutes=15);b=t+pd.Timedelta(minutes=h)
   if a<grid.index.min() or b>grid.index.max():why='boundary'
   elif grid.loc[a:b].soil_pct.isna().any():why='fault_guard_or_missing'
   else:why='sensor_only_eligible_not_full_ai'
   ledger.append(dict(timestamp=t.isoformat(),label_time=b.isoformat(),reason=why))
  l=pd.DataFrame(ledger);l.to_csv(P/f'window-ledger-{h}.csv',index=False)
  eligible=l.reason.eq('sensor_only_eligible_not_full_ai');assert not (((pd.to_datetime(l.loc[eligible].timestamp)-pd.Timedelta(minutes=15))<guard_end)&(pd.to_datetime(l.loc[eligible].label_time)>=guard_start)).any()
  counts.append(dict(horizon=h,strict_ai=len(supervised(strict,h)[0]),sensor_only=int(eligible.sum()),exclusions=l.reason.value_counts().to_dict()))
 dt=f.measured_at.diff().dt.total_seconds();bad=~f.soil_valid|f.soil_raw.eq(0)
 q=dict(samples=len(f),first=str(f.measured_at.min()),last=str(f.measured_at.max()),session_duration_seconds=(pd.Timestamp(doc['end'])-pd.Timestamp(doc['start'])).total_seconds(),observed_span_seconds=(f.measured_at.max()-f.measured_at.min()).total_seconds(),invalid_soil_samples=int(bad.sum()),invalid_soil_pct=float(bad.mean()*100),median_interval_seconds=float(dt.median()),gaps_over_90_seconds=int(dt.gt(90).sum()),duplicate_boot_seq=int(f.duplicated(['boot_id','sample_seq']).sum()),boots=int(f.boot_id.nunique()),pump_on_samples=int(f.pump_running.sum()),water_history_before_session=None,strict_minute_quality=sq,window_counts=counts,recovery_guard_end=str(guard_end),database_reconnect='unavailable; no new live DB verification this turn')
 write('quality.json',q)
 write('provenance.json',dict(snapshot=str(source),snapshot_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),snapshot_at=snap['captured_at'],close_readback=str(I/'after-close.json'),raw_modified=False,history_complete_changed=False,selection='Snapshot captured after final sample; filter measured_at to confirmed session interval. Not a fresh DB export.',event_tables='Not captured in original snapshot; unavailable while PostgreSQL offline. Pump-off samples do not prove absence of every short pump event.',user_confirmation='No watering during R3, ended 19:00 Dec4, touched wiring only. Exact handling time and prior watering remain unknown.',prospective_validation=False,reason='No verified pre-R3 freeze for the new candidate; prior watering missing; no watering cycle during R3.',can_trigger_pump=False))
 print(json.dumps(q,indent=2,default=str))
if __name__=='__main__':run()
