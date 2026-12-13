from unittest.mock import Mock
from autoservice import orders


def test_public_status_rejects_bad_codes(monkeypatch):
    lookup = Mock()
    monkeypatch.setattr(orders, 'find_order', lookup)
    for code in (None, 1, [], '', 'a' * 23, '/' * 24):
        assert orders.get_public_status(code) is None
    lookup.assert_not_called()


def test_public_status_unknown_and_projection(monkeypatch):
    code = 'a' * 24
    lookup = Mock(side_effect=[None, dict(service='Диагностика', status='Новая',
                                         created_at='test-date', customer='private fixture')])
    monkeypatch.setattr(orders, 'find_order', lookup)
    assert orders.get_public_status(code) is None
    assert orders.get_public_status(code) == dict(service='Диагностика', status='Новая', created_at='test-date')
    assert lookup.call_count == 2
