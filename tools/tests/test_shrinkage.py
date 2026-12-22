import copy
import sys
import unittest
sys.path.insert(0,'tools')
import study_shrinkage_20261222 as study

class ShrinkageTests(unittest.TestCase):
    def row(self,actual=8.,prediction=6.):
        return dict(actual=actual,persistence=10.,prediction=prediction)

    def test_endpoints_and_convex_bounds(self):
        for current,pred in [(0,100),(100,0),(12,48)]:
            self.assertEqual(study.blend(current,pred,0),current)
            self.assertEqual(study.blend(current,pred,1),pred)
            for alpha in study.ALPHAS:
                self.assertTrue(min(current,pred)<=study.blend(current,pred,alpha)<=max(current,pred))
        with self.assertRaises(ValueError): study.blend(10,20,1.1)

    def test_known_optimum_and_metric_units(self):
        rows=[self.row()]
        data={'prior':{c:rows for c in study.CONFIGS}}
        chosen,_=study.select(data,['prior'])
        self.assertEqual(chosen['alpha'],.5)
        self.assertEqual(study.metrics(rows,.5)['mae'],0)
        self.assertEqual(study.metrics(rows,.5)['skill_pct'],100)
        self.assertEqual(study.metrics(rows,1)['bias'],-2)

    def test_future_labels_cannot_change_selection(self):
        data={fold:{c:[self.row()] for c in study.CONFIGS} for fold in ['prior','future']}
        before=study.select(data,['prior'])
        changed=copy.deepcopy(data)
        for values in changed['future'].values(): values[0]['actual']=99
        self.assertEqual(before,study.select(changed,['prior']))

    def test_cycle_weight_not_row_weight(self):
        data={fold:{c:[self.row(actual=actual)] for c in study.CONFIGS}
              for fold,actual in [('a',8.),('b',9.)]}
        before=study.select(data,['a','b'])
        for c in study.CONFIGS: data['a'][c]*=100
        self.assertEqual(before,study.select(data,['a','b']))

    def test_ties_prefer_zero(self):
        data={'prior':{c:[self.row(prediction=10)] for c in study.CONFIGS}}
        self.assertEqual(study.select(data,['prior'])[0]['alpha'],0)
        with self.assertRaises(ValueError): study.select(data,[])

    def test_real_cohort_and_alpha_zero(self):
        for h,n in [(30,1485),(60,1455)]:
            data=study.load_fold('R6',h)
            for rows in data.values():
                self.assertEqual(len(rows),n)
                self.assertEqual(study.metrics(rows,0)['skill_pct'],0)

if __name__=='__main__': unittest.main()
