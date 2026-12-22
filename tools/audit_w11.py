"""Read-only-snapshot W11 audit and frozen-candidate diagnostics; never fit or deploy.

The original DB journal is unreviewed. Diagnostic windows are explicitly conditional
on the reported watering being complete, and cannot authorize model selection.
"""
import argparse, copy, hashlib, json, os, sys, shutil, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'ai'), str(Path(__file__).resolve().parent)]
from audit_w08 import normalized, quality, write
from build_ai_dataset import build
from smart_green_ai.features import supervised
from smart_green_ai.light_features import augment_minutes, light_supervised
from smart_green_ai.delta_experiment import predict_delta
from smart_green_ai.final_experiment import score

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT/'artifacts/w10-ai-20261129'
MOVE_START = pd.Timestamp('2026-11-30T15:12:00Z')
MOVE_END = pd.Timestamp('2026-11-30T15:24:00Z')
RECOVERY = pd.Timestamp('2026-11-30T09:28:00Z')
SEGMENTS = {'before_move_recovered': (RECOVERY,MOVE_START),
            'after_move_new_position': (MOVE_END,pd.Timestamp('2026-12-01T06:14:00Z'))}
KINDS = ['ridge','random_forest','hist_gradient_boosting']

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def local(t): return pd.Timestamp(t).tz_convert('Asia/Ho_Chi_Minh').isoformat()

def masked_segment(minutes, start, end):
    m = minutes.copy(); t = pd.to_datetime(m.timestamp,utc=True)
    m.loc[~((t>=start)&(t<end)), 'soil_pct'] = np.nan
    return m

def verify_candidates():
    manifest=json.loads((MODELS/'manifest.json').read_text())
    for group in ('models','inputs'):
        for path,digest in manifest[group].items():
            if sha(ROOT/path)!=digest: raise ValueError('W10 checksum mismatch: '+path)
    assert len(manifest['models'])==12
    for h in (30,60):
        fit=json.loads((MODELS/f'horizon-{h}/fit.json').read_text())
        assert pd.Timestamp(fit['last_label']) < pd.Timestamp('2026-11-30T06:05:49Z')
    return manifest

def bad_runs(frame, mask):
    groups=(mask!=mask.shift()).cumsum();out=[]
    for _,g in frame.loc[mask].groupby(groups):
        i,j=int(g.index[0]),int(g.index[-1])
        out.append(dict(first=local(g.measured_at.iloc[0]),last=local(g.measured_at.iloc[-1]),n=len(g),
          span_seconds=(pd.Timestamp(g.measured_at.iloc[-1])-pd.Timestamp(g.measured_at.iloc[0])).total_seconds(),
          previous=None if i==0 else frame.loc[i-1,['measured_at','soil_raw','soil_pct']].to_dict(),
          next=None if j==len(frame)-1 else frame.loc[j+1,['measured_at','soil_raw','soil_pct']].to_dict()))
    return out

def first_stable_block(frame, after):
    f=frame[pd.to_datetime(frame.measured_at,utc=True)>after].reset_index(drop=True)
    for i in range(len(f)-19):
        g=f.iloc[i:i+20]; v=g.soil_pct;tt=pd.to_datetime(g.measured_at,utc=True)
        if v.notna().all() and g.soil_valid.astype(bool).all() and tt.diff().dropna().max().total_seconds()<=45 and v.max()-v.min()<=2 and v.diff().abs().max()<=1:
            return dict(first=local(tt.iloc[0]),confirmed_at=local(tt.iloc[-1]),range_pp=float(v.max()-v.min()),max_step_pp=float(v.diff().abs().max()),rule='20 consecutive valid samples; gaps <=45s; range <=2pp; step <=1pp. Signal stability only, not physical accuracy.')
    return None

def window_ledger(minutes,h):
    """Disjoint exclusion reasons over all anchors in the closed minute grid.
    Global unreviewed history is reported separately from conditional QC counts.
    """
    m=minutes.copy();m.index=pd.to_datetime(m.timestamp,utc=True)
    out=[];lo,hi=m.index.min(),m.index.max()
    for t in m.index:
        a,b=t-pd.Timedelta(minutes=15),t+pd.Timedelta(minutes=h)
        if a<lo or b>hi: reason='incomplete_15min_history_or_horizon_boundary'
        else:
            support=m.loc[a:b];why=support.excluded_reason.fillna('').str.cat(sep=';')
            if 'unknown_previous_watering' in why:reason='unknown_pre_session_watering'
            elif 'watering_minute' in why:reason='crosses_watering'
            elif 'invalid_soil_sensor' in why:reason='adc_fault_in_history_or_target_path'
            elif 'missing_telemetry' in why:reason='missing_telemetry'
            elif (a<MOVE_END and b>=MOVE_START):reason='probe_movement_or_stabilization_guard'
            elif a<RECOVERY:reason='post_fault_stabilization_guard'
            elif not support[['soil_pct','temperature_c','humidity_pct','minutes_since_water','water_event_count']].notna().all().all():reason='other_invalid_support'
            else:reason='conditional_eligible'
        out.append(dict(timestamp=t.isoformat(),history_start=a.isoformat(),label_time=b.isoformat(),horizon=h,reason=reason))
    return pd.DataFrame(out)

def run(snapshot,output):
    manifest=verify_candidates() # Fail before export/scoring if prior candidates changed.
    output.mkdir(parents=True,exist_ok=False)
    snap=json.loads(snapshot.read_text());session=snap['session'];doc=json.loads(session['document']);raw=snap['telemetry']
    assert session['active']==0 and doc['end']=='2026-12-01T06:14:56+00:00'
    assert doc['start']=='2026-11-30T06:05:49+00:00' and doc['name'].lower()=='w11'
    assert len(doc['events'])==1 and doc['events'][0]['volume_ml'] is None
    rows=[normalized(x) for x in raw];f=pd.DataFrame(raw);times=pd.to_datetime(f.measured_at,utc=True)
    for name,values in [('telemetry-raw',raw),('telemetry',rows)]:
        (output/(name+'.jsonl')).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in values))
    write(output/'session.json',session);write(output/'revisions.json',snap['revisions'])
    write(output/'device-events.json',dict(commands=snap['commands'],watering_events=snap['watering_events']))
    journal=dict(schema_version=1,device_id=session['device_id'],calibration_id=doc['calibration_id'],data_origin='real',coverage_start=doc['start'],coverage_end=doc['end'],**{k:doc[k] for k in ['history_complete','last_watered_at_before_start','events','unknown_intervals','observations','notes']})
    write(output/'journal.json',journal)
    evidence=dict(date='2026-12-01',source='user conversation and W11 handoff',watering_volume_ml=None,prior_water=None,
        probe_movement='around 22:13 30/11/2026 UTC+07; physically moved to different location',
        fault_intervention='User answered khong to action during 15:38–16:17 ADC zero',
        full_history='Not confirmed: chose option 2 (other/unknown events), then answered bị lỗi hay sao ấy; do not infer complete history.',database_modified=False)
    write(output/'user-evidence.json',evidence)
    protocol=dict(role='validation_diagnostics_only_pending_review',can_trigger_pump=False,production_changed=False,fit_performed=False,
      strict_history_complete=journal['history_complete'],conditional_assumption='Only the recorded watering occurred. Unverified; cannot authorize selection.',
      volume_unknown=True,pre_session_history_unknown=True,position_compatibility_unverified=True,
      segments={k:[str(a),str(b)] for k,(a,b) in SEGMENTS.items()},
      pre_move_disposition='Recovered ADC after unhandled zero fault; physical correctness unverified; diagnostic only.',
      post_move_disposition='Retain and evaluate separately at new position; no claim of equivalence to original probe position.',
      stabilization_rule='Fixed 10min practical guard with 20-sample range/step diagnostics; chosen from signal evidence before model scoring, not optimized using residuals.',
      no_interpolation=True,history_minutes=15,horizons=[30,60],
      comparison='Same common light-available rows for all models; additional no-saturation sensitivity. Never pool positions for selection.',
      selection_gate='No model selection until watering history and physical segment validity reconciled; one compromised cycle cannot establish robustness.',
      candidate_manifest_sha256=sha(MODELS/'manifest.json'))
    write(output/'protocol.json',protocol)
    write(output/'candidate-manifest.json',manifest)
    q=quality(rows);q.update(duration_seconds=(pd.Timestamp(doc['end'])-pd.Timestamp(doc['start'])).total_seconds(),session_id=session['session_id'],revision=session['revision'],history_complete=doc['history_complete'],active_sessions=len(snap['active_sessions']))
    q['sequence_gaps']=int(((f.sample_seq.diff()!=1)&(f.boot_id==f.boot_id.shift())).sum())
    q['missing_internal_samples_by_sequence']=int(f.sample_seq.diff().sub(1).clip(lower=0).fillna(0).sum())
    q['internal_missing_rate_pct']=100*q['missing_internal_samples_by_sequence']/(len(f)+q['missing_internal_samples_by_sequence'])
    q['invalid_soil_pct']=100*q['invalid_soil']/len(f)
    q['uptime_decreases']=int(((f.uptime_ms.diff()<0)&(f.boot_id==f.boot_id.shift())).sum())
    q['mode_counts']=f['mode'].value_counts().to_dict();q['fault_counts']={k:int(f[k].sum()) for k in ['clock_fault','storage_fault']}
    q['clock_not_ready']=int((~f.clock_ready.astype(bool)).sum())
    q['received_minus_measured_seconds']={k:float(v) for k,v in (pd.to_datetime(f.received_at,utc=True)-times).dt.total_seconds().agg(['min','median','max']).items()}
    q['first_sample']=rows[0];q['last_sample']=rows[-1]
    q['adc_zero_runs']=bad_runs(f,f.soil_raw.eq(0));q['all_sensor_ranges']=q['ranges']
    f['delta_pp']=f.soil_pct.diff();f['delta_adc']=f.soil_raw.diff()
    changes=f[f.delta_pp.abs()>3][['measured_at','soil_raw','soil_pct','delta_pp','delta_adc']]
    changes.to_csv(output/'suspect-changes.csv',index=False)
    q['movement_step']=changes.iloc[-1].to_dict()
    q['stability_after_move']=first_stable_block(f,pd.Timestamp('2026-11-30T15:13:30Z'))
    q['stability_after_fault']=first_stable_block(f,pd.Timestamp('2026-11-30T09:17:30Z'))
    q['sample_time_span_seconds']=(times.iloc[-1]-times.iloc[0]).total_seconds()
    q['boundary_seconds_before_first_sample']=(times.iloc[0]-pd.Timestamp(doc['start'])).total_seconds()
    q['boundary_seconds_after_last_sample']=(pd.Timestamp(doc['end'])-times.iloc[-1]).total_seconds()
    q['adc_formula_max_error_pp']=float((f.soil_pct-np.clip((2511-f.soil_raw)*100/1532,0,100)).abs().max())
    derived=copy.deepcopy(rows)
    for r in derived:
        if r['soil_raw'] is None or not 979<=r['soil_raw']<4045 or not r['soil_valid']:
            r['soil_valid']=False;r['soil_pct']=None
    # Strict pipeline uses original false flag unchanged, producing zero eligibility.
    strict,sq=build(derived,journal,as_of=doc['end']);strict=augment_minutes(strict,derived)
    strict.to_csv(output/'minutes-strict.csv',index=False);q['strict_minute_quality']=sq
    # A counterfactual diagnostic, not a reviewed journal. Never save as reviewed.
    hypothetical=copy.deepcopy(journal);hypothetical['history_complete']=True
    hypothetical['notes']+='\nCONDITIONAL DIAGNOSTIC ONLY; history not verified; DB unchanged.'
    minutes,bq=build(derived,hypothetical,as_of=doc['end']);minutes=augment_minutes(minutes,derived)
    minutes.to_csv(output/'minutes-conditional.csv',index=False);q['conditional_minute_quality']=bq
    counts=[];metrics=[];predframes=[]
    for h in (30,60):
        strict_rows,_=supervised(strict,h)
        technical,_=light_supervised(minutes,h)
        ledger=window_ledger(minutes,h);ledger.to_csv(output/f'window-ledger-{h}.csv',index=False)
        counts.append(dict(segment='strict_original_journal',horizon=h,control=len(strict_rows),common=len(strict_rows),no_saturation=len(strict_rows)))
        counts.append(dict(segment='conditional_technical_unsplit_DO_NOT_USE',horizon=h,control=len(supervised(minutes,h)[0]),common=len(technical),no_saturation=len(light_supervised(minutes,h,True)[0])))
        retained=[]
        for name,(a,b) in SEGMENTS.items():
            seg=masked_segment(minutes,a,b)
            if h==30:seg.to_csv(output/f'minutes-{name}.csv',index=False)
            control,_=supervised(seg,h);common,_=light_supervised(seg,h);nosat,_=light_supervised(seg,h,True)
            counts.append(dict(segment=name,horizon=h,control=len(control),common=len(common),no_saturation=len(nosat)))
            assert ((common.index-pd.Timedelta(minutes=15)>=a)&(common.label_time<b)).all()
            retained.extend(common.index)
            for scope,test in [('common',common),('no_saturation',nosat)]:
                if test.empty:continue
                predictions=pd.DataFrame(dict(timestamp=test.index,label_time=test.label_time.to_numpy(),actual=test.target.to_numpy(),current=test.soil_pct.to_numpy()))
                predictions['persistence']=test.soil_pct.to_numpy();predictions['linear_extrapolation_15min']=np.clip(test.soil_pct+h*test.slope_15,0,100).to_numpy()
                for variant in ('control','light'):
                    for kind in KINDS:
                        bundle=joblib.load(MODELS/f'horizon-{h}/{kind}_{variant}.joblib');meta=bundle['metadata']
                        assert meta['target']=='delta' and meta['horizon']==h and meta['can_trigger_pump'] is False
                        predictions[f'{kind}_{variant}']=predict_delta(bundle['model'],test,meta['features'])
                baseline=score(predictions.actual.to_numpy(),predictions.persistence.to_numpy())
                for model in predictions.columns[4:]:
                    v=score(predictions.actual.to_numpy(),predictions[model].to_numpy())
                    metrics.append(dict(segment=name,scope=scope,horizon=h,model=model,**v,mae_skill_pct=100*(1-v['mae']/baseline['mae']) if baseline['mae'] else None,status='conditional_not_selection_eligible'))
                predictions.to_csv(output/f'predictions-{name}-{h}-{scope}.csv',index=False)
                if scope=='common':predframes.append((name,h,predictions))
        eligible=set(pd.to_datetime(ledger.loc[ledger.reason=='conditional_eligible','timestamp'],utc=True))
        assert set(retained)==eligible, 'Window ledger and pipeline mismatch'
    pd.DataFrame(counts).to_csv(output/'window-counts.csv',index=False)
    pd.DataFrame(metrics).to_csv(output/'metrics-conditional.csv',index=False)
    q['window_counts']=counts;q['window_exclusions']={str(h):pd.read_csv(output/f'window-ledger-{h}.csv').reason.value_counts().to_dict() for h in (30,60)}
    write(output/'quality.json',q)
    write(output/'decision.json',dict(selected_model=None,status='NOT_READY_TO_FREEZE',reasons=['DB history_complete=false; user full-history response unresolved','79 ADC-zero samples after watering; recovery physical correctness not verified','Probe relocated; two locations not verified comparable'],production_model='Persistence',can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=snap['ai_commands_enabled'],fit_performed=False,model_files_unchanged=verify_candidates()==manifest,W12_role='Final independent test only after additional validation/reconciliation and candidate freeze'))
    write(output/'provenance.json',dict(source='PostgreSQL repeatable-read read-only snapshot',snapshot_path=str(snapshot),snapshot_sha256=sha(snapshot),captured_at=snap['captured_at'],selection='garden-01 real; received_at >= session.start and < session.end; measured_at for minute bins',raw_modified=False,database_modified=False,original_journal_history_complete=False))
    plots(output,f,predframes,pd.DataFrame(metrics))
    print(json.dumps(dict(rows=len(rows),counts=counts,stability=q['stability_after_move'],exclusions=q['window_exclusions']),indent=2))

def plots(out,f,predframes,metrics):
    os.environ.setdefault('MPLCONFIGDIR','/tmp/sg-w11-mpl')
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as md
    t=pd.to_datetime(f.measured_at,utc=True).dt.tz_convert('Asia/Ho_Chi_Minh')
    fig,axes=plt.subplots(4,1,figsize=(13,10),sharex=True)
    for ax,col,label in zip(axes,['soil_pct','soil_raw','temperature_c','light_raw'],['Soil (%)','Soil ADC','Temperature C','Light ADC']):
        ax.plot(t,f[col],lw=.7);ax.set_ylabel(label);ax.grid(alpha=.2)
        ax.axvline(pd.Timestamp('2026-11-30T15:35:05+07:00'),color='blue',ls='--')
        ax.axvspan(pd.Timestamp('2026-11-30T15:38:15+07:00'),pd.Timestamp('2026-11-30T16:17:45+07:00'),color='red',alpha=.15)
        ax.axvspan(MOVE_START.tz_convert(t.dt.tz),MOVE_END.tz_convert(t.dt.tz),color='orange',alpha=.3)
    axes[0].set_title('W11 raw data: blue = hand watering (volume unknown); red = ADC fault; orange = relocation guard')
    axes[-1].xaxis.set_major_formatter(md.DateFormatter('%d/%m %H:%M',tz=t.dt.tz));fig.tight_layout();fig.savefig(out/'sensor-quality.png',dpi=150);plt.close(fig)
    for name,h,p in predframes:
        fig,axes=plt.subplots(2,1,figsize=(13,7),sharex=True);tt=pd.to_datetime(p.timestamp,utc=True).dt.tz_convert(t.dt.tz)
        axes[0].plot(tt,p.actual,color='black',lw=2,label='actual at t+h')
        for col in p.columns[4:]:
            axes[0].plot(tt,p[col],lw=.8,alpha=.8,label=col)
            axes[1].plot(tt,p[col]-p.actual,lw=.7,alpha=.8,label=col)
        axes[0].legend(fontsize=7,ncol=3);axes[0].set_ylabel('Soil (%)');axes[1].set_ylabel('Error (pp)');axes[1].axhline(0,color='black',lw=.5)
        axes[0].set_title(f'{name}; {h} min; CONDITIONAL diagnostics, not model selection')
        axes[-1].xaxis.set_major_formatter(md.DateFormatter('%d/%m %H:%M',tz=t.dt.tz));axes[-1].set_xlabel('Prediction origin t (UTC+07), actual label at t+h');fig.tight_layout();fig.savefig(out/f'prediction-error-{name}-{h}.png',dpi=140);plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(14,9))
    for ax,((name,h),g) in zip(axes.flat,metrics[metrics.scope=='common'].groupby(['segment','horizon'])):
        ax.barh(g.model,g.mae);ax.set_title(f'{name} / {h} min');ax.set_xlabel('MAE (pp)');ax.grid(axis='x',alpha=.2)
    fig.suptitle('Conditional W11 comparison — history/physical validity not yet reconciled');fig.tight_layout();fig.savefig(out/'model-mae.png',dpi=140);plt.close(fig)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--snapshot',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();run(a.snapshot,a.output)
