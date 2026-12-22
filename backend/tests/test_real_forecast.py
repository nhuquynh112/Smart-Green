import json
from datetime import datetime,timedelta,timezone
import pytest
from backend.app import create_app
from backend.database import Database,utc_iso
from backend.real_forecast import forecast
from backend.tests.test_api import SyncASGIClient

@pytest.fixture
def setup(request):
    db=Database('sqlite:///:memory:');db.ensure_device('garden','test','soil-2511-979');app=create_app(db=db,bundle=None)
    end=datetime.now(timezone.utc).replace(second=0,microsecond=0)-timedelta(seconds=10)
    minutes=getattr(request,"param",60)
    start=end-timedelta(minutes=minutes);sid='a'*32
    doc={'name':'W08-R1','start':start.isoformat(),'end':end.isoformat(),'calibration_id':'soil-2511-979','events':[],'unknown_intervals':[],'notes':'','history_complete':False,'last_watered_at_before_start':(start-timedelta(hours=1)).isoformat()}
    db.execute('INSERT INTO collection_sessions VALUES(?,?,?,?,?)',(sid,'garden',1,0,json.dumps(doc)))
    for i in range(minutes*2-1):
        t=start+timedelta(seconds=30*i)
        db.execute('INSERT INTO telemetry(device_id,boot_id,sample_seq,received_at,measured_at,uptime_ms,data_origin,calibration_id,soil_raw,soil_pct,soil_valid,temperature_c,humidity_pct,air_valid,clock_ready,clock_fault,pump_running,payload) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',('garden','b',i+1,utc_iso(t+timedelta(seconds=1)),utc_iso(t),i*30000,'real','soil-2511-979',1900,40.,True,30.,60.,True,True,False,False,'{}'))
    body={'mode':'replay','session_id':sid,'session_revision':1,'watering_history_complete':True,'reviewed_boot_id':'b'}
    yield db,app,body,doc,end
    db.close()


def test_two_real_horizons_persist_and_retrieve_without_any_commands(setup):
    db,app,body,doc,end=setup;c=SyncASGIClient(app)
    r=c.post('/api/v1/web/devices/garden/predict-real',json=body,admin=True).json()
    assert r['status']=='available',r
    assert [f['horizon_minutes'] for f in r['forecasts']]==[30,60]
    assert all(f['predicted_soil_pct']==40 for f in r['forecasts'])
    assert r['scope']=='historical_replay_not_live' and r['data_origin']=='real' and r['can_trigger_pump'] is False
    d=c.get('/api/v1/web/devices/garden/dashboard').json()
    assert len(d['ai_history'])==2 and d['latest_ai']['raw_output']['mode']=='replay'
    assert d['model_evaluation']['data_origin']=='real'
    assert db.one('SELECT count(*) AS n FROM commands')['n']==0
    assert json.loads(db.one('SELECT document FROM collection_sessions')['document'])==doc
    route=next(r for r in app.routes if getattr(r,'path','').endswith('/predict-real'))
    assert any(d.call.__name__=='_admin_auth' for d in route.dependant.dependencies)

@pytest.mark.parametrize('change',[{'watering_history_complete':False},{'watering_history_complete':1},{'session_revision':0},{'session_revision':True},{'mode':'bad'}])
def test_review_must_match_saved_session(setup,change):
    db,app,body,_,_=setup
    assert forecast(db,'garden',{**body,**change})['status']=='unavailable'

@pytest.mark.parametrize('sql',[
    'UPDATE telemetry SET soil_raw=0 WHERE sample_seq=119',
    'UPDATE telemetry SET soil_valid=0 WHERE sample_seq=119',
    'UPDATE telemetry SET clock_ready=0 WHERE sample_seq=119',
    'UPDATE telemetry SET pump_running=1 WHERE sample_seq=119',
    'UPDATE telemetry SET soil_raw=137 WHERE sample_seq=110',
    'DELETE FROM telemetry WHERE sample_seq>110',
    'DELETE FROM telemetry WHERE sample_seq BETWEEN 100 AND 104',
    "UPDATE telemetry SET boot_id='new' WHERE sample_seq>110",
])
def test_fault_gap_or_reset_blocks_prediction(setup,sql):
    db,_,body,_,_=setup;db.execute(sql)
    assert forecast(db,'garden',body)['status']=='unavailable'


def test_offline_live_rejected_but_historical_replay_explicit(setup):
    db,_,body,_,end=setup
    now=end+timedelta(days=1)
    assert forecast(db,'garden',{**body,'mode':'live'},now)['status']=='unavailable'
    assert forecast(db,'garden',body,now)['status']=='available'


def test_unknown_or_recent_watering_rejected(setup):
    db,_,body,doc,end=setup
    doc['last_watered_at_before_start']=None
    db.execute('UPDATE collection_sessions SET document=?',(json.dumps(doc),))
    assert forecast(db,'garden',body)['status']=='unavailable'
    doc['last_watered_at_before_start']=(end-timedelta(hours=2)).isoformat()
    doc['events']=[{'event_id':'e','method':'hand','volume_ml':20,'actual_ms':None,'started_at':(end-timedelta(minutes=3)).isoformat(),'ended_at':(end-timedelta(minutes=2)).isoformat()}]
    db.execute('UPDATE collection_sessions SET document=?',(json.dumps(doc),))
    assert forecast(db,'garden',body)['status']=='unavailable'


def test_http_authentication_and_real_response(setup,monkeypatch):
    import asyncio,base64
    db,app,body,_,_=setup
    monkeypatch.setenv('SG_WEB_USER','tester');monkeypatch.setenv('SG_WEB_PASSWORD','temporary-test-password')
    async def request(auth=False):
        messages=[]
        headers=[(b'content-type',b'application/json')]
        if auth:headers.append((b'authorization',b'Basic '+base64.b64encode(b'tester:temporary-test-password')))
        scope={'type':'http','asgi':{'version':'3.0'},'http_version':'1.1','method':'POST','scheme':'http','path':'/api/v1/web/devices/garden/predict-real','raw_path':b'/api/v1/web/devices/garden/predict-real','query_string':b'','headers':headers,'client':('127.0.0.1',1234),'server':('test',80)}
        sent=False
        async def receive():
            nonlocal sent
            if sent: await asyncio.Event().wait()
            sent=True
            return {'type':'http.request','body':json.dumps(body).encode(),'more_body':False}
        async def send(message):messages.append(message)
        await app(scope,receive,send)
        status=next(m['status'] for m in messages if m['type']=='http.response.start')
        data=json.loads(b''.join(m.get('body',b'') for m in messages if m['type']=='http.response.body'))
        return status,data
    assert asyncio.run(request())[0]==401
    status,data=asyncio.run(request(True))
    assert status==200 and data['status']=='available'
    assert data['can_trigger_pump'] is False
