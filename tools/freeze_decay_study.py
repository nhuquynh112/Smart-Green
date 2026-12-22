"""Freeze research comparators on prior data only; no production replacement."""
import json,sys,platform
from pathlib import Path
import joblib,pandas as pd,sklearn,scipy,numpy
sys.path.insert(0,'tools')
from study_decay_20261221 import OUT,frames,fit_model,nested_lambda,digest,FEATURES,CYCLES
folder=OUT/'frozen-research';folder.mkdir(exist_ok=False)
records=[]
for h in [30,60]:
    train=pd.concat(list(frames(h).values()))
    for kind in ['ridge','decay']:
        lam,inner=nested_lambda(train,h,kind)
        model=fit_model(train,h,kind)
        metadata=dict(kind=kind,horizon=h,lambda_selected=lam,features=FEATURES if kind=='ridge' else ['soil_pct'],train_cycles=CYCLES,
            last_label=str(train.label_time.max()),history_minutes=60,calibration_id='soil-2511-979',data_origin='real',
            can_trigger_pump=False,status='research_comparator_not_approved',protocol_sha256=digest(OUT/'protocol.json'))
        dest=folder/f'{kind}-blend-{h}.joblib';joblib.dump(dict(model=model,metadata=metadata),dest)
        records.append(dict(path=str(dest),sha256=digest(dest),metadata=metadata,inner=inner))
lock=dict(models=records,protocol_sha256=digest(OUT/'protocol.json'),freeze_code_sha256=digest(__file__),
    inputs_manifest_sha256=digest(OUT/'input-manifest.json'),python=platform.python_version(),sklearn=sklearn.__version__,scipy=scipy.__version__,numpy=numpy.__version__,
    R6='Unopened ongoing session; supplemental validation after QC, not W12',deployment_changed=False,can_trigger_pump=False)
(folder/'frozen.json').write_text(json.dumps(lock,indent=2))
print([(x['metadata']['horizon'],x['metadata']['kind'],x['metadata']['lambda_selected']) for x in records])
