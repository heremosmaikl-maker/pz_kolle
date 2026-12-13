from autoservice import create_app, storage, stats
from autoservice.orders import create_order, update_status


def test_storage_stats_integration(tmp_path):
    app = create_app({'TESTING': True, 'SECRET_KEY': 'test-only',
                      'DATABASE': str(tmp_path / 'integration.sqlite3')})
    with app.app_context():
        assert storage.database_health() is True
        assert stats.dashboard_totals() == dict(total=0, active=0, completed=0, cancelled=0)
        for status in stats.STATUSES:
            create_order(dict(customer='Test customer', phone='+79000000000', car='Test car',
                              service='Диагностика', description='Test only'))
            order_id = storage.connection().execute('SELECT MAX(id) FROM orders').fetchone()[0]
            assert update_status(order_id, status) is True
        assert stats.dashboard_totals() == dict(total=4, active=2, completed=1, cancelled=1)
