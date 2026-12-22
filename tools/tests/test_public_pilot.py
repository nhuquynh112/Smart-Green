import sys
sys.path.insert(0,'tools')
import numpy as np,pandas as pd
from run_public_pilot import windows,scale_fit,transform

def test_missing_measurement_breaks_entire_support():
 s=pd.Series(np.arange(80,dtype=float),index=pd.date_range('2020-01-01',periods=80,freq='3min',tz='UTC'))
 s.iloc[40]=np.nan;r=windows(s,30)
 for t in r.index:assert not (t-pd.Timedelta(minutes=60)<=s.index[40]<=t+pd.Timedelta(minutes=30))

def test_horizon_and_causal_lags():
 s=pd.Series(np.arange(80,dtype=float),index=pd.date_range('2020-01-01',periods=80,freq='3min',tz='UTC'))
 r=windows(s,60);assert len(r)==40
 assert (r.target-r.current).eq(20).all()
 assert (r.current-r.lag60).eq(20).all()
 assert (r.label_time-r.index).eq(pd.Timedelta(minutes=60)).all()

def test_scale_is_not_fit_on_evaluation():
 s=pd.Series(np.arange(80,dtype=float),index=pd.date_range('2020-01-01',periods=80,freq='3min',tz='UTC'))
 r=windows(s,30);c,q=scale_fit(r);test=r.copy();test['current']+=1000
 x,_=transform(test,c,q);assert (x.current>10).all();assert scale_fit(r)==(c,q)

def test_cumulative_watering_count_does_not_discard_post_watering():
 from run_public_pilot import internal
 idx=pd.date_range('2020-01-01',periods=240,freq='min',tz='UTC')
 f=pd.DataFrame(dict(timestamp=idx,soil_pct=np.arange(240)/100+30,minutes_since_water=np.arange(240)+1,water_event_count=1))
 assert len(internal(f,30))>0
 f.loc[120:,'minutes_since_water']=np.arange(120)+1;f.loc[120:,'water_event_count']=2
 r=internal(f,30)
 for t in r.index:assert not(t-pd.Timedelta(minutes=60)<=idx[120]+pd.Timedelta(minutes=3)<=t+pd.Timedelta(minutes=30))
