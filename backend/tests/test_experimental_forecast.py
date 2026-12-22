import sys,json
from pathlib import Path
import numpy as np,pandas as pd
from backend.experimental_forecast import predict
from backend.tests.test_real_forecast import setup
from backend.tests.test_api import SyncASGIClient
sys.path[:0]=['tools','ai']
import pytest

def test_real_artifact_matches_saved_development_prediction():
 raw=pd.read_csv('datasets/w11-r4/reviewed/minutes-reviewed.csv');p=pd.read_csv('artifacts/delta-v4-20261206/predictions-30-R4.csv');stamp=pd.Timestamp(p.timestamp.iloc[-1])
 recent=raw[pd.to_datetime(raw.timestamp,utc=True)<=stamp]
 result=predict(recent);assert result['status']=='available',result
 assert result['can_trigger_pump'] is False
 assert np.isclose(result['forecasts'][0]['predicted_soil_pct'],p.long_control_a1000_uniform.iloc[-1])
 for h in [30,60]:
  pp=pd.read_csv(f'artifacts/delta-v4-20261206/predictions-{h}-R4.csv');stamp=pd.Timestamp(pp.timestamp.iloc[-1]);rr=predict(raw[pd.to_datetime(raw.timestamp,utc=True)<=stamp]);assert np.isclose(rr['forecasts'][h==60]['predicted_soil_pct'],pp.long_control_a1000_uniform.iloc[-1])

def test_gap_and_short_history_fail_closed():
 raw=pd.read_csv('datasets/w11-r4/reviewed/minutes-reviewed.csv').tail(80).copy()
 assert predict(raw.tail(60))['status']=='unavailable'
 raw.iloc[-30,raw.columns.get_loc('soil_pct')]=np.nan
 assert predict(raw)['status']=='unavailable'

def test_opt_in_persists_separate_result_without_commands(setup):
 db,app,body,doc,end=setup;c=SyncASGIClient(app)
 r=c.post('/api/v1/web/devices/garden/predict-real',json={**body,'include_experimental':True},admin=True).json()
 assert r['status']=='available' and r['model']=='persistence'
 assert r['experimental']['status']=='unavailable' # short fixture; baseline still works
 d=c.get('/api/v1/web/devices/garden/dashboard').json()
 assert d['latest_ai']['raw_output']['experimental']==r['experimental']
 assert db.one('SELECT count(*) AS n FROM commands')['n']==0
 assert c.post('/api/v1/web/devices/garden/predict-real',json=body,admin=True).json()['experimental'] is None

@pytest.mark.parametrize('setup',[120],indirect=True)
def test_full_experiment_saved_and_retrieved(setup):
 db,app,body,doc,end=setup;c=SyncASGIClient(app)
 r=c.post('/api/v1/web/devices/garden/predict-real',json={**body,'include_experimental':True},admin=True).json()
 assert r['experimental']['status']=='available',r
 assert len(r['experimental']['forecasts'])==2
 assert c.get('/api/v1/web/devices/garden/dashboard').json()['latest_ai']['raw_output']['experimental']==r['experimental']
 assert db.one('SELECT count(*) AS n FROM commands')['n']==0

def test_checksum_failure_preserves_safe_unavailable(monkeypatch,tmp_path):
 import backend.experimental_forecast as module
 import shutil
 shutil.copytree(module.BUNDLE,tmp_path/'bundle')
 manifest=tmp_path/'bundle/manifest.json';meta=json.loads(manifest.read_text());meta['models']={k:'bad' for k in meta['models']};manifest.write_text(json.dumps(meta))
 monkeypatch.setattr(module,'BUNDLE',tmp_path/'bundle')
 result=module.predict(pd.read_csv('datasets/w11-r4/reviewed/minutes-reviewed.csv').tail(80))
 assert result['status']=='unavailable' and 'Checksum' in result['reason']
 assert result['can_trigger_pump'] is False
