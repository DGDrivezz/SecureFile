
import sqlite3
import json

from pathlib import Path
from datetime import datetime
from contextlib import contextmanager


DATABASE_PATH = Path(__file__).resolve().parent / "securefile.db"


@contextmanager
def get_connection():
    """Create, manage, and safely close a database connection."""

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():
    """Create the database table and upgrade older databases."""

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_name TEXT,
                filename TEXT NOT NULL,
                file_size INTEGER,
                file_type TEXT,
                hashes TEXT,
                benchmark_results TEXT,
                created_at TEXT
            )
        """)

        # Check whether an older database needs migration.
        cursor.execute("PRAGMA table_info(analyses)")

        columns = [
            column[1]
            for column in cursor.fetchall()
        ]

        if "analysis_name" not in columns:

            cursor.execute("""
                ALTER TABLE analyses
                ADD COLUMN analysis_name TEXT
            """)

        # Give older records a usable display name.
        cursor.execute("""
            UPDATE analyses
            SET analysis_name = filename
            WHERE analysis_name IS NULL
               OR analysis_name = ''
        """)


def save_analysis(
    filename,
    file_size,
    file_type,
    hashes,
    benchmark_results,
    analysis_name=None
):
    """Save an analysis when explicitly requested."""

    initialize_database()

    if not analysis_name:
        analysis_name = filename

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO analyses (
                analysis_name,
                filename,
                file_size,
                file_type,
                hashes,
                benchmark_results,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            analysis_name,
            filename,
            file_size,
            file_type,
            json.dumps(hashes),
            json.dumps(benchmark_results),
            datetime.now().isoformat(timespec="seconds")
        ))

        return cursor.lastrowid


def decode_json(value):
    """Safely decode JSON stored in the database."""

    try:
        return json.loads(value)

    except (TypeError, ValueError):
        return {}


def get_history():
    """Retrieve all saved analysis records."""

    initialize_database()

    with get_connection() as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM analyses
            ORDER BY id DESC
        """)

        records = [
            dict(row)
            for row in cursor.fetchall()
        ]

    for record in records:

        record["hashes"] = decode_json(
            record.get("hashes")
        )

        record["benchmark_results"] = decode_json(
            record.get("benchmark_results")
        )

    return records


def delete_analysis(analysis_id):
    """Delete one saved analysis by its database ID."""

    initialize_database()

    with get_connection() as connection:

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM analyses
            WHERE id = ?
        """, (analysis_id,))

        return cursor.rowcount > 0
