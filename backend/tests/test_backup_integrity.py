import json
from datetime import datetime, timezone
from backend.backup_db import create_backup
from backend.database import Database
from backend.app import create_app


def test_backup_same_timestamp_preserves_both_snapshots(tmp_path):
    db=Database('sqlite:///:memory:')
    try:
        db.ensure_device('garden','test','cal')
        stamp=datetime(2026,11,24,tzinfo=timezone.utc)
        first=create_backup(db,tmp_path,stamp)
        original=first.read_bytes()
        db.ensure_device('second','test','cal')
        second=create_backup(db,tmp_path,stamp)
        assert first!=second and first.read_bytes()==original
        assert len(json.loads(first.read_text())['tables']['devices'])==1
        assert len(json.loads(second.read_text())['tables']['devices'])==2
    finally:
        db.close()


def test_backup_includes_float_status_when_installed(tmp_path):
    db=Database('sqlite:///:memory:')
    try:
        db.ensure_device('garden','test','cal')
        create_app(db=db)
        db.execute('INSERT INTO float_status VALUES(?,?,?,?,?,?)',('garden','boot',30000,0,'2026-11-24T03:00:00Z','2026-11-24T03:00:00Z'))
        backup=json.loads(create_backup(db,tmp_path).read_text())
        assert backup['tables']['float_status'][0]['tank_ok']==0
        assert backup['tables']['telemetry']==[]
    finally:
        db.close()
