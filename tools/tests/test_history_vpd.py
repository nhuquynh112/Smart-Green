import sys,unittest,json
from pathlib import Path
sys.path[:0]=['tools','ai']
import numpy as np
import pandas as pd
import study_history_vpd_20261221 as study
from improve_delta_v4 import windows
class HistoryVPDTests(unittest.TestCase):
 def sample(self):
  n=240
  return pd.DataFrame(dict(timestamp=pd.date_range('2026-01-01',periods=n,freq='min',tz='UTC').astype(str),device_id='test',calibration_id='test',data_origin='synthetic',soil_pct=np.linspace(50,30,n),temperature_c=25.,humidity_pct=50.,minutes_since_water=np.arange(n)+1,water_event_count=1,light_raw=2000.,light_saturated=False))
 def test_vpd_units(self):
  self.assertAlmostEqual(study.vpd(25.,50.),1.5838888588,places=8)
  self.assertEqual(study.vpd(25.,100.),0.)
 def test_short_recovers_early_history(self):
  r=self.sample();short=study.rows(r,30,15);long=study.rows(r,30,60)
  self.assertEqual(len(short)-len(long),45)
  self.assertTrue(set(long.index).issubset(short.index))
 def test_future_not_in_features(self):
  r=self.sample();a=study.rows(r,30,60);t=a.index[10];q=r.copy()
  mask=pd.to_datetime(q.timestamp)>t
  q.loc[mask,['soil_pct','temperature_c','humidity_pct']]=[80.,30.,80.]
  b=study.rows(q,30,60)
  np.testing.assert_allclose(a.loc[t,study.features(60,True)].astype(float),b.loc[t,study.features(60,True)].astype(float))
  self.assertNotEqual(a.loc[t,'target'],b.loc[t,'target'])
 def test_watering_and_gap_not_crossed(self):
  r=self.sample();r.loc[80:,'water_event_count']=2;r.loc[80:,'minutes_since_water']=np.arange(160)+1
  r.loc[160,'soil_pct']=np.nan
  for history in [15,60]:
   x=study.rows(r,30,history);start=pd.Timestamp(r.timestamp.iloc[0])
   for t in x.index:
    a=int((t-start).total_seconds()/60)
    self.assertFalse(a-history<80<=a+30)
    self.assertFalse(a-history<=160<=a+30)
 def test_long_matches_v4(self):
  r=self.sample();a=study.rows(r,60,60);b=windows(r,60)
  pd.testing.assert_index_equal(a.index,b.index)
  np.testing.assert_allclose(a[study.features(60,False)],b[study.features(60,False)])
 def test_metrics(self):
  m=study.score([1,3],[2,1]);self.assertEqual(m['mae'],1.5);self.assertEqual(m['bias'],-.5)
 def test_actual_artifact_guards(self):
  if not (study.OUT/'completion.json').exists():self.skipTest('Run study first')
  p=json.loads((study.OUT/'protocol.json').read_text());c=json.loads((study.OUT/'completion.json').read_text())
  self.assertEqual(c['fits'],48);self.assertFalse(c['production_changed']);self.assertFalse(c['can_trigger_pump'])
  self.assertTrue(all(study.digest(k)==v for k,v in p['input_sha256'].items()))
  self.assertFalse(any('w11-r6' in k.lower() or 'w12' in k.lower() for k in p['input_sha256']))
  for split in json.loads((study.OUT/'splits.json').read_text()):
   self.assertTrue(set(split['train_cycles']).isdisjoint(split['test_cycles']))
   self.assertLess(pd.Timestamp(split['last_train_label']),pd.Timestamp(split['first_test_history']))
if __name__=='__main__':unittest.main()
