"""
SQLite Database Layer for AI-Grievance-Analyzer.

Demonstrates relational schema design (foreign keys), parameterized CRUD
operations, SQL JOINs, aggregations, and subqueries using Python's sqlite3.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "grievance.db"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a SQLite connection with foreign keys and dict-like row access enabled."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    """Create relational tables if they do not already exist."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint_text TEXT NOT NULL,
                case_nature TEXT DEFAULT 'Pending',
                crime_degree TEXT DEFAULT 'Pending',
                ipc_sections TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS extracted_claims (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint_id INTEGER NOT NULL,
                victim TEXT DEFAULT 'Complainant',
                accused TEXT DEFAULT 'Unknown',
                claim_text TEXT NOT NULL,
                category TEXT NOT NULL,
                FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS io_evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint_id INTEGER NOT NULL,
                io_report TEXT NOT NULL,
                rating REAL NOT NULL,
                suggested_status TEXT NOT NULL,
                evaluated_at TEXT NOT NULL,
                FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
            );
            """
        )


def create_complaint_record(
    complaint_text: str,
    case_nature: str = "Pending",
    crime_degree: str = "Pending",
    ipc_sections: Optional[List[str]] = None,
    claims: Optional[List[Dict[str, str]]] = None,
    victim: str = "Complainant",
    accused: str = "Unknown",
    db_path: Path = DEFAULT_DB_PATH,
) -> int:
    """Insert a complaint and its extracted claims in a single transaction (CREATE)."""
    init_db(db_path)
    ipc_str = ", ".join(ipc_sections or [])
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO complaints (complaint_text, case_nature, crime_degree, ipc_sections, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (complaint_text.strip(), case_nature, crime_degree, ipc_str, _utc_now()),
        )
        complaint_id = int(cur.lastrowid)
        for item in claims or []:
            conn.execute(
                """
                INSERT INTO extracted_claims (complaint_id, victim, accused, claim_text, category)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    complaint_id,
                    victim,
                    accused,
                    str(item.get("claim", "")).strip(),
                    str(item.get("category", "Civic Issue")).strip(),
                ),
            )
    return complaint_id


def add_io_evaluation(
    complaint_id: int,
    io_report: str,
    rating: float,
    suggested_status: str,
    db_path: Path = DEFAULT_DB_PATH,
) -> int:
    """Insert an IO evaluation linked to an existing complaint."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO io_evaluations (complaint_id, io_report, rating, suggested_status, evaluated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (complaint_id, io_report.strip(), float(rating), suggested_status, _utc_now()),
        )
        return int(cur.lastrowid)


def get_complaint_by_id(complaint_id: int, db_path: Path = DEFAULT_DB_PATH) -> Optional[Dict[str, Any]]:
    """Fetch a single complaint by primary key (READ)."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM complaints WHERE id = ?", (complaint_id,)).fetchone()
        return dict(row) if row else None


def update_complaint_severity(
    complaint_id: int,
    crime_degree: str,
    db_path: Path = DEFAULT_DB_PATH,
) -> bool:
    """Update a complaint's crime_degree (UPDATE)."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        cur = conn.execute(
            "UPDATE complaints SET crime_degree = ? WHERE id = ?",
            (crime_degree, complaint_id),
        )
        return cur.rowcount > 0


def delete_complaint(complaint_id: int, db_path: Path = DEFAULT_DB_PATH) -> bool:
    """Delete a complaint and cascade-delete its claims & evaluations (DELETE)."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM complaints WHERE id = ?", (complaint_id,))
        return cur.rowcount > 0


def get_joined_complaints(db_path: Path = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    """Fetch complaints joined with claims and latest IO evaluation (SQL LEFT JOIN)."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                c.id,
                c.complaint_text,
                c.case_nature,
                c.crime_degree,
                c.ipc_sections,
                c.created_at,
                ec.category AS claim_category,
                ec.victim,
                ec.accused,
                ev.rating AS io_rating,
                ev.suggested_status AS io_status
            FROM complaints c
            LEFT JOIN extracted_claims ec ON ec.complaint_id = c.id
            LEFT JOIN io_evaluations ev ON ev.complaint_id = c.id
            ORDER BY c.id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def get_reinvestigation_queue_subquery(db_path: Path = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    """Fetch complaints flagged for reinvestigation or low IO rating using a SQL subquery."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, complaint_text, case_nature, crime_degree, ipc_sections, created_at
            FROM complaints
            WHERE id IN (
                SELECT complaint_id
                FROM io_evaluations
                WHERE suggested_status = 'Reinvestigate' OR rating < 7.0
            )
            ORDER BY id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def get_category_summary(db_path: Path = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    """Aggregate claim counts per category using SQL GROUP BY."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT category, COUNT(*) AS total_claims
            FROM extracted_claims
            GROUP BY category
            ORDER BY total_claims DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]
