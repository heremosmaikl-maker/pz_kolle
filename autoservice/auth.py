from functools import wraps

from flask import redirect, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .storage import connection


def set_password(password):
    if len(password) < 10:
        raise ValueError('Password must contain at least 10 characters.')
    db = connection()
    db.execute('INSERT INTO admin (id, password_hash) VALUES (1, ?) ON CONFLICT(id) DO UPDATE SET password_hash=excluded.password_hash', (generate_password_hash(password),))
    db.commit()


def authenticate(password):
    row = connection().execute('SELECT password_hash FROM admin WHERE id=1').fetchone()
    return row is not None and check_password_hash(row['password_hash'], password)


def admin_required(func):
    @wraps(func)
    def wrapped(*args, **kwargs):
        if not session.get('admin'):
            return redirect(url_for('web.login'))
        return func(*args, **kwargs)
    return wrapped


# Practical work 5: extension contract
def is_admin_session():
    """Return bool for the current authenticated administrator session."""
    raise NotImplementedError("Feature not integrated yet")
