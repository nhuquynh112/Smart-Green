import sys,json
from pathlib import Path
import numpy as np,pandas as pd,joblib,pytest
sys.path[:0]=['tools','ai']
from improve_delta_v3 import weights,features,predict,light_supervised,CONFIGS
P=Path('artifacts/delta-v3-20261203')
def test_weights_train_groups_only():
 x=pd.DataFrame({'cycle':['a']*4+['b']*2,'minutes_since_water':[30,30,150,400,30,150]})
 w=weights(x);assert np.isclose(w.mean(),1);assert np.isclose(w[:4].sum(),w[4:].sum())
 y=x.copy();y['target']=[999]*6;assert np.allclose(w,weights(y))
def test_time_and_reference_reproduces_v2():
 s=pd.read_csv(P/'splits.csv');assert (pd.to_datetime(s.last_train_label,utc=True)<pd.to_datetime(s.first_test_history,utc=True)).all()
 for h in [30,60]:
  for fold in ['R1','R2']:
   a=pd.read_csv(P/f'predictions-{h}-{fold}.csv');b=pd.read_csv(f'artifacts/delta-v2-20261203/predictions-{h}-{fold}.csv')
   assert a.timestamp.equals(b.timestamp);assert np.allclose(a.ridge_v2_reference,b.ridge_age_light)
@pytest.mark.parametrize('h',[30,60])
def test_artifact_predictions_and_scores(h):
 x=features(light_supervised(pd.read_csv('datasets/w11-r2/minutes-reviewed.csv'),h)[0]);x=x.loc[x.index-pd.Timedelta(minutes=15)>=pd.Timestamp('2026-12-02T14:31Z')]
 p=pd.read_csv(P/f'predictions-{h}-R2.csv');m=pd.read_csv(P/'metrics.csv')
 for name in CONFIGS:
  b=joblib.load(P/f'{name}-{h}-R2.joblib');assert b['can_trigger_pump'] is False;assert np.allclose(p[name],predict(b,x))
  e=p[name]-p.actual;r=m[(m.horizon==h)&(m.fold=='R2')&(m.phase=='overall')&(m.model==name)].iloc[0];assert np.isclose(e.abs().mean(),r.mae)
