from .orders import STATUSES
from .storage import connection


def summary():
    counts = dict.fromkeys(STATUSES, 0)
    for row in connection().execute('SELECT status, COUNT(*) AS n FROM orders GROUP BY status'):
        counts[row['status']] = row['n']
    return counts


# Practical work 5: extension contract
def dashboard_totals():
    """Return dict with total, active, completed and cancelled counts."""
    raise NotImplementedError("Feature not integrated yet")
