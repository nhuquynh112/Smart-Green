"""Regression: windows must never bridge unresolved hardware faults."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_w10 import conservative_minutes,CUT
from smart_green_ai.features import supervised

def test_quarantine_preserves_input_and_excludes_every_crossing_window():
    times=pd.date_range(CUT-pd.Timedelta(minutes=120),periods=240,freq='min')
    raw=pd.DataFrame(dict(timestamp=times.astype(str),device_id='test',calibration_id='test',data_origin='synthetic',soil_pct=30.,temperature_c=25.,humidity_pct=60.,minutes_since_water=100.,water_event_count=1.,excluded_reason=''))
    before=raw.copy(deep=True);safe=conservative_minutes(raw)
    pd.testing.assert_frame_equal(raw,before)
    for h in [30,60]:
        r,_=supervised(safe,h)
        assert len(r)==120-15-h
        assert (r.label_time<CUT).all()
    assert safe.loc[pd.to_datetime(safe.timestamp)>=CUT,'soil_pct'].isna().all()

def test_segmented_windows_never_cross_fault_or_watering_boundaries():
    from review_w10_segments import segmented,BLOCKS
    times=pd.date_range('2026-11-28T03:44Z','2026-11-29T03:45Z',freq='min')
    raw=pd.DataFrame(dict(timestamp=times.astype(str),device_id='test',calibration_id='test',data_origin='synthetic',soil_pct=30.,temperature_c=25.,humidity_pct=60.,minutes_since_water=100.,water_event_count=1.,excluded_reason=''))
    result=segmented(raw)
    for h in [30,60]:
        r,_=supervised(result,h)
        for t,label in zip(r.index,r.label_time):
            assert any(t-pd.Timedelta(minutes=15)>=pd.Timestamp(a) and label<pd.Timestamp(b) for _,a,b,_,_ in BLOCKS)
    assert raw.soil_pct.notna().all()
