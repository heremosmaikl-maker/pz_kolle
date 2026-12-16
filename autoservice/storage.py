import sqlite3
import time

from flask import current_app, g

from .exceptions import DatabaseError
import sqlite3
import time

from flask import current_app, g

from .exceptions import DatabaseError
import sqlite3

from flask import current_app, g


def connection():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'], timeout=5)
        g.db.row_factory = sqlite3.Row
    return g.db


def close(_error=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def initialize():
    connection().executescript('''
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY, code TEXT UNIQUE NOT NULL,
        customer TEXT NOT NULL, phone TEXT NOT NULL, car TEXT NOT NULL,
        service TEXT NOT NULL, description TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Новая',
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY CHECK(id=1), password_hash TEXT NOT NULL
    );
    ''')
    connection().commit()


# Practical work 5: extension contract
def database_health():
    """Return bool after a lightweight database check."""
    try:
        return connection().execute('SELECT 1').fetchone()[0] == 1
    except sqlite3.Error:
        return False
def execute_transaction(operation, retries=3, delay=0.2):
    """Execute a database transaction with rollback and retry."""
    if retries < 1 or delay < 0:
        raise ValueError("Invalid retry parameters")
    for attempt in range(retries):
        db = None

        try:
            db = connection()
            result = operation(db)
            db.commit()
            return result

        except sqlite3.Error as exc:
            if db is not None:
                try:
                    db.rollback()
                except sqlite3.Error:
                    current_app.logger.error(
                        "Database rollback failed"
                    )
                    raise DatabaseError(
                        "Database rollback failed"
                    ) from exc

            error_code = getattr(exc, "sqlite_errorcode", 0) or 0

            temporary = (
                error_code & 0xFF
            ) in (
                sqlite3.SQLITE_BUSY,
                sqlite3.SQLITE_LOCKED,
            )

            if temporary and attempt + 1 < retries:
                current_app.logger.warning(
                    "Database locked. Retry %s/%s",
                    attempt + 1,
                    retries - 1,
                )
                time.sleep(delay * (attempt + 1))
                continue

            current_app.logger.error(
                "Database transaction failed: %s",
                type(exc).__name__,
            )

            raise DatabaseError(
                "Database operation failed"
            ) from exc

        except Exception:
            if db is not None:
                db.rollback()
            raise