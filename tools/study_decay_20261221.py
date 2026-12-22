"""Offline audit and bounded retrospective study; never reads live DB or W11-R6."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
import joblib
sys.path[:0] = ['tools', 'ai']
from improve_delta_v4 import frames, load_frames, CONFIGS, SOURCES

OUT = Path('artifacts/decay-study-20261221')
CYCLES = ['C1', 'C3', 'C4', 'R1', 'R2_R3', 'R4']
BINS = [0, 5, 10, 20, 40, 60, 100.000001]
LABELS = ['[0,5)', '[5,10)', '[10,20)', '[20,40)', '[40,60)', '[60,100]']
FEATURES = CONFIGS['long_control_a1000_uniform']['features']

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name, value): (OUT/name).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))
def soil_bin(x): return pd.cut(x, BINS, labels=LABELS, right=False).astype(str)
def phase(x): return np.where(x < 120, '0-2h', np.where(x < 360, '2-6h', 'over6h'))
def metric(actual, pred):
    e=np.asarray(pred)-np.asarray(actual)
    return dict(n=len(e), mae=float(np.mean(abs(e))), rmse=float(np.sqrt(np.mean(e**2))), bias=float(np.mean(e)))

def decay_predict(current, horizon, parameters):
    b,tau=parameters
    return np.clip(b+(np.asarray(current)-b)*np.exp(-horizon/tau),0,100)

def fit_model(train,h,kind):
    if kind=='decay':
        counts=train.cycle.value_counts()
        w=np.sqrt(train.cycle.map(1/counts).to_numpy())
        fit=least_squares(lambda p:w*(decay_predict(train.soil_pct,h,p)-train.target.to_numpy()),
            x0=[0,360], bounds=([0,5],[100,10080]), max_nfev=1000)
        if not fit.success: raise RuntimeError(fit.message)
        return fit.x
    model=make_pipeline(StandardScaler(),Ridge(alpha=1000))
    return model.fit(train[FEATURES], train.target-train.soil_pct)

def predict(model,rows,h,kind):
    if kind=='decay': return decay_predict(rows.soil_pct,h,model)
    return np.clip(rows.soil_pct.to_numpy()+model.predict(rows[FEATURES]),0,100)

def pick_lambda(actual,current,candidate):
    values=[(np.mean(abs(current+l*(candidate-current)-actual)),l) for l in [0,.25,.5,.75,1]]
    return min(values)[1], values

def nested_lambda(train,h,kind):
    available=[c for c in CYCLES if c in set(train.cycle)]
    validation=train.loc[train.cycle.eq(available[-1])]
    fitting=train.loc[~train.cycle.eq(available[-1])]
    assert fitting.label_time.max()<validation.index.min()-pd.Timedelta(minutes=60)
    candidate=predict(fit_model(fitting,h,kind),validation,h,kind)
    l,values=pick_lambda(validation.target.to_numpy(),validation.soil_pct.to_numpy(),candidate)
    return l,dict(validation_cycle=available[-1],fit_cycles=available[:-1],n=len(validation),grid=[dict(mae=float(e),weight=float(w)) for e,w in values])

def w05_audit():
    raw=pd.read_json('artifacts/session-w05-2026-11-15/telemetry.jsonl',lines=True)
    raw['timestamp']=pd.to_datetime(raw.timestamp,utc=True);raw=raw.sort_values('timestamp')
    minute=pd.read_csv('artifacts/session-w05-2026-11-15/light-minutes.csv')
    minute.timestamp=pd.to_datetime(minute.timestamp,utc=True);minute=minute.set_index('timestamp')
    records=[];events=[];corr=[]
    for h in [30,60]:
        q=pd.read_csv(f'artifacts/delta-experiment-20261116/evaluation/W05-predictions-{h}.csv')
        q.timestamp=pd.to_datetime(q.timestamp,utc=True);q.label_time=pd.to_datetime(q.label_time,utc=True)
        q['soil_bin']=soil_bin(q.soil_current);q['change']=q.target-q.soil_current
        models=[c for c in q if c not in ['timestamp','label_time','soil_current','target','soil_bin','change']]
        for b,g in q.groupby('soil_bin'):
            for model in models:
                m=metric(g.target,g[model]);m.update(horizon=h,soil_bin=b,model=model,window_pct=100*len(g)/len(q),error_share_pct=100*abs(g[model]-g.target).sum()/abs(q[model]-q.target).sum())
                records.append(m)
        unusual=q.loc[q.soil_current.lt(5)&q.change.ge(3)].copy()
        unusual['start_local']=unusual.timestamp.dt.tz_convert('Asia/Ho_Chi_Minh').astype(str)
        unusual['label_local']=unusual.label_time.dt.tz_convert('Asia/Ho_Chi_Minh').astype(str)
        unusual.to_csv(OUT/f'w05-unexplained-windows-{h}.csv',index=False)
        for _,r in unusual.iterrows():
            a=raw.loc[raw.timestamp.between(r.timestamp,r.label_time)]
            events.append(dict(horizon=h,start=str(r.timestamp),end=str(r.label_time),soil_change=r.change,
                raw_first=int(a.soil_raw.iloc[0]),raw_last=int(a.soil_raw.iloc[-1]),temperature_change=float(a.temperature_c.iloc[-1]-a.temperature_c.iloc[0]),
                humidity_change=float(a.humidity_pct.iloc[-1]-a.humidity_pct.iloc[0]),pump_on_samples=int(a.pump_on.sum()),boots=int(a.boot_id.nunique())))
    for lag in [1,5,30,60]:
        d=minute[['soil_pct','temperature_c','humidity_pct','light_raw']].diff(lag).dropna()
        for col in ['temperature_c','humidity_pct','light_raw']:
            corr.append(dict(lag_minutes=lag,variable=col,n=len(d),pearson=float(d.soil_pct.corr(d[col])),spearman=float(d.soil_pct.corr(d[col],method='spearman'))))
    pd.DataFrame(records).to_csv(OUT/'w05-bin-metrics.csv',index=False)
    pd.DataFrame(events).to_csv(OUT/'w05-event-context.csv',index=False)
    pd.DataFrame(corr).to_csv(OUT/'w05-change-correlations.csv',index=False)
    minimum=raw.loc[raw.soil_pct.idxmin()];later=raw.loc[raw.timestamp.ge(minimum.timestamp)];maximum=later.loc[later.soil_pct.idxmax()]
    write('w05-summary.json',dict(raw_n=len(raw),pump_on_samples=int(raw.pump_on.sum()),modes=list(raw['mode'].unique()),boot_count=int(raw.boot_id.nunique()),
        minimum_local=str(minimum.timestamp.tz_convert('Asia/Ho_Chi_Minh')),minimum_soil=float(minimum.soil_pct),minimum_adc=int(minimum.soil_raw),
        subsequent_max_local=str(maximum.timestamp.tz_convert('Asia/Ho_Chi_Minh')),subsequent_max_soil=float(maximum.soil_pct),subsequent_max_adc=int(maximum.soil_raw),
        rise=float(maximum.soil_pct-minimum.soil_pct),temperature_at_min=float(minimum.temperature_c),temperature_at_max=float(maximum.temperature_c),
        humidity_at_min=float(minimum.humidity_pct),humidity_at_max=float(maximum.humidity_pct),
        conclusion='Unexplained; correlations cannot establish temperature drift, leaks or redistribution; no new exclusions based on model errors.'))

def variability():
    results=[]
    for name,path,end in [('R5','datasets/w11-r5/telemetry.jsonl',None),('wet_check_pre_water','datasets/sensor-check-wet-01/telemetry.jsonl','2026-12-07T15:26:35Z')]:
        q=pd.read_json(path,lines=True);q.timestamp=pd.to_datetime(q.timestamp,utc=True);q=q.sort_values('timestamp')
        if end:q=q[q.timestamp<pd.Timestamp(end)]
        q=q[q.soil_valid.eq(True)&q.soil_raw.gt(0)]
        blocks=[]
        for t,g in q.groupby(q.timestamp.dt.floor('10min')):
            if len(g)<15 or g.timestamp.diff().dt.total_seconds().max()>45:continue
            x=(g.timestamp-g.timestamp.iloc[0]).dt.total_seconds().to_numpy();y=g.soil_raw.to_numpy()
            residual=y-np.polyval(np.polyfit(x,y,1),x)
            blocks.append(dict(session=name,start=str(t),n=len(g),adc_min=int(min(y)),adc_max=int(max(y)),residual_sd_adc=float(np.std(residual,ddof=2)),
                residual_p95_abs_adc=float(np.quantile(abs(residual),.95)),median_abs_step_adc=float(np.median(abs(np.diff(y))))))
        results.extend(blocks)
    pd.DataFrame(results).to_csv(OUT/'observed-variability.csv',index=False)

def coverage():
    result=[];windows=[]
    for s,raw in load_frames().items():
        valid=raw.soil_pct.dropna()
        for b,n in soil_bin(valid).value_counts().items():result.append(dict(session=s,soil_bin=b,minute_n=int(n),total_rows=len(raw),non_null_soil=len(valid)))
    pd.DataFrame(result).to_csv(OUT/'coverage-minutes.csv',index=False)
    for h in [30,60]:
        for s,g in frames(h).items():
            z=g.copy();z['bin']=soil_bin(z.soil_pct);z['phase']=phase(z.minutes_since_water-1)
            for (b,p),v in z.groupby(['bin','phase']):windows.append(dict(session=s,cycle=v.cycle.iloc[0],horizon=h,soil_bin=b,phase=p,n=len(v)))
    pd.DataFrame(windows).to_csv(OUT/'coverage-windows.csv',index=False)

def experiment():
    metrics=[];choices=[];splits=[]
    for h in [30,60]:
        allrows=pd.concat(list(frames(h).values()))
        for mode,tests in [('forward',['R1','R2_R3','R4']),('loco_retrospective',CYCLES)]:
            for testcycle in tests:
                trcycles=CYCLES[:CYCLES.index(testcycle)] if mode=='forward' else [c for c in CYCLES if c!=testcycle]
                tr=allrows[allrows.cycle.isin(trcycles)];te=allrows[allrows.cycle.eq(testcycle)]
                assert set(tr.cycle).isdisjoint(te.cycle) and set(tr.index).isdisjoint(te.index)
                if mode=='forward':assert tr.label_time.max()<te.index.min()-pd.Timedelta(minutes=60)
                splits.append(dict(mode=mode,horizon=h,test_cycle=testcycle,train_cycles=trcycles,train_n=len(tr),test_n=len(te),last_train_label=str(tr.label_time.max()),first_test_history=str(te.index.min()-pd.Timedelta(minutes=60))))
                p=pd.DataFrame(dict(timestamp=te.index,label_time=te.label_time.to_numpy(),session=te.session.to_numpy(),actual=te.target.to_numpy(),persistence=te.soil_pct.to_numpy(),soil_bin=soil_bin(te.soil_pct).to_numpy(),phase=phase(te.minutes_since_water.to_numpy()-1)))
                for kind in ['decay','ridge']:
                    l,inner=nested_lambda(tr,h,kind)
                    fitted=fit_model(tr,h,kind);candidate=predict(fitted,te,h,kind)
                    p[kind]=candidate;p[kind+'_blend']=p.persistence+l*(candidate-p.persistence)
                    choices.append(dict(mode=mode,horizon=h,test_cycle=testcycle,model=kind,lambda_selected=l,decay_parameters=fitted.tolist() if kind=='decay' else None,inner=inner))
                    joblib.dump(dict(model=fitted,kind=kind,horizon=h,lambda_selected=l,features=FEATURES if kind=='ridge' else ['soil_pct'],train_cycles=trcycles,status='retrospective_development_only',can_trigger_pump=False),OUT/f'{mode}-{testcycle}-{h}-{kind}.joblib')
                p.to_csv(OUT/f'predictions-{mode}-{testcycle}-{h}.csv',index=False)
                groups=[('overall','all',p)]+[('soil',str(k),g) for k,g in p.groupby('soil_bin')]+[('phase',str(k),g) for k,g in p.groupby('phase')]
                for group,key,g in groups:
                    base=metric(g.actual,g.persistence)
                    for model in ['persistence','decay','decay_blend','ridge','ridge_blend']:
                        m=metric(g.actual,g[model]);m.update(mode=mode,horizon=h,cycle=testcycle,group=group,stratum=key,model=model,skill_pct=100*(1-m['mae']/base['mae']) if base['mae']>0 else None,mae_adc_equivalent=m['mae']*15.32)
                        metrics.append(m)
    m=pd.DataFrame(metrics);m.to_csv(OUT/'metrics.csv',index=False)
    summary=m[m.group.eq('overall')].groupby(['mode','horizon','model']).agg(cycles=('cycle','nunique'),mae_cycle_mean=('mae','mean'),mae_cycle_sd=('mae','std'),skill_cycle_mean=('skill_pct','mean'),skill_cycle_sd=('skill_pct','std'),worst_cycle_skill=('skill_pct','min'))
    summary.to_csv(OUT/'cycle-summary.csv');write('choices.json',choices);write('splits.json',splits)

def run():
    if (OUT/'metrics.csv').exists():raise RuntimeError('Refuse overwrite completed experiment')
    paths=[Path('tools/study_decay_20261221.py'),OUT/'protocol.json',Path('tools/improve_delta_v4.py'),Path('tools/train_w10.py'),Path('ai/smart_green_ai/features.py'),Path('ai/smart_green_ai/light_features.py')]
    paths += [Path(p) for p in SOURCES.values()]
    paths += list(Path('artifacts/w08-final-20261124/audit-reviewed-intervention').glob('*-minutes.csv'))
    paths += [Path('datasets/w09/minutes-conservative.csv'),Path('datasets/w10/minutes-conservative.csv')]
    paths += list(Path('artifacts/session-w05-2026-11-15').glob('*.json*'))+[Path('artifacts/session-w05-2026-11-15/light-minutes.csv')]
    paths += list(Path('artifacts/delta-experiment-20261116/evaluation').glob('W05-predictions-*.csv'))
    paths += [Path('datasets/w11-r5/telemetry.jsonl'),Path('datasets/sensor-check-wet-01/telemetry.jsonl')]
    before={str(p):digest(p) for p in paths};write('input-manifest.json',before)
    w05_audit();variability();coverage();experiment()
    assert before=={str(p):digest(p) for p in paths}
    write('decision.json',dict(status='research_complete_not_deployable',independent_test=False,noise_tolerance_established=False,can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=False,W11_R6='not accessed; collecting',W12='reserved',source_integrity_verified=True))
    write('output-manifest.json',{str(p):digest(p) for p in OUT.iterdir() if p.is_file() and p.name!='output-manifest.json'})
    print(pd.read_csv(OUT/'cycle-summary.csv').to_string(index=False))
if __name__=='__main__':run()
