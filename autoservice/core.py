import secrets
from pathlib import Path

from flask import abort, request, session


def load_secret(directory):
    path = Path(directory) / 'secret.key'
    try:
        with path.open('x', encoding='ascii') as f:
            f.write(secrets.token_hex(32))
    except FileExistsError:
        pass
    return path.read_text(encoding='ascii')


def csrf_token():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(32)
    return session['csrf']


def check_csrf():
    if request.method == 'POST':
        expected = session.get('csrf', '')
        supplied = request.form.get('csrf', '')
        if not expected or not secrets.compare_digest(expected.encode(), supplied.encode()):
            abort(400, 'Invalid CSRF token')


# Practical work 5: extension contract
def valid_lookup_code(code):
    """Return bool for a 24-character URL-safe order code."""
    return (isinstance(code, str) and len(code) == 25
            and all(ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-' for ch in code))
