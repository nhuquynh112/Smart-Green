import json,hashlib,sys
from pathlib import Path
import pandas as pd,numpy as np,pytest
sys.path.insert(0,'tools')
from review_w11_r1_next_step import gate
P=Path('datasets/w11-r2')
def test_raw_and_frozen_inputs():
 s=json.loads(Path('artifacts/w11-r2-audit-20261203/database-snapshot.json').read_text())
 assert [json.loads(x) for x in (P/'telemetry-raw.jsonl').read_text().splitlines()]==s['telemetry']
 assert json.loads((P/'journal-original.json').read_text())['history_complete'] is False
 for f,h in json.loads((P/'frozen-protocol.json').read_text())['hashes'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
@pytest.mark.parametrize('h',[30,60])
def test_no_gap_crossing_and_metrics(h):
 p=pd.read_csv(P/f'predictions-{h}-common.csv');t=pd.to_datetime(p.timestamp,utc=True);z=pd.to_datetime(p.label_time,utc=True)
 assert not (((t-pd.Timedelta(minutes=15))<pd.Timestamp('2026-12-03T03:57Z'))&(z>=pd.Timestamp('2026-12-03T02:02Z'))).any()
 assert not (((t-pd.Timedelta(minutes=15))<pd.Timestamp('2026-12-02T14:31Z'))&(z>=pd.Timestamp('2026-12-02T14:29Z'))).any()
 m=pd.read_csv(P/'metrics.csv');r=m[(m.horizon==h)&(m.scope=='common')&(m.phase=='overall')].iloc[0];e=p.ridge_light-p.actual
 assert np.isclose(e.abs().mean(),r.mae) and np.isclose(np.sqrt((e**2).mean()),r.rmse)
 assert pd.read_csv(P/f'window-ledger-{h}.csv').reason.eq('eligible').sum()==len(p)
def test_gate_fails_without_promotion():
 m=pd.read_csv(P/'metrics.csv');assert not gate(m[m.scope=='common'])['passed'];d=json.loads((P/'decision.json').read_text());assert d['can_trigger_pump'] is False and d['deployed'] is False
