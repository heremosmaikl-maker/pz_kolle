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
