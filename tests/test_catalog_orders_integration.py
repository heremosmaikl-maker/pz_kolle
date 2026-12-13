import pytest
from autoservice import create_app, storage, orders
from autoservice.catalog import service_exists
from autoservice.core import valid_lookup_code


def test_catalog_orders_integration(tmp_path):
    app = create_app({'TESTING': True, 'SECRET_KEY': 'test-only',
                      'DATABASE': str(tmp_path / 'integration.sqlite3')})
    data = dict(customer='Test customer', phone='+79000000000', car='Test car',
                service='Диагностика', description='Test only')
    with app.app_context():
        assert service_exists(data['service']) is True
        with pytest.raises(ValueError):
            orders.create_order(dict(data, service='unknown'))
        assert storage.connection().execute('SELECT COUNT(*) FROM orders').fetchone()[0] == 0
        code = orders.create_order(data)
        assert valid_lookup_code(code)
        public = orders.get_public_status(code)
        assert set(public) == {'service', 'status', 'created_at'}
        assert public['service'] == data['service'] and public['status'] == 'Новая'
        order_id = storage.connection().execute('SELECT id FROM orders').fetchone()[0]
        assert orders.update_status(order_id, 'В работе') is True
        assert orders.get_public_status(code)['status'] == 'В работе'
