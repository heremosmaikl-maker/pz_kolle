import sqlite3
from unittest.mock import Mock

from autoservice import storage


def test_database_health_success(monkeypatch):
    db = Mock()
    db.execute.return_value.fetchone.return_value = (1,)
    monkeypatch.setattr(storage, 'connection', lambda: db)
    assert storage.database_health() is True
    db.execute.assert_called_once_with('SELECT 1')


def test_database_health_failure(monkeypatch):
    db = Mock()
    db.execute.side_effect = sqlite3.OperationalError('test-only failure')
    monkeypatch.setattr(storage, 'connection', lambda: db)
    assert storage.database_health() is False
