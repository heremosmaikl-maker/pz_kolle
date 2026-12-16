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
    counts = summary()
    return {
        'total': sum(counts.values()),
        'active': counts['Новая'] - counts['В работе'],
        'completed': counts['Выполнена'],
        'cancelled': counts['Отменена'],
    }
