import sys,json
from pathlib import Path
import numpy as np,pandas as pd,joblib,pytest
sys.path[:0]=['tools','ai']
from improve_delta_v2 import enhance,source_frames,light_supervised,phase
P=Path('artifacts/delta-v2-20261203')
def test_forward_splits():
 s=pd.read_csv(P/'splits.csv');assert (pd.to_datetime(s.last_train_label,utc=True)<pd.to_datetime(s.first_test_history,utc=True)).all()
@pytest.mark.parametrize('h',[30,60])
def test_saved_model_reproduces_predictions(h):
 f=pd.read_csv('datasets/w11-r2/minutes-reviewed.csv');x=enhance(light_supervised(f,h)[0]);x=x.loc[x.index-pd.Timedelta(minutes=15)>=pd.Timestamp('2026-12-02T14:31Z')]
 b=joblib.load(P/f'ridge_age_light-{h}-R2.joblib');p=pd.read_csv(P/f'predictions-{h}-R2.csv')
 assert b['metadata']['can_trigger_pump'] is False
 y=np.clip(x.soil_pct+b['model'].predict(x[b['metadata']['features']]),0,100)
 assert np.allclose(y,p.ridge_age_light)
 e=p.ridge_age_light-p.actual;m=pd.read_csv(P/'metrics.csv');r=m[(m.horizon==h)&(m.fold=='R2')&(m.phase=='overall')&(m.model=='ridge_age_light')].iloc[0]
 assert np.isclose(e.abs().mean(),r.mae)
 # Engineered features never read the target; changing future labels cannot affect them.
 z=x.copy();z['target']=999
 assert np.allclose(enhance(z)[b['metadata']['features']],x[b['metadata']['features']])
def test_phase_uses_origin_not_bin_end():
 f=pd.DataFrame({'minutes_since_water':[120.5,121.0,360.5,361.0]})
 assert list(phase(f))==['0-2h','2-6h','2-6h','6h-plus']
