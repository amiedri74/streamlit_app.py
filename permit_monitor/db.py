from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .models import Permit

SCHEMA = """
CREATE TABLE IF NOT EXISTS permits (
    permit_number TEXT NOT NULL,
    city TEXT NOT NULL,
    address TEXT,
    issue_date TEXT,
    license_number TEXT,
    contractor_name TEXT,
    permit_type TEXT,
    status TEXT,
    source_url TEXT,
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL,
    alert_sent_at TEXT,
    PRIMARY KEY (permit_number, city)
);
"""


def connect(database_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    _ensure_alert_sent_at_column(conn)
    return conn


def _ensure_alert_sent_at_column(conn: sqlite3.Connection) -> None:
    columns = {row[1] for row in conn.execute("PRAGMA table_info(permits)")}
    if "alert_sent_at" not in columns:
        conn.execute("ALTER TABLE permits ADD COLUMN alert_sent_at TEXT")
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        conn.execute("UPDATE permits SET alert_sent_at = ?", (now,))


def upsert_permits(conn: sqlite3.Connection, permits: Iterable[Permit]) -> list[Permit]:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    new_permits: list[Permit] = []
    for permit in permits:
        existing = conn.execute(
            "SELECT 1 FROM permits WHERE permit_number = ? AND city = ?",
            (permit.permit_number, permit.city),
        ).fetchone()
        if existing is None:
            new_permits.append(permit)
            conn.execute(
                """
                INSERT INTO permits (
                    permit_number, city, address, issue_date, license_number,
                    contractor_name, permit_type, status, source_url, first_seen, last_seen,
                    alert_sent_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)
                """,
                (
                    permit.permit_number,
                    permit.city,
                    permit.address,
                    permit.issue_date,
                    permit.license_number,
                    permit.contractor_name,
                    permit.permit_type,
                    permit.status,
                    permit.source_url,
                    now,
                    now,
                ),
            )
        else:
            conn.execute(
                """
                UPDATE permits
                SET address = ?, issue_date = ?, license_number = ?, contractor_name = ?,
                    permit_type = ?, status = ?, source_url = ?, last_seen = ?
                WHERE permit_number = ? AND city = ?
                """,
                (
                    permit.address,
                    permit.issue_date,
                    permit.license_number,
                    permit.contractor_name,
                    permit.permit_type,
                    permit.status,
                    permit.source_url,
                    now,
                    permit.permit_number,
                    permit.city,
                ),
            )
    conn.commit()
    return new_permits


def list_pending_alert_permits(conn: sqlite3.Connection) -> list[Permit]:
    rows = conn.execute(
        """
        SELECT permit_number, city, address, issue_date, license_number, contractor_name,
               permit_type, status, source_url
        FROM permits
        WHERE alert_sent_at IS NULL
        ORDER BY first_seen ASC
        """
    ).fetchall()
    return [_permit_from_row(row) for row in rows]


def mark_alerts_sent(conn: sqlite3.Connection, permits: Iterable[Permit]) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn.executemany(
        """
        UPDATE permits
        SET alert_sent_at = ?
        WHERE permit_number = ? AND city = ?
        """,
        [(now, permit.permit_number, permit.city) for permit in permits],
    )
    conn.commit()


def list_permits(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute("SELECT * FROM permits ORDER BY first_seen DESC").fetchall()


def _permit_from_row(row: sqlite3.Row) -> Permit:
    return Permit(
        permit_number=row["permit_number"],
        city=row["city"],
        address=row["address"] or "",
        issue_date=row["issue_date"] or "",
        license_number=row["license_number"] or "",
        contractor_name=row["contractor_name"] or "",
        permit_type=row["permit_type"] or "",
        status=row["status"] or "",
        source_url=row["source_url"] or "",
    )
