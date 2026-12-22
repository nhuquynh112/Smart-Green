import sys,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd,joblib,pytest
sys.path[:0]=['tools','ai']
from improve_delta_v4 import causal_features,frames,weights,O,CONFIGS

def test_forward_splits_and_cycle_separation():
 for s in json.loads((O/'splits.json').read_text()):
  assert set(s['train_cycles']).isdisjoint(s['test_cycles'])
  assert pd.Timestamp(s['last_train_label'])<pd.Timestamp(s['first_test_history'])
  if s['fold']=='R2_R3':assert 'R2_R3' not in s['train_cycles']

def test_features_causal_and_gap_excluded():
 raw=pd.read_csv('datasets/w11-r4/reviewed/minutes-reviewed.csv');t=pd.to_datetime(raw.timestamp,utc=True);cut=t.iloc[400]
 x=causal_features(raw);changed=raw.copy();changed.loc[t>cut,['soil_pct','temperature_c','humidity_pct','minutes_since_water']]=50
 pd.testing.assert_frame_equal(x.loc[:cut],causal_features(changed).loc[:cut])
 gap=raw.copy();gap.loc[400,'soil_pct']=np.nan;y=causal_features(gap)
 assert y.loc[cut:cut+pd.Timedelta(minutes=60)].isna().all().all()

def test_weights_bounded_and_target_free():
 c=pd.Series(['a']*100+['b']*10);w=weights(c,'capped')
 assert np.isclose(w.mean(),1) and w.max()/w.min()<=4

@pytest.mark.parametrize('h',[30,60])
def test_reproduce_all_r4_artifacts_and_metrics(h):
 r=frames(h)['R4'];p=pd.read_csv(O/f'predictions-{h}-R4.csv');m=pd.read_csv(O/'metrics.csv')
 assert list(r.index)==list(pd.to_datetime(p.timestamp,utc=True))
 for name in CONFIGS:
  b=joblib.load(O/f'{name}-{h}-R4.joblib');assert not b['metadata']['can_trigger_pump']
  y=np.clip(r.soil_pct+b['model'].predict(r[b['metadata']['features']]),0,100)
  np.testing.assert_allclose(y,p[name],rtol=1e-10,atol=1e-10)
  row=m[(m.horizon==h)&(m.fold=='R4')&(m.phase=='overall')&(m.model==name)].iloc[0]
  assert np.isclose((p[name]-p.actual).abs().mean(),row.mae)

def test_manifest_and_no_promotion():
 for p,digest in json.loads((O/'manifest.json').read_text()).items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest
 r=pd.read_csv(O/'ranking.csv');assert not r.deployed.any() and not r.independent_validation_passed.any()
