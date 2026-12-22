"""Verify evidence hashes, source identities and every retained forecast support."""
import hashlib,json,sys
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT/'ai'),str(ROOT/'tools')]
from smart_green_ai.features import supervised
from smart_green_ai.light_features import light_supervised
from audit_w10 import CUT
p=Path(__file__).parent
for name,digest in json.loads((p/'manifest.json').read_text()).items():
    assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest,name
raw=[json.loads(x) for x in (p/'telemetry-raw.jsonl').read_text().splitlines()]
assert len(raw)==2883 and len({(r['boot_id'],r['sample_seq']) for r in raw})==2883
assert all(b['sample_seq']==a['sample_seq']+1 for a,b in zip(raw,raw[1:]))
q=json.loads((p/'quality.json').read_text())
for label,file in [('technical','minutes-technical.csv'),('conservative','minutes-conservative.csv')]:
    m=pd.read_csv(p/file)
    for h in [30,60]:
        r,_=supervised(m,h);assert len(r)==q['windows'][label][str(h)]['control']
        assert len(light_supervised(m,h)[0])==q['windows'][label][str(h)]['light']
        assert len(light_supervised(m,h,True)[0])==q['windows'][label][str(h)]['light_no_saturation']
        if label=='conservative':
            assert (r.label_time<CUT).all()
            assert (r.index-pd.Timedelta(minutes=15)>=pd.Timestamp('2026-11-28T09:02Z')).all()
manifest=json.loads((ROOT/'artifacts/w10-ai-20261129/manifest.json').read_text())
for group in ['inputs','models','prior_models']:
    for path,digest in manifest[group].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
from review_w10_segments import BLOCKS
seg=pd.read_csv(p/'minutes-segmented-sensitivity.csv')
for h,expected in [(30,1123),(60,968)]:
    r,_=supervised(seg,h);assert len(r)==expected
    for t,label in zip(r.index,r.label_time):
        assert any(t-pd.Timedelta(minutes=15)>=pd.Timestamp(a) and label<pd.Timestamp(b) for _,a,b,_,_ in BLOCKS)
import joblib
for path in manifest['models']:
    meta=joblib.load(ROOT/path)['metadata'];assert meta['can_trigger_pump'] is False and meta['status']=='candidate_pending_W11_W12'
print('PASS: raw identities, source/model hashes, counts and quarantine/watering boundaries')
