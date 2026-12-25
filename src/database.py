from pathlib import Path
import sqlite3
from src.config import DATABASE_URL, PROJECT_ROOT


def sqlite_path() -> Path:
    if not DATABASE_URL.startswith("sqlite:///"):
        raise ValueError("This starter implementation uses SQLite. PostgreSQL support can be enabled later.")
    path = Path(DATABASE_URL.replace("sqlite:///", "", 1))
    return path if path.is_absolute() else PROJECT_ROOT / path


def get_connection():
    path = sqlite_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    schema = (PROJECT_ROOT / "database" / "schema.sql").read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.executescript(schema)
        seed_relation_types(conn)


def seed_relation_types(conn):
    relations = [
        ("WRITES", "author", "paper", "Author wrote paper"),
        ("AFFILIATED_WITH", "author", "institution", "Author affiliation"),
        ("HAS_TOPIC", "paper", "topic", "Paper topic"),
        ("CITES", "paper", "paper", "Paper citation"),
        ("PROPOSES", "paper", "method", "Paper proposes method"),
        ("USES", "paper", "method", "Paper uses method"),
        ("EVALUATED_ON", "method", "dataset", "Method evaluated on dataset"),
        ("ADDRESSES", "method", "task", "Method addresses task"),
    ]
    conn.executemany("INSERT OR IGNORE INTO relation_types(relation_name,source_type,target_type,description) VALUES(?,?,?,?)", relations)
