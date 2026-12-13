from flask import Flask, session
from autoservice.auth import is_admin_session


def test_admin_session_authenticated():
    app = Flask(__name__)
    app.secret_key = 'test-only'
    with app.test_request_context('/'):
        session['admin'] = True
        assert is_admin_session() is True


def test_admin_session_rejects_non_boolean():
    app = Flask(__name__)
    app.secret_key = 'test-only'
    with app.test_request_context('/'):
        assert is_admin_session() is False
        for value in (False, None, 'true', 1, []):
            session['admin'] = value
            assert is_admin_session() is False
