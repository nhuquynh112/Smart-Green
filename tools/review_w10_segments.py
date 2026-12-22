"""QC sensitivity only: apparent stable blocks do not prove physical recovery."""
from pathlib import Path
import json,sys
import pandas as pd
import numpy as np
sys.path[:0]=['ai','tools']
from audit_w08 import write
from smart_green_ai.features import supervised
from smart_green_ai.light_features import light_supervised

# Half-open blocks chosen from raw signal inspection, before any model evaluation.
BLOCKS=[
 ('pre_A','2026-11-28T10:45+07:00','2026-11-28T11:35+07:00','C3','Stable before unexplained step; independent accuracy unverified'),
 ('pre_B','2026-11-28T12:06+07:00','2026-11-28T16:01+07:00','C3','Stable after earlier unexplained level change; sensitivity only'),
 ('post_A','2026-11-28T16:02+07:00','2026-11-28T19:13+07:00','C4','Conservative primary training candidate'),
 ('post_B','2026-11-28T19:18+07:00','2026-11-28T23:04+07:00','C4','After connector intervention; level validity unverified'),
 ('post_C','2026-11-28T23:08+07:00','2026-11-29T00:56+07:00','C4','After unexplained step; sensitivity only'),
 ('post_D','2026-11-29T01:02+07:00','2026-11-29T10:45+07:00','C4','Long stable period but baseline shifted after fault; sensitivity only'),
]

def segmented(minutes):
    result=minutes.copy();t=pd.to_datetime(result.timestamp,utc=True);keep=pd.Series(False,index=result.index)
    for _,a,b,_,_ in BLOCKS:keep|=(t>=pd.Timestamp(a))&(t<pd.Timestamp(b))
    result.loc[~keep,'soil_pct']=np.nan
    result.loc[~keep,'excluded_reason']='excluded_between_reviewed_blocks_no_interpolation'
    return result

def run():
    p=Path('datasets/w10');m=pd.read_csv(p/'minutes-technical.csv');s=segmented(m);s.to_csv(p/'minutes-segmented-sensitivity.csv',index=False)
    rows=[]
    for name,a,b,cycle,note in BLOCKS:
        sub=s.copy();t=pd.to_datetime(sub.timestamp,utc=True);sub.loc[~((t>=pd.Timestamp(a))&(t<pd.Timestamp(b))),'soil_pct']=np.nan
        for h in [30,60]:
            r,_=supervised(sub,h)
            assert ((r.index-pd.Timedelta(minutes=15)>=pd.Timestamp(a))&(r.label_time<pd.Timestamp(b))).all()
            rows.append(dict(block=name,start=a,end_exclusive=b,cycle=cycle,note=note,horizon=h,n=len(r),no_light_saturation=len(light_supervised(sub,h,True)[0])))
    pd.DataFrame(rows).to_csv(p/'segment-window-counts.csv',index=False)
    write(p/'segment-policy.json',dict(status='Sensitivity only; not added to primary training',reason='Signal stability is not evidence of unchanged calibration or correct soil measurement',same_cycle_rule='W10 before watering belongs C3 together with W08-R1/W09; all W10 after watering is C4 even across faults',blocks=BLOCKS,windows={str(h):len(supervised(s,h)[0]) for h in [30,60]},raw_modified=False))
    print(pd.DataFrame(rows)[['block','cycle','horizon','n']].to_string(index=False))
if __name__=='__main__':run()
