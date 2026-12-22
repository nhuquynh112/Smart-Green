"""Offline W10 evidence export. Raw samples unchanged; conservative QC precedes models."""
import argparse, copy, hashlib, json, os
from pathlib import Path
import numpy as np
import pandas as pd
from audit_w08 import normalized, quality, write
from build_ai_dataset import build
from smart_green_ai.features import supervised
from smart_green_ai.light_features import augment_minutes, light_supervised

CUT = pd.Timestamp('2026-11-28T12:13:00Z')

def conservative_minutes(minutes):
    result = minutes.copy()
    times = pd.to_datetime(result.timestamp, utc=True)
    mask = (times >= CUT) | (times < pd.Timestamp('2026-11-28T09:02Z'))
    result.loc[mask, 'soil_pct'] = np.nan
    result.loc[mask, 'excluded_reason'] = 'quarantine_from_first_detected_fault_pending_physical_verification'
    return result

def run(source, out):
    out.mkdir(parents=True, exist_ok=False)
    snap = json.loads(source.read_text()); session = snap['session']; doc = json.loads(session['document']); raw = snap['telemetry']
    assert session['active'] == 0 and doc['end'] and doc['history_complete']
    assert pd.Timestamp(doc['start']) == pd.Timestamp('2026-11-28T03:44:01Z')
    assert pd.Timestamp(doc['end']) == pd.Timestamp('2026-11-29T03:45:34Z')
    rows = [normalized(r) for r in raw]
    for name, values in [('telemetry-raw',raw),('telemetry',rows)]:
        (out/(name+'.jsonl')).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in values))
    write(out/'session.json',session); write(out/'revisions.json',snap['revisions'])
    journal = dict(schema_version=1, device_id=session['device_id'], calibration_id=doc['calibration_id'],data_origin='real',coverage_start=doc['start'],coverage_end=doc['end'],**{k:doc[k] for k in ['history_complete','last_watered_at_before_start','events','unknown_intervals','observations','notes']})
    write(out/'journal.json',journal)
    start,end = pd.Timestamp(doc['start']),pd.Timestamp(doc['end'])
    events = [r for r in snap['watering_events'] if r['started_at'] < end.timestamp() and (r.get('ended_at') or r['started_at']) >= start.timestamp()]
    commands = [r for r in snap['commands'] if start.timestamp()<=r['issued_at']<end.timestamp()]
    write(out/'device-events.json',dict(watering_events=events,commands=commands))
    q = quality(rows); frame = pd.DataFrame(raw); times = pd.to_datetime(frame.measured_at,utc=True)
    frame['delta_pp'] = frame.soil_pct.diff()
    write(out/'suspect-changes.json',frame.loc[frame.delta_pp.abs()>3,['measured_at','received_at','soil_raw','soil_pct','delta_pp']].to_dict('records'))
    q.update(duration_seconds=(end-start).total_seconds(),history_complete=doc['history_complete'],active_sessions=snap['active_sessions'],first_sample=rows[0],last_sample=rows[-1],mode_counts=frame['mode'].value_counts().to_dict(),fault_counts={k:int(frame[k].sum()) for k in ['clock_fault','storage_fault']},clock_not_ready=int((~frame.clock_ready.astype(bool)).sum()),sequence_gaps=int(((frame.sample_seq.diff()!=1)&(frame.boot_id==frame.boot_id.shift())).sum()),uptime_decreases=int(((frame.uptime_ms.diff()<0)&(frame.boot_id==frame.boot_id.shift())).sum()))
    expected=np.clip((2511-frame.soil_raw)*100/1532,0,100)
    q['adc_conversion_max_error_pp']=float((frame.soil_pct-expected).abs().max())
    derived=copy.deepcopy(rows);excluded=[]
    for r in derived:
        reason=[]
        if not r['soil_valid']: reason.append('invalid_soil')
        if r['soil_raw'] is None or not 979<=r['soil_raw']<4045:reason.append('outside_analysis_adc_domain')
        if reason:
            r['soil_valid']=False;r['soil_pct']=None
            excluded.append(dict(timestamp=r['timestamp'],sample_seq=r['sample_seq'],reasons=reason))
    write(out/'excluded-records.json',excluded)
    reviewed=copy.deepcopy(journal)
    reviewed['last_watered_at_before_start']='2026-11-24T08:58:09Z'
    reviewed['notes'] += '\nDerived review: user confirmed on 29/11 that no watering occurred after W08-R1 24/11 15:58:09 until W10 watering. Raw DB unchanged.'
    write(out/'journal-reviewed.json',reviewed)
    minutes,bq=build(derived,reviewed,as_of=doc['end']);minutes=augment_minutes(minutes,derived)
    safe=conservative_minutes(minutes)
    minutes.to_csv(out/'minutes-technical.csv',index=False);safe.to_csv(out/'minutes-conservative.csv',index=False)
    q['minute_quality']=bq;q['technical_valid_records']=len(rows)-len(excluded);q['technical_valid_percent']=100*q['technical_valid_records']/len(rows)
    q['quarantined_raw_records']=int((times>=CUT).sum())
    q['candidate_raw_records_after_known_watering_before_fault']=int(((times>=pd.Timestamp('2026-11-28T09:02Z'))&(times<CUT)).sum())
    q['candidate_percent_of_all_raw']=100*q['candidate_raw_records_after_known_watering_before_fault']/len(rows)
    q['windows']={}
    for name,m in [('technical',minutes),('conservative',safe)]:
        q['windows'][name]={str(h):dict(control=len(supervised(m,h)[0]),light=len(light_supervised(m,h)[0]),light_no_saturation=len(light_supervised(m,h,True)[0])) for h in [30,60]}
    write(out/'quality.json',q)
    write(out/'protocol.json',dict(role='development_training_candidate',cycle='C4-W10-water-20261128T090159Z',cutoff=str(CUT),quarantine='First detected ADC-zero minute through session end; recovery is not proof of restored physical accuracy. Includes unexplained later jumps. Sensitivity counts only for technical remainder.',unknown_prior_water_in_original_db=True,prior_water_confirmed_by_user='2026-11-24T08:58:09Z',raw_modified=False,no_interpolation=True,can_trigger_pump=False,production_changed=False))
    write(out/'provenance.json',dict(snapshot_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),captured_at=snap['captured_at'],selection='received_at >= start and < end; measured_at for minute bins',SG_AI_COMMANDS_ENABLED=snap['ai_commands_enabled'],source='PostgreSQL repeatable-read read-only transaction',database_modified=False))
    os.environ.setdefault('MPLCONFIGDIR','/tmp/sg-mpl')
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as md
    local=times.dt.tz_convert('Asia/Ho_Chi_Minh')
    for name,zoom in [('sensor-quality',False),('adc-incident',True)]:
        fig,axes=plt.subplots(2,1,figsize=(12,6),sharex=True)
        for ax,col,label in zip(axes,['soil_pct','soil_raw'],['Soil (%)','Soil ADC']):
            ax.plot(local,frame[col],lw=.7);ax.set_ylabel(label);ax.grid(alpha=.2)
            ax.axvline(pd.Timestamp('2026-11-28T09:01:26Z').tz_convert(local.dt.tz),color='blue',ls='--',label='Hand watering 20 mL')
            ax.axvspan(CUT.tz_convert(local.dt.tz),local.iloc[-1],color='orange',alpha=.15,label='Quarantine (cause unresolved)')
        if zoom:axes[-1].set_xlim(pd.Timestamp('2026-11-28T19:00+07:00'),pd.Timestamp('2026-11-28T19:30+07:00'))
        axes[0].legend();axes[-1].xaxis.set_major_formatter(md.DateFormatter('%d/%m %H:%M',tz=local.dt.tz));axes[-1].set_xlabel('Vietnam UTC+07');fig.tight_layout();fig.savefig(out/(name+'.png'),dpi=150);plt.close(fig)
    print(json.dumps(q['windows'],indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.snapshot,a.output)
