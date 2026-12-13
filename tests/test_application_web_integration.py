from autoservice import create_app, orders, storage
from autoservice.auth import set_password


def test_application_web_integration(tmp_path):
    app = create_app({'TESTING': True, 'SECRET_KEY': 'test-only',
                      'DATABASE': str(tmp_path / 'integration.sqlite3')})
    with app.app_context():
        set_password('test-password-123')
        code = orders.create_order(dict(customer='Private fixture', phone='+79000000000',
                     car='Test car', service='Диагностика', description='Test only'))
        oid = storage.connection().execute('SELECT id FROM orders').fetchone()[0]
        assert orders.update_status(oid, 'Выполнена')
    client = app.test_client()
    assert client.get('/health').json == {'status': 'ok'}
    assert client.get('/admin/diagnostics').status_code == 302
    assert client.get('/confirmation/invalid').status_code == 404
    with client.session_transaction() as session:
        session['csrf'] = 'test-token'
    result = client.post('/status', data={'code': code, 'csrf': 'test-token'})
    assert result.status_code == 200
    assert 'Выполнена' in result.get_data(as_text=True)
    assert 'Private fixture' not in result.get_data(as_text=True)
    assert client.post('/login', data={'password': 'test-password-123',
                                      'csrf': 'test-token'}).status_code == 303
    result = client.get('/admin/diagnostics')
    assert result.status_code == 200
    assert result.json == dict(database=True, version='1.0.0',
                       totals=dict(total=1, active=0, completed=1, cancelled=0))
