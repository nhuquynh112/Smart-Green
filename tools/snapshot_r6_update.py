import json,datetime,pathlib,psycopg2
from psycopg2.extras import RealDictCursor
folder=pathlib.Path('artifacts')/('w11-r6-update-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));folder.mkdir();p=folder/'database-snapshot.json'
cfg=json.loads(pathlib.Path('artifacts/backend-local/runtime-env.json').read_text())
try:c=psycopg2.connect(cfg['DATABASE_URL'],connect_timeout=5)
except Exception as e:print('Database connection failed:',type(e).__name__);raise SystemExit(1)
c.set_session(readonly=True,isolation_level='REPEATABLE READ')
with c.cursor(cursor_factory=RealDictCursor) as q:
 q.execute('SELECT now() AS cutoff');cutoff=q.fetchone()['cutoff']
 q.execute('SELECT * FROM collection_sessions WHERE device_id=%s',('garden-01',));ss=[dict(x) for x in q.fetchall()]
 matches=[x for x in ss if json.loads(x['document'])['name'].lower()=='w11-r6'];assert len(matches)==1
 s=matches[0];d=json.loads(s['document']);end=min(cutoff,datetime.datetime.fromisoformat(d['end'].replace('Z','+00:00'))) if d.get('end') else cutoff
 out=dict(captured_at=cutoff.isoformat(),analysis_end=end.isoformat(),session=s,ai_commands_enabled=cfg.get('SG_AI_COMMANDS_ENABLED'))
 q.execute('SELECT * FROM collection_session_revisions WHERE session_id=%s ORDER BY revision',(s['session_id'],));out['revisions']=[dict(x) for x in q.fetchall()]
 q.execute('SELECT * FROM telemetry WHERE device_id=%s AND data_origin=%s AND received_at >= %s AND received_at < %s ORDER BY received_at',('garden-01','real',d['start'],end));out['telemetry']=[dict(x) for x in q.fetchall()]
 start=datetime.datetime.fromisoformat(d['start'].replace('Z','+00:00')).timestamp()
 q.execute('SELECT * FROM watering_events WHERE device_id=%s AND started_at < %s AND COALESCE(ended_at,started_at) >= %s',('garden-01',end.timestamp(),start));out['watering_events']=[dict(x) for x in q.fetchall()]
 q.execute('SELECT * FROM commands WHERE device_id=%s AND issued_at >= %s AND issued_at < %s',('garden-01',start,end.timestamp()));out['commands']=[dict(x) for x in q.fetchall()]
 p.write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str)+'\n')
 print('Snapshot:',p);print(json.dumps(dict(session=d,active=s['active'],cutoff=str(end),rows=len(out['telemetry']),pump_events=len(out['watering_events']),commands=len(out['commands']),ai_flag=out['ai_commands_enabled']),ensure_ascii=False,indent=2))
c.rollback();c.close()
