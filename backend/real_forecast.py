"""Real-data Persistence baseline, explicit live/replay modes, advice only."""
import copy,json
from datetime import datetime,timezone
import pandas as pd
from fastapi import Depends,HTTPException
from backend.ai_service import make_recent_minute_dataframe
from backend.database import canonical_json,utc_iso
from backend.reviewed_history import reconcile
from smart_green_ai.features import latest_features
from backend.experimental_forecast import predict as experimental_predict


def forecast(db,device_id,body,now=None):
    now=pd.Timestamp(now or datetime.now(timezone.utc))
    mode=body.get('mode','live')
    base={'status':'unavailable','data_origin':'real','model':'persistence','forecast_kind':'baseline','can_trigger_pump':False,'mode':mode}
    try:
        if mode not in ('live','replay'):raise ValueError('Chọn live hoặc replay')
        if body.get('watering_history_complete') is not True:raise ValueError('Tích xác nhận đã đối soát nhật ký cho lần dự báo này')
        s=db.one('SELECT * FROM collection_sessions WHERE session_id=? AND device_id=?',(body.get('session_id'),device_id))
        if not s or type(body.get('session_revision')) is not int or body['session_revision']!=s['revision']:raise ValueError('Tải lại phiên đã lưu: revision không khớp')
        doc=json.loads(s['document'])
        if not doc.get('end'):raise ValueError('Chọn phiên đã kết thúc để đối soát đủ nhật ký')
        start,end=pd.Timestamp(doc['start']),pd.Timestamp(doc['end'])
        cutoff=end if mode=='replay' else now
        if mode=='live' and (now-end).total_seconds()>120:raise ValueError('Phiên đã cũ; chọn Xem lại phiên để trình diễn lịch sử, không phải dự báo hiện tại')
        if cutoff>now:raise ValueError('Phiên có thời gian tương lai')
        # Only information actually received by the forecast cutoff is visible.
        rows=db.all("SELECT * FROM telemetry WHERE device_id=? AND data_origin='real' AND received_at>=? AND received_at<=? ORDER BY received_at",(device_id,utc_iso(start.to_pydatetime()),utc_iso(cutoff.to_pydatetime())))
        if not rows:raise ValueError('Không có dữ liệu thực trong khoảng phiên')
        last=rows[-1]
        if not last.get('measured_at') or not last.get('soil_valid') or not last.get('clock_ready') or last.get('clock_fault'):raise ValueError('Mẫu cuối lỗi cảm biến hoặc đồng hồ')
        if not 0 <= (cutoff-pd.Timestamp(last['received_at'])).total_seconds()<=90 or not 0 <= (cutoff-pd.Timestamp(last['measured_at'])).total_seconds()<=120:raise ValueError('Thiết bị Offline hoặc mẫu đo đã cũ tại mốc dự báo')
        if last.get('pump_running'):raise ValueError('Bơm đang chạy tại mốc dự báo')
        if mode=='live' and body.get('reviewed_boot_id')!=last['boot_id']:raise ValueError('Thiết bị đã reset; tải lại và đối soát')
        rows=[r for r in rows if r.get('measured_at') and r['boot_id']==last['boot_id'] and pd.Timestamp(r['measured_at'])<=cutoff]
        # Explicit per-request review is scoped to saved revision, not a silent DB update.
        reviewed=copy.deepcopy(doc);reviewed['history_complete']=True
        pumps=db.all('SELECT * FROM watering_events WHERE device_id=? ORDER BY started_at',(device_id,))
        rows,events=reconcile(reviewed,device_id,last['calibration_id'],rows,pumps,cutoff)
        # Reject clipped low ADC, rather than interpreting it as calibrated 100% soil.
        for r in rows:
            if r.get('soil_raw') is None or not 979<=r['soil_raw']<4045:r['soil_valid']=False
        if last['calibration_id']!='soil-2511-979':raise ValueError('Baseline chưa được kiểm thử với mã hiệu chuẩn này')
        recent=make_recent_minute_dataframe(device_id,rows,events,as_of=cutoff)
        x=latest_features(recent)
        available=x.index[-1]+pd.Timedelta(minutes=1)
        if not 0<=(cutoff-available).total_seconds()<=120:raise ValueError('Thiếu phút hoàn chỉnh gần mốc dự báo')
        value=float(x.soil_pct.iloc[0])
        forecasts=[{'horizon_minutes':h,'predicted_soil_pct':value,'target_at':(available+pd.Timedelta(minutes=h)).isoformat()} for h in (30,60)]
        experiment=experimental_predict(recent) if body.get('include_experimental') is True else None
        return {**base,'experimental':experiment,'status':'available',**forecasts[0],'forecasts':forecasts,'as_of':x.index[-1].isoformat(),'available_at':available.isoformat(),'generated_at':now.isoformat(),'conditional_on':'no_additional_irrigation','reviewed_journal':{'session_id':s['session_id'],'revision':s['revision'],'saved_history_complete':doc['history_complete'],'review_source':'explicit_per_request_confirmation'},'advice':'Dự báo cơ sở giữ nguyên độ ẩm. Kiểm tra đất và cây trước khi tưới; không suy ra lượng nước từ kết quả này.','scope':'historical_replay_not_live' if mode=='replay' else 'live','uses_light':False,'uses_water_history':'eligibility_guard_only'}
    except (ValueError,TypeError,KeyError) as exc:
        return {**base,'reason':str(exc),'generated_at':now.isoformat()}


def install(app,db,admin_auth):
    @app.post('/api/v1/web/devices/{device_id}/predict-real')
    def predict_real(device_id:str,body:dict,_:str=Depends(admin_auth)):
        if not db.one('SELECT device_id FROM devices WHERE device_id=?',(device_id,)):raise HTTPException(404,'Không tìm thấy thiết bị')
        result=forecast(db,device_id,body)
        forecasts=result.get('forecasts',[{}])
        with db.transaction() as conn:
            for item in forecasts:
                raw={**result,**item}
                vals=(device_id,raw.get('as_of'),raw.get('available_at'),raw.get('horizon_minutes'),raw.get('predicted_soil_pct'),'persistence','real',False,raw['status'],canonical_json(raw))
                if db.sqlite:
                    db.execute_on(conn,'INSERT INTO ai_predictions(device_id,as_of,available_at,horizon_minutes,predicted_soil_pct,model_name,data_origin,can_trigger_pump,status,raw_output,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)',vals+(utc_iso(),))
                else:
                    db.execute_on(conn,'INSERT INTO ai_predictions(device_id,as_of,available_at,horizon_minutes,predicted_soil_pct,model_name,data_origin,can_trigger_pump,status,raw_output) VALUES(?,?,?,?,?,?,?,?,?,?::jsonb)',vals)
        return result
