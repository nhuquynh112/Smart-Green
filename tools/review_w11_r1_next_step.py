"""Post-validation diagnostics and prospective validation gate; no training/deployment."""
import json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1]

def gate(metrics):
    """All horizons need overall improvement and populated early/middle/late strata."""
    failures=[]
    for h in (30,60):
        part=metrics[metrics.horizon==h]
        for phase in ('overall','0-2h','2-6h','6h-plus'):
            g=part[part.phase==phase]
            if len(g)!=1:
                failures.append(f'{h}/{phase}: missing or duplicate');continue
            r=g.iloc[0]
            if r.n < (300 if phase=='overall' else 60):
                failures.append(f'{h}/{phase}: insufficient windows')
            if phase=='overall':
                if r.mae_skill_pct<10:failures.append(f'{h}: overall MAE gain below 10%')
                if r.rmse>r.baseline_rmse:failures.append(f'{h}: overall RMSE worse')
            elif r.mae_skill_pct < -5:failures.append(f'{h}/{phase}: MAE degradation above 5%')
    return dict(passed=not failures,failures=failures,can_trigger_pump=False)

def run():
    out=ROOT/'artifacts/w11-r1-next-step-20261202';out.mkdir(exist_ok=False)
    rows=[];end=pd.Timestamp('2026-12-01T12:03:10Z')
    for h in (30,60):
        f=pd.read_csv(ROOT/f'datasets/w11-r1/predictions-{h}-common.csv')
        elapsed=(pd.to_datetime(f.timestamp,utc=True)-end).dt.total_seconds()/3600
        scopes={'overall':np.ones(len(f),dtype=bool),'0-2h':elapsed<2,'2-6h':(elapsed>=2)&(elapsed<6),'6h-plus':elapsed>=6}
        for phase,mask in scopes.items():
            g=f.loc[mask];actual_delta=g.actual-g.current;pred_delta=g.ridge_light-g.current
            e=g.ridge_light-g.actual;b=g.persistence-g.actual
            rows.append(dict(horizon=h,phase=phase,n=len(g),mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),bias=e.mean(),baseline_mae=b.abs().mean(),baseline_rmse=np.sqrt((b**2).mean()),mae_skill_pct=100*(1-e.abs().mean()/b.abs().mean()),actual_mean_delta=actual_delta.mean(),predicted_mean_delta=pred_delta.mean()))
    metrics=pd.DataFrame(rows);metrics.to_csv(out/'phase-diagnostics.csv',index=False)
    decision=gate(metrics);decision.update(status='RETROSPECTIVE_DIAGNOSTIC_NOT_INDEPENDENT_TEST',production_model='Persistence',W12_ready=False,fit_performed=False)
    (out/'gate-result.json').write_text(json.dumps(decision,indent=2)+'\n')
    sources=[ROOT/f'artifacts/w10-ai-20261129/horizon-{h}/ridge_light.joblib' for h in (30,60)]
    sources += [ROOT/x for x in ['tools/build_ai_dataset.py','tools/prepare_telemetry.py','tools/watering_journal.py','ai/smart_green_ai/features.py','ai/smart_green_ai/light_features.py','ai/smart_green_ai/delta_experiment.py','tools/review_w11_r1_next_step.py']]
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    protocol=dict(version='prospective-validation-v1-20261202',role='W11-R2 additional validation; not W12',candidate='existing W10 Ridge-light, alpha=100, separate 30/60 min models',candidate_frozen_for_additional_validation=True,W12_candidate_approved=False,fit_on_W11_or_R1=False,phase_rules_hours_since_watering_end=[0,2,6],selection_gate='overall >=300 windows/horizon, MAE improvement >=10%, RMSE not worse; each phase >=60 windows and MAE degradation <=5%; else FAIL/insufficient, never silently omit phase',quality_gate='reviewed irrigation/actions; fixed probe; no unverified physical discontinuity; preserve all raw; no interpolation; mask invalid or out-of-calibration samples and windows whose full history/target path crosses gaps, watering, resets or relocation; unresolved intervals make result conditional',same_rows=True,retain_light_saturation=True,no_saturation_sensitivity_only=True,can_trigger_pump=False,SG_AI_COMMANDS_ENABLED=False,production_changed=False,W12_policy='Only after validation passes and explicit final freeze; no refit/tuning using W12; success uses same gate; if fails keep Persistence. One independent cycle is limited evidence, not broad generalization.',posthoc_disclosure='Phase bins chosen after seeing W11-R1; W11-R1 phase scores are diagnostics only. Prospective gate applies before examining W11-R2.',hashes=hashes)
    (out/'prospective-protocol.json').write_text(json.dumps(protocol,indent=2)+'\n')
    print(metrics.to_string(index=False));print(json.dumps(decision,indent=2))
if __name__=='__main__':run()
