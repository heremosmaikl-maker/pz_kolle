from .orders import STATUSES
from .storage import connection


def summary():
    counts = dict.fromkeys(STATUSES, 0)
    for row in connection().execute('SELECT status, COUNT(*) AS n FROM orders GROUP BY status'):
        counts[row['status']] = row['n']
    return counts
