"""Reproducible offline audit from a read-only DB snapshot; never modifies source data."""
import argparse, collections, copy, hashlib, json, sys, zipfile
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ai'))
from build_ai_dataset import build
from smart_green_ai.features import supervised
from smart_green_ai.light_features import augment_minutes, light_supervised


def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,default=str,allow_nan=False)+'\n')
def stamp(x):return pd.Timestamp(x)
def normalized(r):
    keys=['device_id','boot_id','sample_seq','uptime_ms','calibration_id','data_origin','received_at','soil_raw','soil_pct','soil_valid','temperature_c','humidity_pct','air_valid','light_raw','light_lux','tank_ok']
    return {**{k:r.get(k) for k in keys},'timestamp':r.get('measured_at'),'pump_on':r.get('pump_running')}
def jsonlines(p):return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
def quality(rows):
    result={'rows':len(rows),'boots':dict(collections.Counter(r['boot_id'] for r in rows)), 'calibrations':dict(collections.Counter(r['calibration_id'] for r in rows)),
      'duplicate_identity':len(rows)-len({(r['device_id'],r['boot_id'],r['sample_seq']) for r in rows}),
      'invalid_soil':sum(not r['soil_valid'] for r in rows),'invalid_air':sum(not r['air_valid'] for r in rows),
      'adc_zero':sum(r['soil_raw']==0 for r in rows),'soil_below_wet979':sum(r['soil_raw'] is not None and r['soil_raw']<979 for r in rows),
      'light_saturated':sum(r.get('light_raw')==4095 for r in rows),'pump_on_samples':sum(bool(r['pump_on']) for r in rows)}
    for field in ['received_at','timestamp']:
      values=[stamp(r[field]) for r in rows if r.get(field)];diff=[(b-a).total_seconds() for a,b in zip(values,values[1:])]
      result[field]={'first':str(min(values)) if values else None,'last':str(max(values)) if values else None,'missing':len(rows)-len(values),'duplicates':len(values)-len(set(values)),'backwards':sum(d<0 for d in diff),'interval_median':float(pd.Series(diff).median()) if diff else None,'gaps_over90':[{'after':str(a),'before':str(b),'seconds':(b-a).total_seconds()} for a,b in zip(values,values[1:]) if (b-a).total_seconds()>90]}
    result['ranges']={}
    for field in ['soil_pct','soil_raw','temperature_c','humidity_pct','light_raw']:
      v=[r[field] for r in rows if r.get(field) is not None]
      result['ranges'][field]={'min':min(v) if v else None,'max':max(v) if v else None,'missing':len(rows)-len(v)}
    result['soil_jumps_over20pp']=[{'at':b['received_at'],'previous':a['soil_pct'],'current':b['soil_pct']} for a,b in zip(rows,rows[1:]) if a.get('soil_pct') is not None and b.get('soil_pct') is not None and abs(b['soil_pct']-a['soil_pct'])>20]
    return result

def run(snapshot,out,confirm):
    out.mkdir(parents=True,exist_ok=False);snap=json.loads(snapshot.read_text());results={}
    sources={'W01':('artifacts/session-2026-11-11','telemetry.jsonl','watering-journal.json'),'W02':('artifacts/session-w02-2026-11-12','telemetry.jsonl','watering-journal.json'),'W03':('artifacts/session-w03-2026-11-13','telemetry-session.jsonl','watering-journal.json'),'W04':('artifacts/session-w04-2026-11-14','telemetry.jsonl','watering-journal.json'),'W05':('artifacts/session-w05-2026-11-15','telemetry.jsonl','journal-reviewed.json'),'W06':('datasets/w06','telemetry.jsonl','journal.json'),'W07':('datasets/w07','telemetry.jsonl','journal.json')}
    dbidx={(r['device_id'],r['boot_id'],r['sample_seq']):r for r in snap['telemetry']}
    for s in snap['collection_sessions']:
      d=json.loads(s['document'])
      if d['name'].lower() not in ('w08','w08-r1'):continue
      name=d['name'].upper();folder=Path('datasets')/name.lower();folder.mkdir(parents=True,exist_ok=False)
      rows=sorted([r for r in snap['telemetry'] if r['data_origin']=='real' and stamp(d['start'])<=stamp(r['received_at'])<stamp(d['end'])],key=lambda x:stamp(x['received_at']))
      telemetry=[normalized(r) for r in rows]
      (folder/'telemetry.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in telemetry))
      write(folder/'session.json',dict(session_id=s['session_id'],revision=s['revision'],active=s['active'],**d))
      j=dict(schema_version=1,device_id=s['device_id'],calibration_id=d['calibration_id'],data_origin='real',coverage_start=d['start'],coverage_end=d['end'],history_complete=d['history_complete'],last_watered_at_before_start=d['last_watered_at_before_start'],events=d['events'],unknown_intervals=d['unknown_intervals'],observations=d.get('observations',[]),notes=d['notes'])
      write(folder/'journal.json',j)
      reviewed=copy.deepcopy(j)
      if name=='W08-R1' and confirm:
        reviewed['history_complete']=True
        reviewed['notes']='Derived review only: user confirmed last watering and no further intervention; saved DB history_complete remains false. See user-confirmation.json.'
      write(folder/'journal-reviewed.json',reviewed)
      write(folder/'user-confirmation.json',{'date':'2026-11-24','source':'user conversation','statement':'đó là lần tưới cuối cùng sau đó để yên k đụng gì nuewax hết','context':'User reports R1 previous watering ended 13:16:45; watering 15:57:35–15:58:09 ~20 mL, then left untouched. Exact repair before R1 unspecified.','database_updated':False})
      events=[e for e in snap['watering_events'] if pd.Timestamp(e['started_at'],unit='s',tz='UTC')<stamp(d['end']) and pd.Timestamp(e.get('ended_at') or e['started_at'],unit='s',tz='UTC')>=stamp(d['start'])]
      commands=[c for c in snap['commands'] if stamp(d['start']).timestamp()<=c['issued_at']<stamp(d['end']).timestamp()]
      write(folder/'device-events.json',{'watering_events':events,'commands':commands})
      write(folder/'provenance.json',{'snapshot_sha256':hashlib.sha256(snapshot.read_bytes()).hexdigest(),'captured_at':snap['captured_at'],'selection':'received_at >= start and < end; garden-01 real','raw_modified':False,'database_history_complete':d['history_complete'],'derived_history_review':name=='W08-R1' and confirm})
      sources[name]=(str(folder),'telemetry.jsonl','journal-reviewed.json')
    for name,(base,raw,journal) in sources.items():
      p=Path(base)/raw;jp=Path(base)/journal;rows=jsonlines(p);j=json.loads(jp.read_text())
      rows=[r for r in rows if stamp(j['coverage_start'])<=stamp(r['received_at'])<stamp(j['coverage_end'])]
      rows.sort(key=lambda r:stamp(r['received_at']))
      q=quality(rows);q['duration_seconds']=(stamp(j['coverage_end'])-stamp(j['coverage_start'])).total_seconds();q['history_complete']=j['history_complete'];q['previous_watering']=j.get('last_watered_at_before_start')
      q['input_sha256']={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in [p,jp]}
      missing=0;mismatch=0
      for r in rows:
        db=dbidx.get((r['device_id'],r['boot_id'],r['sample_seq']))
        if not db:missing+=1
        elif any(db.get(k)!=r.get(k) for k in ['soil_raw','soil_pct','temperature_c','humidity_pct','light_raw']):mismatch+=1
      q['database_comparison']={'identities_missing_from_snapshot':missing,'sensor_value_mismatches':mismatch}
      derived=copy.deepcopy(rows)
      # Conservative calibration-domain exclusion for study only; never relabel raw samples.
      for r in derived:
        if r.get('soil_raw') is not None and r['soil_raw']<979:r['soil_valid']=False;r['soil_pct']=None
      minutes,bq=build(derived,j,as_of=j['coverage_end']);minutes=augment_minutes(minutes,derived)
      q['minute_quality']=bq;q['windows']={}
      for h in (30,60):
        a,_=supervised(minutes,h);b,_=light_supervised(minutes,h);c,_=light_supervised(minutes,h,exclude_saturated=True)
        q['windows'][str(h)]={'control':len(a),'light':len(b),'light_no_saturation':len(c)}
      q['ai_eligible']=name!='W08' and j['history_complete'] and any(x['control'] for x in q['windows'].values())
      q['disposition']='Quarantine W08: recurring soil faults, unknown prior watering, incomplete review' if name=='W08' else 'Derived reviewed analysis; no automatic model promotion'
      minutes.to_csv(out/f'{name}-minutes.csv',index=False);write(out/f'{name}-quality.json',q);results[name]=q
      if name.startswith('W08'):write(Path(base)/'quality.json',q)
    write(out/'summary.json',results)
    for name in ['w08','w08-r1']:
      folder=Path('datasets')/name
      manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir()) if p.is_file()}
      write(folder/'manifest.json',manifest)
      with zipfile.ZipFile(out/(name+'-backup.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        for p in folder.iterdir():z.write(p,p.name)
    print(json.dumps({s:{'rows':q['rows'],'windows':q['windows'],'invalid_soil':q['invalid_soil'],'below_wet':q['soil_below_wet979']} for s,q in results.items()},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--confirmed-r1-history',action='store_true');a=p.parse_args();run(a.snapshot,a.output,a.confirmed_r1_history)
