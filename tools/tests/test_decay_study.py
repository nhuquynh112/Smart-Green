"""Independent checks for the offline experiment and causal split contracts."""
import json, sys, unittest
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,'tools')
from study_decay_20261221 import OUT, decay_predict, pick_lambda, digest

class StudyTests(unittest.TestCase):
    def test_equilibrium_and_limits(self):
        np.testing.assert_allclose(decay_predict([20,50],0,[20,60]),[20,50])
        np.testing.assert_allclose(decay_predict([20],60,[20,60]),[20])
        self.assertTrue(20<decay_predict([50],60,[20,60])[0]<50)
    def test_blend_prefers_baseline_when_candidate_bad(self):
        l,_=pick_lambda(np.array([2.,2.]),np.array([2.,2.]),np.array([20.,20.]))
        self.assertEqual(l,0)
    def test_tie_prefers_zero(self):
        self.assertEqual(pick_lambda(np.array([2.]),np.array([1.]),np.array([1.]))[0],0)
    def test_frozen_sources_unchanged(self):
        for p,h in json.loads((OUT/'input-manifest.json').read_text()).items():self.assertEqual(digest(p),h,p)
    def test_forward_splits_are_purged_and_cycle_disjoint(self):
        for s in json.loads((OUT/'splits.json').read_text()):
            self.assertNotIn(s['test_cycle'],s['train_cycles'])
            if s['mode']=='forward':self.assertLess(pd.Timestamp(s['last_train_label']),pd.Timestamp(s['first_test_history']))
    def test_r6_and_w12_never_in_inputs(self):
        for p in json.loads((OUT/'input-manifest.json').read_text()):
            self.assertNotIn('w11-r6',p.lower());self.assertNotIn('w12',p.lower())
    def test_metrics_match_saved_predictions(self):
        m=pd.read_csv(OUT/'metrics.csv');m=m[m.group.eq('overall')]
        for _,r in m.iterrows():
            p=pd.read_csv(OUT/f'predictions-{r["mode"]}-{r.cycle}-{r.horizon}.csv')
            e=p[r.model]-p.actual
            self.assertEqual(len(e),r.n)
            self.assertAlmostEqual(abs(e).mean(),r.mae,places=10)
            self.assertAlmostEqual(np.sqrt((e*e).mean()),r.rmse,places=10)
            self.assertAlmostEqual(e.mean(),r.bias,places=10)
    def test_blend_matches_inner_selection_not_test(self):
        for c in json.loads((OUT/'choices.json').read_text()):
            best=min(c['inner']['grid'],key=lambda x:(x['mae'],x['weight']))['weight']
            self.assertEqual(best,c['lambda_selected'])
            self.assertNotEqual(c['test_cycle'],c['inner']['validation_cycle'])
            self.assertNotIn(c['test_cycle'],c['inner']['fit_cycles'])
            p=pd.read_csv(OUT/f'predictions-{c["mode"]}-{c["test_cycle"]}-{c["horizon"]}.csv')
            expected=p.persistence+best*(p[c['model']]-p.persistence)
            np.testing.assert_allclose(p[c['model']+'_blend'],expected,atol=1e-12)
    def test_safety_decision(self):
        d=json.loads((OUT/'decision.json').read_text())
        self.assertFalse(d['can_trigger_pump']);self.assertFalse(d['SG_AI_COMMANDS_ENABLED']);self.assertFalse(d['independent_test'])
if __name__=='__main__':unittest.main()
