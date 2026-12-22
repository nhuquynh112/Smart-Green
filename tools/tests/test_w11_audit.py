"""Boundary and provenance checks against W11 evidence (no invented observations)."""
import ast,json,sys
from pathlib import Path
import pandas as pd
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_w11 import SEGMENTS,masked_segment,window_ledger,verify_candidates
from smart_green_ai.light_features import light_supervised
from smart_green_ai.features import supervised
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'datasets/w11'

@pytest.mark.parametrize('h',[30,60])
def test_no_window_crosses_probe_move_or_fault(h):
    raw=pd.read_csv(D/'minutes-conditional.csv');saved=raw.copy(deep=True);kept=[]
    for name,(a,b) in SEGMENTS.items():
        m=masked_segment(raw,a,b);r,_=light_supervised(m,h)
        assert len(r)>0
        assert (r.index-pd.Timedelta(minutes=15)>=a).all()
        assert (r.label_time<b).all()
        kept.extend(r.index)
    pd.testing.assert_frame_equal(raw,saved)
    ledger=window_ledger(raw,h)
    expected=set(pd.to_datetime(ledger.loc[ledger.reason=='conditional_eligible','timestamp'],utc=True))
    assert set(kept)==expected
    assert len(ledger)==len(raw)

@pytest.mark.parametrize('h',[30,60])
def test_original_history_blocks_selection_and_preserves_unknown_volume(h):
    journal=json.loads((D/'journal.json').read_text())
    assert journal['history_complete'] is False
    assert journal['last_watered_at_before_start'] is None
    assert journal['events'][0]['volume_ml'] is None
    assert len(supervised(pd.read_csv(D/'minutes-strict.csv'),h)[0])==0

def test_raw_export_exactly_matches_snapshot():
    snap=json.loads((ROOT/'artifacts/w11-audit-20261201/database-snapshot.json').read_text())
    raw=[json.loads(x) for x in (D/'telemetry-raw.jsonl').read_text().splitlines()]
    assert raw==snap['telemetry']
    assert sum(r['soil_raw']==0 for r in raw)==79
    assert len(raw)==2898

def test_candidates_unchanged_and_no_fit_path():
    assert len(verify_candidates()['models'])==12
    tree=ast.parse((ROOT/'tools/audit_w11.py').read_text())
    assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('fit','fit_transform','partial_fit') for n in ast.walk(tree))

def test_no_deployment_or_pump_authority():
    decision=json.loads((D/'decision.json').read_text())
    assert decision['selected_model'] is None
    assert decision['can_trigger_pump'] is False
    assert decision['SG_AI_COMMANDS_ENABLED']=='false'
    assert decision['fit_performed'] is False

@pytest.mark.parametrize('h',[30,60])
def test_reported_metrics_recomputed_from_saved_predictions(h):
    import numpy as np
    metrics=pd.read_csv(D/'metrics-conditional.csv')
    for name in SEGMENTS:
        p=pd.read_csv(D/f'predictions-{name}-{h}-common.csv')
        baseline=np.abs(p.persistence-p.actual).mean()
        for _,r in metrics[(metrics.segment==name)&(metrics.horizon==h)&(metrics.scope=='common')].iterrows():
            err=p[r['model']]-p.actual
            assert len(err)==r['n']
            assert abs(np.abs(err).mean()-r.mae)<1e-10
            assert abs(np.sqrt((err**2).mean())-r.rmse)<1e-10
            assert abs(err.mean()-r.bias)<1e-10
            assert abs(100*(1-np.abs(err).mean()/baseline)-r.mae_skill_pct)<1e-8
