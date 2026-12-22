import copy
import sys
import unittest
from datetime import datetime,timedelta,timezone
sys.path.insert(0,'tools')
import study_causal_gate_20261222 as study

class CausalGateTests(unittest.TestCase):
    def minutes(self):
        start=datetime(2026,1,1,tzinfo=timezone.utc)
        data={start+timedelta(minutes=i):dict(soil_pct=str(50-i*.02),water_event_count='1',
            source='test',device_id='test',calibration_id='test',data_origin='synthetic',excluded_reason='') for i in range(90)}
        return data,start+timedelta(minutes=60)

    def test_future_values_do_not_change_signal(self):
        data,t=self.minutes();before=study.past_signal(data,t,60)
        for time,row in data.items():
            if time>t:row['soil_pct']='100';row['water_event_count']='9'
        self.assertEqual(before,study.past_signal(data,t,60))

    def test_missing_invalid_water_and_session_boundaries(self):
        data,t=self.minutes()
        self.assertIsNotNone(study.past_signal(data,t,60))
        for field,value in [('soil_pct','nan'),('soil_pct',''),('water_event_count','2'),('source','other'),('calibration_id','other'),('excluded_reason','fault')]:
            changed=copy.deepcopy(data);changed[t-timedelta(minutes=20)][field]=value
            self.assertIsNone(study.past_signal(changed,t,60),(field,value))
        del data[t-timedelta(minutes=20)]
        self.assertIsNone(study.past_signal(data,t,60))

    def test_monotonic_vs_noisy_and_prediction_direction(self):
        data,t=self.minutes();signal=study.past_signal(data,t,60)
        self.assertAlmostEqual(signal['efficiency'],1)
        rule=dict(mode='trend',history=60,drop=.3,efficiency=.5)
        self.assertTrue(study.enabled(rule,{60:signal},-.5))
        self.assertFalse(study.enabled(rule,{60:signal},.5))
        for i in range(1,60,2):data[t-timedelta(minutes=i)]['soil_pct']='55'
        noisy=study.past_signal(data,t,60)
        self.assertAlmostEqual(noisy['drop'],signal['drop'])
        self.assertFalse(study.enabled(rule,{60:noisy},-.5))

    def test_constant_series_and_missing_fallback(self):
        data,t=self.minutes()
        for row in data.values():row['soil_pct']='40'
        signal=study.past_signal(data,t,60)
        self.assertEqual(signal['efficiency'],0)
        for rule in study.RULES[2:]:
            self.assertFalse(study.enabled(rule,{15:signal,60:signal},-1))
            self.assertFalse(study.enabled(rule,{},-1))

    def row(self,actual=9):
        return dict(actual=actual,persistence=10.,prediction=8.,signals={15:None,60:None})

    def test_selection_uses_only_prior_labels_and_equal_cycle_weights(self):
        data={'a':[self.row(9)],'b':[self.row(9.5)],'future':[self.row(0)]}
        before=study.select_rule(data,['a','b'],.5)
        data['future'][0]['actual']=100
        data['a']*=100
        self.assertEqual(before,study.select_rule(data,['a','b'],.5))
        with self.assertRaises(ValueError):study.select_rule(data,[],.5)

    def test_gate_off_counts_in_overall_and_identity(self):
        rows=[self.row(9),self.row(8)]
        result,pred,active=study.evaluate(rows,.5,study.RULES[0])
        self.assertEqual(result['n'],2);self.assertEqual(result['mae'],1.5)
        self.assertEqual(result['skill_pct'],0);self.assertEqual(pred,[10.,10.])
        self.assertEqual(active,[False,False])
        result,_,_=study.evaluate(rows,0,study.RULES[1])
        self.assertEqual(result['active_n'],0)

    def test_real_cohort_unchanged_and_complete_history(self):
        minutes=study.load_minutes(study.SOURCES['R6'])
        for horizon,n in [(30,1485),(60,1455)]:
            rows=next(iter(study.base.load_fold('R6',horizon).values()))
            joined=study.attach(rows,minutes)
            self.assertEqual(len(joined),n)
            self.assertTrue(all(r['signals'][60] is not None for r in joined))

if __name__=='__main__':unittest.main()
