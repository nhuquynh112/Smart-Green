import json,datetime,pathlib,psycopg2
from psycopg2.extras import RealDictCursor
p=pathlib.Path('artifacts/w11-audit-20261201/database-snapshot.json')
assert not p.exists()
cfg=json.loads(pathlib.Path('artifacts/backend-local/runtime-env.json').read_text())
c=psycopg2.connect(cfg['DATABASE_URL'],connect_timeout=5);c.set_session(readonly=True,isolation_level='REPEATABLE READ')
with c.cursor(cursor_factory=RealDictCursor) as q:
 q.execute('SELECT * FROM collection_sessions WHERE device_id=%s',('garden-01',));ss=[dict(x) for x in q.fetchall()]
 s=[x for x in ss if json.loads(x['document'])['name'].lower()=='w11'];assert len(s)==1;s=s[0];d=json.loads(s['document']);assert d['end'] and not s['active']
 out=dict(captured_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),session=s,active_sessions=[x for x in ss if x['active']],ai_commands_enabled=cfg.get('SG_AI_COMMANDS_ENABLED'))
 q.execute('SELECT * FROM collection_session_revisions WHERE session_id=%s ORDER BY revision',(s['session_id'],));out['revisions']=[dict(x) for x in q.fetchall()]
 q.execute('SELECT * FROM telemetry WHERE device_id=%s AND data_origin=%s AND received_at >= %s AND received_at < %s ORDER BY received_at',('garden-01','real',d['start'],d['end']));out['telemetry']=[dict(x) for x in q.fetchall()]
 start=datetime.datetime.fromisoformat(d['start'].replace('Z','+00:00')).timestamp();end=datetime.datetime.fromisoformat(d['end'].replace('Z','+00:00')).timestamp()
 q.execute('SELECT * FROM watering_events WHERE device_id=%s AND started_at < %s AND COALESCE(ended_at,started_at) >= %s',('garden-01',end,start));out['watering_events']=[dict(x) for x in q.fetchall()]
 q.execute('SELECT * FROM commands WHERE device_id=%s AND issued_at >= %s AND issued_at < %s',('garden-01',start,end));out['commands']=[dict(x) for x in q.fetchall()]
 p.write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str)+'\n')
 print(json.dumps(dict(session=s,count=len(out['telemetry']),events=len(out['watering_events']),commands=len(out['commands']),active=len(out['active_sessions']),flag=out['ai_commands_enabled']),ensure_ascii=False,indent=2))
c.rollback();c.close()
