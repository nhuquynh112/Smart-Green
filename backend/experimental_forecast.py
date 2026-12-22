"""Opt-in side-by-side experiment. Never replaces baseline or issues commands."""
import hashlib,json
from pathlib import Path
import joblib,numpy as np,pandas as pd
from smart_green_ai.features import validate,latest_features,REQUIRED
BUNDLE=Path(__file__).resolve().parents[1]/'ai/models/experimental-delta-v4'
def predict(recent):
    base=dict(status='unavailable',model='ridge_delta_v4_experimental',data_origin='real',can_trigger_pump=False,independently_validated=False)
    try:
        g=validate(recent);x=latest_features(recent)
        support=g.tail(61)
        if len(support)!=61 or not support[REQUIRED[4:]].notna().all().all() or support.water_event_count.nunique()!=1:
            raise ValueError('Ridge thử nghiệm cần 61 phút liên tục, hợp lệ và không có tưới trong lịch sử đầu vào')
        for lag in [30,60]:
            x[f'soil_lag_{lag}']=g.soil_pct.iloc[-1-lag]
            x[f'slope_{lag}']=(g.soil_pct.iloc[-1]-g.soil_pct.iloc[-1-lag])/lag
        x['soil_mean_30']=g.soil_pct.tail(30).mean();x['soil_std_30']=g.soil_pct.tail(30).std()
        age=x.minutes_since_water.clip(lower=0);x['log_water_age']=np.log1p(age);x['decay_water_2h']=np.exp(-age/120);x['decay_water_6h']=np.exp(-age/360)
        manifest=json.loads((BUNDLE/'manifest.json').read_text());forecasts=[];hashes={}
        for h in [30,60]:
            name=f'long_control_a1000_uniform-{h}-R4.joblib';path=BUNDLE/name
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            if digest!=manifest['models'][name]:raise ValueError('Checksum mô hình thử nghiệm không khớp')
            b=joblib.load(path);meta=b['metadata']
            if meta['can_trigger_pump'] is not False or meta['horizon']!=h:raise ValueError('Metadata mô hình không hợp lệ')
            value=float(np.clip(float(x.soil_pct.iloc[0])+b['model'].predict(x[meta['features']])[0],0,100))
            if not np.isfinite(value):raise ValueError('Kết quả mô hình không hợp lệ')
            forecasts.append(dict(horizon_minutes=h,predicted_soil_pct=value));hashes[str(h)]=digest
        return dict(base,status='available',forecasts=forecasts,model_sha256=hashes,warning='Mô hình thử nghiệm chưa vượt Persistence ổn định; không dùng để tự quyết định tưới.')
    except (ValueError,TypeError,KeyError,OSError) as exc:
        return dict(base,reason=str(exc))
