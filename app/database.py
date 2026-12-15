"""Small SQLite JSON records scoped by owner and knowledge base."""
import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from app.config import DATA_DIR

@contextmanager
def connection():
    with sqlite3.connect(DATA_DIR / 'trustfill.sqlite', timeout=30) as db:
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('CREATE TABLE IF NOT EXISTS records (id TEXT PRIMARY KEY, kind TEXT, owner TEXT, body TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, record_id TEXT, owner TEXT, event TEXT, created TEXT)')
        yield db

def put(kind: str, owner: str, body: dict, record_id: str | None = None) -> dict:
    record_id = record_id or uuid.uuid4().hex
    body = dict(body, id=record_id)
    with connection() as db:
        existing = db.execute('SELECT owner FROM records WHERE id=?', (record_id,)).fetchone()
        if existing and existing['owner'] != owner:
            raise KeyError('Record not found')
        db.execute('INSERT OR REPLACE INTO records VALUES (?,?,?,?)', (record_id, kind, owner, json.dumps(body)))
    return body

def get(record_id: str, owner: str, kind: str | None = None) -> dict:
    with connection() as db:
        row = db.execute('SELECT * FROM records WHERE id=? AND owner=?', (record_id, owner)).fetchone()
    if not row or (kind and row['kind'] != kind):
        raise KeyError('Record not found')
    return json.loads(row['body'])

def records(kind: str, owner: str) -> list[dict]:
    with connection() as db:
        rows = db.execute('SELECT body FROM records WHERE kind=? AND owner=?', (kind, owner)).fetchall()
    return [json.loads(row['body']) for row in rows]

def audit(record_id: str, owner: str, event: dict):
    with connection() as db:
        db.execute('INSERT INTO audit(record_id,owner,event,created) VALUES (?,?,?,?)',
                   (record_id, owner, json.dumps(event), datetime.now(timezone.utc).isoformat()))

def history(record_id: str, owner: str) -> list[dict]:
    get(record_id, owner)
    with connection() as db:
        rows = db.execute('SELECT event,created FROM audit WHERE record_id=? AND owner=? ORDER BY id', (record_id, owner)).fetchall()
    return [{'event': json.loads(r['event']), 'created': r['created']} for r in rows]
