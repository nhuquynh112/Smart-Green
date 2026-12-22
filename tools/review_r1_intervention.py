"""Apply user-confirmed probe movement to derived analysis; preserve original audit/model."""
import hashlib,json,shutil,sys
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ai'))
from smart_green_ai.features import supervised
from smart_green_ai.light_features import light_supervised
ROOT=Path('artifacts/w08-final-20261124')
OUT=ROOT/'audit-reviewed-intervention'

def main():
    OUT.mkdir(exist_ok=False)
    for p in (ROOT/'audit').glob('*-minutes.csv'):shutil.copy2(p,OUT/p.name)
    p=OUT/'W08-R1-minutes.csv';df=pd.read_csv(p);t=pd.to_datetime(df.timestamp,utc=True)
    # Approximate human time, not an invented second. Conservative 4-minute guard.
    affected=(t>=pd.Timestamp('2026-11-24T07:37:00Z'))&(t<pd.Timestamp('2026-11-24T07:41:00Z'))
    df.loc[affected,'soil_pct']=float('nan')
    df.loc[affected,'excluded_reason']='confirmed_probe_movement_approximate_time_guard'
    df.to_csv(p,index=False)
    evidence={'source':'user conversation 2026-11-24','statement':'à khúc đó em tháo di chuyển đầu dò á anh','approximate_time_vietnam':'2026-11-24 14:38','analysis_guard_utc':['2026-11-24T07:37:00Z','2026-11-24T07:41:00Z'],'raw_database_changed':False,'original_analysis_preserved':True,'interpretation':'Physical probe movement confirmed; timing approximate. Does not prove preceding zero readings are valid. Post-watering sensitivity reported separately.','windows':{str(h):{'control':len(supervised(df,h)[0]),'light':len(light_supervised(df,h)[0]),'light_no_saturation':len(light_supervised(df,h,True)[0])} for h in (30,60)}}
    text=json.dumps(evidence,ensure_ascii=False,indent=2)+'\n'
    (OUT/'intervention-review.json').write_text(text)
    (Path('datasets/w08-r1')/'intervention-review.json').write_text(text)
    folder=Path('datasets/w08-r1');manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir()) if p.is_file() and p.name!='manifest.json'}
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(text)
if __name__=='__main__':main()
