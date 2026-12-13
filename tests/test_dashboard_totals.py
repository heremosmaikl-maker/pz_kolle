from autoservice import stats


def test_dashboard_totals_empty(monkeypatch):
    monkeypatch.setattr(stats, 'summary', lambda: dict.fromkeys(stats.STATUSES, 0))
    assert stats.dashboard_totals() == dict(total=0, active=0, completed=0, cancelled=0)


def test_dashboard_totals_mixed(monkeypatch):
    monkeypatch.setattr(stats, 'summary', lambda: dict(zip(stats.STATUSES, (2, 3, 4, 1))))
    assert stats.dashboard_totals() == dict(total=10, active=5, completed=4, cancelled=1)
