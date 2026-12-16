
import sqlite3
from unittest.mock import Mock

import pytest
from flask import Flask

from autoservice import storage
from autoservice.exceptions import DatabaseError


@pytest.fixture
def db(monkeypatch):
    app = Flask(__name__)
    connection = sqlite3.connect(":memory:")

    connection.execute(
        "CREATE TABLE items (name TEXT)"
    )
    connection.commit()

    monkeypatch.setattr(
        storage, "connection", lambda: connection
    )

    with app.app_context():
        yield connection

    connection.close()


def test_transaction_success(db):
    def operation(conn):
        conn.execute(
            "INSERT INTO items VALUES (?)", ("test",)
        )
        return "success"

    result = storage.execute_transaction(operation)

    assert result == "success"
    assert db.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0] == 1
    assert not db.in_transaction


def test_transaction_rollback(db):
    def operation(conn):
        conn.execute(
            "INSERT INTO items VALUES (?)", ("test",)
        )
        raise sqlite3.OperationalError("SQL failure")

    with pytest.raises(DatabaseError):
        storage.execute_transaction(operation)

    assert db.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0] == 0


def test_transaction_retry(db, monkeypatch, caplog):
    attempts = 0
    sleep = Mock()

    monkeypatch.setattr(storage.time, "sleep", sleep)

    def operation(conn):
        nonlocal attempts
        attempts += 1

        conn.execute(
            "INSERT INTO items VALUES (?)", ("test",)
        )

        if attempts < 3:
            error = sqlite3.OperationalError(
                "database is locked"
            )
            error.sqlite_errorcode = sqlite3.SQLITE_BUSY
            raise error

        return "success"

    result = storage.execute_transaction(operation)

    assert result == "success"
    assert attempts == 3
    assert sleep.call_count == 2
    assert "Database locked" in caplog.text
    assert db.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0] == 1


def test_transaction_retry_exhausted(db, monkeypatch):
    monkeypatch.setattr(storage.time, "sleep", Mock())

    error = sqlite3.OperationalError("database is locked")
    error.sqlite_errorcode = sqlite3.SQLITE_BUSY

    operation = Mock(side_effect=error)

    with pytest.raises(DatabaseError):
        storage.execute_transaction(operation)

    assert operation.call_count == 3


def test_transaction_unexpected_error(db):
    def operation(conn):
        conn.execute(
            "INSERT INTO items VALUES (?)", ("test",)
        )
        raise RuntimeError("Unexpected error")

    with pytest.raises(RuntimeError):
        storage.execute_transaction(operation)

    assert db.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0] == 0


def test_transaction_invalid_parameters(db):
    with pytest.raises(ValueError):
        storage.execute_transaction(
            lambda conn: None, retries=0
        )

    with pytest.raises(ValueError):
        storage.execute_transaction(
            lambda conn: None, delay=-1
        )


def test_transaction_rollback_failure(db, monkeypatch):
    broken_db = Mock()
    broken_db.rollback.side_effect = sqlite3.Error(
        "Rollback failed"
    )

    monkeypatch.setattr(
        storage, "connection", lambda: broken_db
    )

    operation = Mock(
        side_effect=sqlite3.OperationalError("SQL failure")
    )

    with pytest.raises(DatabaseError):
        storage.execute_transaction(operation)

    broken_db.rollback.assert_called_once()


def test_transaction_safe_logging(db, caplog):
    def operation(conn):
        raise sqlite3.OperationalError(
            "Private customer information"
        )

    with pytest.raises(DatabaseError) as error:
        storage.execute_transaction(operation)

    assert "Database transaction failed" in caplog.text
    assert "Private customer information" not in caplog.text
    assert "Private customer information" not in str(error.value)
