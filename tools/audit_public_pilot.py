"""Read-only source audit. Run with bundled Python (pandas/openpyxl)."""
import hashlib,json,zipfile,io
from pathlib import Path
import pandas as pd
P=Path('datasets/public-pilot-20261203/raw');O=Path('artifacts/public-pilot-20261204')
def run():
 O.mkdir(exist_ok=True)
 m=json.loads((P/'flanders-metadata.json').read_text());checks=[]
 for f in m['data']['latestVersion']['files']:
  d=f['dataFile'];b=(P/d['filename']).read_bytes();c=d['checksum'];actual=hashlib.new(c['type'].lower(),b).hexdigest();assert actual==c['value'];checks.append({'file':d['filename'],'source_checksum_verified':True})
 f=pd.read_excel(P/'sensordata2021_2022_2023.xlsx');f['Datetime']=pd.to_datetime(f.Datetime)
 keys=['Sensor','Datetime'];dups=f.duplicated(keys,keep=False);conflict=f[dups].groupby(keys).nunique().max(axis=1).gt(1).sum()
 vals=f.filter(like='vwc');dt=f.drop_duplicates(keys).sort_values('Datetime').groupby('Sensor').Datetime.diff().dt.total_seconds()
 fl=dict(rows=len(f),sensor_modules=f.Sensor.nunique(),first=str(f.Datetime.min()),last=str(f.Datetime.max()),duplicate_extra_rows=int(f.duplicated(keys).sum()),conflicting_timestamp_groups=int(conflict),median_cadence_seconds=float(dt.median()),invalid_vwc_cells=int(((vals<.01)|(vals>1)|vals.isna()).sum().sum()),total_vwc_cells=int(vals.size),irrigation_resolution='daily totals; no intraday event time',eligible_30=False,eligible_60=False,reason='Not suitable for joint 30/60-minute conditional task: predominantly hourly sampling, daily water logs. No fabricated 30min labels. 60min unconditional study would be a separate scope.')
 z=zipfile.ZipFile(P/'hyd.zip');assert z.testzip() is None
 h=pd.read_csv(z.open('hyd/TDR.csv'));h.timestamp=pd.to_datetime(h.timestamp,utc=True)
 rawback=int(h.groupby('sensorID').timestamp.diff().dt.total_seconds().lt(0).sum());hd=h.duplicated(['sensorID','timestamp']);stats=[]
 for sid,g in h.groupby('sensorID'):
  g=g.sort_values('timestamp');delta=g.timestamp.diff().dt.total_seconds();stats.append(dict(sensor=sid,field=g.Field.iloc[0],depth_cm=float(g.depth_cm.iloc[0]),n=len(g),median_interval_sec=float(delta.median()),gaps_over_190_sec=int(delta.gt(190).sum()),invalid_raw=int((~g['volSM_vol%'].between(.01,100)).sum())))
 h.to_csv(O/'hyd-measurements.csv',index=False)
 txt=z.read('hyd/irrigation_protocol.txt').decode();rows=[line.split() for line in txt.splitlines() if line and line.split()[0].isdigit()]
 events=pd.DataFrame(rows,columns=['event_id','field','start','end','litres','intensity_class']);events.to_csv(O/'hyd-events.csv',index=False)
 result=dict(date='2026-12-04',source_checksums=checks,flanders=fl,hyd=dict(rows=len(h),sensors=h.sensorID.nunique(),first=str(h.timestamp.min()),last=str(h.timestamp.max()),out_of_order_transitions=rawback,duplicate_sensor_timestamps=int(hd.sum()),events=len(events),collection_dates=sorted(h.timestamp.dt.strftime('%Y-%m-%d').unique()),note='Pilot restricted to documented irrigation day Aug15 and post-last-irrigation per field. Later days excluded because full intervening watering/rain history is not verified.'),hyd_sensors=stats)
 (O/'quality.json').write_text(json.dumps(result,indent=2)+'\n')
 (O/'source-manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in P.iterdir() if p.is_file()},indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='hyd_sensors'},indent=2))
if __name__=='__main__':run()
