import sys,json,hashlib
from pathlib import Path
import pandas as pd
sys.path.insert(0,'tools')
from review_w11_r1_next_step import gate
P=Path('artifacts/w11-r1-next-step-20261202')
def good():
 return pd.DataFrame([dict(horizon=h,phase=s,n=400 if s=='overall' else 100,mae_skill_pct=12,rmse=.8,baseline_rmse=1.) for h in [30,60] for s in ['overall','0-2h','2-6h','6h-plus']])
def test_aggregate_gain_cannot_hide_phase_failure():
 m=good();assert gate(m)['passed'];m.loc[1,'mae_skill_pct']=-6;assert not gate(m)['passed']
def test_missing_phase_or_insufficient_or_bad_rmse_fails():
 m=good();assert not gate(m.iloc[1:])['passed'];m.loc[1,'n']=59;assert not gate(m)['passed'];m=good();m.loc[0,'rmse']=1.1;assert not gate(m)['passed']
def test_real_result_and_frozen_hashes():
 m=pd.read_csv(P/'phase-diagnostics.csv');assert not gate(m)['passed']
 p=json.loads((P/'prospective-protocol.json').read_text());assert p['can_trigger_pump'] is False
 for file,digest in p['hashes'].items():assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest
