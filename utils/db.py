import sqlite3, json, time
from typing import Any, Dict, List, Optional
from pathlib import Path
from .config import SQLITE_PATH

DB_PATH = Path(SQLITE_PATH)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

SCHEMA = '''
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at INTEGER NOT NULL,
    kind TEXT NOT NULL,
    input_text TEXT,
    image_data_url TEXT,
    output_json TEXT NOT NULL
);
'''

def _connect():
    return sqlite3.connect(DB_PATH)

def init_db() -> None:
    with _connect() as con:
        con.executescript(SCHEMA)
        con.commit()

def add_record(kind: str, input_text: Optional[str], image_data_url: Optional[str], output_json: Dict[str, Any]) -> int:
    now = int(time.time())
    with _connect() as con:
        cur = con.execute(
            "INSERT INTO records (created_at, kind, input_text, image_data_url, output_json) VALUES (?, ?, ?, ?, ?)",
            (now, kind, input_text, image_data_url, json.dumps(output_json, ensure_ascii=False))
        )
        con.commit()
        return int(cur.lastrowid)

def list_records(limit: int = 100) -> List[Dict[str, Any]]:
    with _connect() as con:
        cur = con.execute("SELECT id, created_at, kind, input_text, image_data_url, output_json FROM records ORDER BY id DESC LIMIT ?", (limit,))
        rows = cur.fetchall()
    out = []
    for (id_, created_at, kind, input_text, image_data_url, output_json) in rows:
        try:
            payload = json.loads(output_json) if output_json else {}
        except Exception:
            payload = {"raw": output_json}
        out.append({
            "id": id_,
            "created_at": created_at,
            "kind": kind,
            "input_text": input_text,
            "image_data_url": image_data_url,
            "output": payload
        })
    return out

def get_record(rec_id: int) -> Optional[Dict[str, Any]]:
    with _connect() as con:
        cur = con.execute("SELECT id, created_at, kind, input_text, image_data_url, output_json FROM records WHERE id=?", (rec_id,))
        row = cur.fetchone()
    if not row:
        return None
    (id_, created_at, kind, input_text, image_data_url, output_json) = row
    try:
        payload = json.loads(output_json) if output_json else {}
    except Exception:
        payload = {"raw": output_json}
    return {
        "id": id_,
        "created_at": created_at,
        "kind": kind,
        "input_text": input_text,
        "image_data_url": image_data_url,
        "output": payload,
    }