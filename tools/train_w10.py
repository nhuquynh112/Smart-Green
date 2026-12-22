"""Development-only fixed-parameter delta refits. No deployment or holdout selection."""
import json,sys,hashlib
from pathlib import Path
import joblib,numpy as np,pandas as pd
sys.path[:0]=['ai','tools']
from smart_green_ai.features import FEATURES
from smart_green_ai.light_features import FEATURES_WITH_LIGHT,light_supervised
from smart_green_ai.delta_experiment import estimator,delta_target,predict_delta
from smart_green_ai.final_experiment import score
from audit_w08 import write

OLD=Path('artifacts/w08-final-20261124/frozen')
DATA=Path('artifacts/w08-final-20261124/audit-reviewed-intervention')
OUT=Path('artifacts/w10-ai-20261129')
KINDS=['ridge','random_forest','hist_gradient_boosting']

def source_frames():
    frames={s:pd.read_csv(DATA/f'{s}-minutes.csv') for s in ['W01','W02','W03','W08-R1']}
    # Only post-last-watering R1; retain separate session boundaries from W09.
    r=frames['W08-R1'];r.loc[pd.to_datetime(r.timestamp,utc=True)<pd.Timestamp('2026-11-24T08:59Z'),'soil_pct']=np.nan
    frames['W09']=pd.read_csv('datasets/w09/minutes-conservative.csv')
    frames['W10']=pd.read_csv('datasets/w10/minutes-conservative.csv')
    return frames

def run():
    OUT.mkdir(exist_ok=False)
    protocol=dict(target='delta soil',parameters='Reuse previously frozen parameters; no tuning or selection using W10',cycles={'C1':['W01','W02','W03'],'C3':['W08-R1 post-last-water','W09 pre-quarantine'],'C4':['W10 post-water before first fault']},excluded=['W04','W05','W06','W07','W08','W08-R1 before last watering','W09 quarantine','W10 pre-watering unexplained steps and post-fault quarantine (prior watering subsequently confirmed)'],validation='W11 reserved future cycle',test='W12 reserved after model freeze',diagnostics='Retrospective leave-cycle-out development diagnostics, NOT prospective independent test. before/after paired same rows. C1/C3 may train on later C4; clearly retrospective.',production_changed=False,can_trigger_pump=False)
    write(OUT/'protocol.json',protocol)
    frames=source_frames();metrics=[];counts=[];input_paths=[DATA/f'{s}-minutes.csv' for s in ['W01','W02','W03','W08-R1']]+[Path(f'datasets/{s}/minutes-conservative.csv') for s in ['w09','w10']]
    lock=json.loads((OLD/'frozen.json').read_text())
    for path,digest in lock['models'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
    for h in [30,60]:
        rows={s:light_supervised(m,h)[0] for s,m in frames.items()}
        groups={'C1':pd.concat([rows[s] for s in ['W01','W02','W03']]),'C3':pd.concat([rows[s] for s in ['W08-R1','W09']]),'C4':rows['W10']}
        for s,r in rows.items():counts.append(dict(session=s,horizon=h,n=len(r)))
        folder=OUT/f'horizon-{h}';folder.mkdir()
        plans=[('before_W10_eval_C1',['C3'],'C1'),('after_W10_eval_C1',['C3','C4'],'C1'),('before_W10_eval_C3',['C1'],'C3'),('after_W10_eval_C3',['C1','C4'],'C3'),('prior_cycles_eval_W10',['C1','C3'],'C4')]
        for name,train_ids,test_id in plans:
            assert test_id not in train_ids
            train=pd.concat([groups[c] for c in train_ids]);test=groups[test_id]
            assert set(train.index).isdisjoint(test.index)
            predictions=pd.DataFrame(dict(timestamp=test.index,actual=test.target.to_numpy(),current=test.soil_pct.to_numpy()))
            predictions['persistence']=test.soil_pct.to_numpy()
            predictions['linear_extrapolation_15min']=np.clip(test.soil_pct+h*test.slope_15,0,100).to_numpy()
            for variant,features in [('control',FEATURES),('light',FEATURES_WITH_LIGHT)]:
                for kind in KINDS:
                    b=joblib.load(OLD/f'horizon-{h}/{kind}_{variant}.joblib');model=estimator(kind,b['metadata']['params']);model.fit(train[features],delta_target(train))
                    predictions[kind+'_'+variant]=predict_delta(model,test,features)
            baseline=score(predictions.actual.to_numpy(),predictions.persistence.to_numpy())
            for model in predictions.columns[3:]:
                v=score(predictions.actual.to_numpy(),predictions[model].to_numpy());metrics.append(dict(experiment=name,test_cycle=test_id,horizon=h,model=model,**v,mae_improvement_pct=100*(baseline['mae']-v['mae'])/baseline['mae']))
            predictions.to_csv(folder/(name+'-predictions.csv'),index=False)
        train=pd.concat(list(groups.values()))
        for variant,features in [('control',FEATURES),('light',FEATURES_WITH_LIGHT)]:
            for kind in KINDS:
                old=joblib.load(OLD/f'horizon-{h}/{kind}_{variant}.joblib');params=old['metadata']['params'];model=estimator(kind,params);model.fit(train[features],delta_target(train))
                joblib.dump(dict(model=model,metadata=dict(features=features,params=params,horizon=h,target='delta',data_origin='real',can_trigger_pump=False,train_cycles=list(groups),status='candidate_pending_W11_W12')),folder/f'{kind}_{variant}.joblib')
        write(folder/'fit.json',dict(train_windows=len(train),cycles={c:len(r) for c,r in groups.items()},last_label=str(train.label_time.max())))
    pd.DataFrame(metrics).to_csv(OUT/'development-metrics.csv',index=False);pd.DataFrame(counts).to_csv(OUT/'window-counts.csv',index=False)
    write(OUT/'manifest.json',dict(inputs={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in input_paths},models={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob('horizon-*/*.joblib')},prior_models=lock['models']))
    print(pd.DataFrame(metrics).query("test_cycle=='C4'").to_string(index=False))
if __name__=='__main__':run()
