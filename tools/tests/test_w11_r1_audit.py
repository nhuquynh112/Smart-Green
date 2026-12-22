import json,sys
from pathlib import Path
import numpy as np,pandas as pd,pytest
sys.path[:0]=['tools','ai']
from audit_w11 import verify_candidates
from build_ai_dataset import build
from smart_green_ai.light_features import augment_minutes,light_supervised
P=Path('datasets/w11-r1')
def test_raw_and_original_unchanged():
 s=json.loads(Path('artifacts/w11-r1-audit-20261202/database-snapshot.json').read_text())
 raw=[json.loads(x) for x in (P/'telemetry-raw.jsonl').read_text().splitlines()]
 assert raw==s['telemetry']
 assert json.loads((P/'session.json').read_text())==s['session']
 assert json.loads((P/'journal-original.json').read_text())['history_complete'] is False
 assert json.loads((P/'protocol.json').read_text())['can_trigger_pump'] is False
 verify_candidates()
@pytest.mark.parametrize('h',[30,60])
def test_no_crossing_and_metrics(h):
 p=pd.read_csv(P/f'predictions-{h}-common.csv');t=pd.to_datetime(p.timestamp,utc=True);end=pd.to_datetime(p.label_time,utc=True)
 assert ((end-t)==pd.Timedelta(minutes=h)).all()
 assert (t-pd.Timedelta(minutes=15)>=pd.Timestamp('2026-12-01T12:04:00Z')).all()
 assert (end<pd.Timestamp('2026-12-02T07:04:00Z')).all()
 metrics=pd.read_csv(P/'metrics.csv')
 for _,r in metrics[(metrics.horizon==h)&(metrics.scope=='common')].iterrows():
  e=p[r.model]-p.actual
  assert len(e)==r.n
  assert np.isclose(e.abs().mean(),r.mae)
  assert np.isclose(np.sqrt((e**2).mean()),r.rmse)
 ledger=pd.read_csv(P/f'window-ledger-{h}.csv')
 assert ledger.reason.eq('eligible').sum()==len(p)
def test_seconds_correction_does_not_change_windows():
 rows=[json.loads(x) for x in (P/'telemetry.jsonl').read_text().splitlines()]
 j=json.loads((P/'journal-reviewed.json').read_text());orig=json.loads((P/'journal-original.json').read_text());orig['history_complete']=True
 a,_=build(rows,j,as_of=j['coverage_end']);b,_=build(rows,orig,as_of=orig['coverage_end'])
 pd.testing.assert_frame_equal(a,b)
