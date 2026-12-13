from flask import Flask
import sqlite3
from autoservice import web


def test_diagnostics_payload_success(monkeypatch):
    app = Flask(__name__)
    app.config['APP_VERSION'] = 'test-version'
    totals = dict(total=3, active=1, completed=1, cancelled=1)
    monkeypatch.setattr(web, 'database_health', lambda: True)
    monkeypatch.setattr(web, 'dashboard_totals', lambda: totals)
    with app.app_context():
        assert web.diagnostics_payload() == dict(database=True, totals=totals, version='test-version')


def test_diagnostics_unavailable(monkeypatch):
    app = Flask(__name__)
    app.config['APP_VERSION'] = 'test-version'
    def fail():
        raise sqlite3.OperationalError('private database details')
    monkeypatch.setattr(web, 'database_health', lambda: False)
    monkeypatch.setattr(web, 'dashboard_totals', fail)
    with app.app_context():
        assert web.diagnostics_payload() == dict(database=False, totals=None, version='test-version')
        monkeypatch.setattr(web, 'database_health', lambda: True)
        payload, status = web.diagnostics.__wrapped__()
        assert status == 503
        assert payload == dict(database=False, totals=None, version='test-version')
        assert 'private database details' not in str(payload)
