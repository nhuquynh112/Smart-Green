"""Verify immutable evidence and independently recount causal eligible windows."""
import hashlib,json,sys
from pathlib import Path
import pandas as pd
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[1]/'ai'))
from smart_green_ai.features import supervised
from smart_green_ai.light_features import light_supervised
for name,digest in json.loads((p/'manifest.json').read_text()).items():
 assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest,name
raw=[json.loads(line) for line in (p/'telemetry-raw.jsonl').read_text().splitlines()]
assert len(raw)==1440
assert len({(r['device_id'],r['boot_id'],r['sample_seq']) for r in raw})==1440
assert all(b['sample_seq']==a['sample_seq']+1 for a,b in zip(raw,raw[1:]))
q=json.loads((p/'quality.json').read_text())
for file,key in [('minutes.csv','windows'),('minutes-conservative.csv','conservative_windows')]:
 data=pd.read_csv(p/file)
 for h in (30,60):
  rows,_=supervised(data,h)
  assert len(rows)==q[key][str(h)]['control']
  assert len(light_supervised(data,h)[0])==q[key][str(h)]['light']
  if key=='conservative_windows':assert (rows.label_time<pd.Timestamp('2026-11-25T12:49:00Z')).all()
print('PASS: all file hashes, 1440 unique contiguous samples, 30/60 minute counts, no windows crossing quarantine')
