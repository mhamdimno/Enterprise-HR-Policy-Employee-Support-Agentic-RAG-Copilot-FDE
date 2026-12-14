import json
import sqlite3
from datetime import datetime, timezone

from app.core.config import get_settings


settings = get_settings()


def _connect() -> sqlite3.Connection:
    return sqlite3.connect(settings.audit_db_path)


def init_db() -> None:
    con = _connect()
    con.execute(
        """CREATE TABLE IF NOT EXISTS query_audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            question TEXT NOT NULL,
            source_used TEXT NOT NULL,
            trace_json TEXT NOT NULL
        )"""
    )
    con.execute(
        """CREATE TABLE IF NOT EXISTS security_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            stage TEXT NOT NULL,
            action TEXT NOT NULL,
            categories_json TEXT NOT NULL,
            reasons_json TEXT NOT NULL,
            question TEXT NOT NULL
        )"""
    )
    con.commit()
    con.close()


def write_audit(question: str, source_used: str, trace: list[str]) -> None:
    con = _connect()
    con.execute(
        "INSERT INTO query_audit(created_at, question, source_used, trace_json) VALUES (?, ?, ?, ?)",
        (datetime.now(timezone.utc).isoformat(), question, source_used, json.dumps(trace)),
    )
    con.commit()
    con.close()


def write_security_event(stage: str, summary: dict, question: str = "") -> None:
    """Persist a guardrail decision (input/output/ingest) for audit and metrics."""
    con = _connect()
    con.execute(
        """INSERT INTO security_events
           (created_at, stage, action, categories_json, reasons_json, question)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            datetime.now(timezone.utc).isoformat(),
            stage,
            summary.get("action", "allow"),
            json.dumps(summary.get("categories", [])),
            json.dumps(summary.get("reasons", [])),
            question[:500],
        ),
    )
    con.commit()
    con.close()
